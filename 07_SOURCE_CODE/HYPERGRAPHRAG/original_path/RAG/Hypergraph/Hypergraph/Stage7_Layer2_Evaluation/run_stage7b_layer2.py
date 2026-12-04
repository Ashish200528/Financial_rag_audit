import json
import os
import re
import sys
import time
import datetime
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple, Optional

import google.auth
from google.cloud import storage
import vertexai
from vertexai.batch_prediction import BatchPredictionJob

# Folder Setup
EVAL_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph\Hypergraph\Stage7_Layer2_Evaluation')
STAGE6C_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph\Hypergraph\Stage6C_Full_Benchmark')
HYPERGRAPH_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph\Hypergraph')

EVAL_DIR.mkdir(parents=True, exist_ok=True)

BENCHMARK_FILE = HYPERGRAPH_DIR / 'ADANIPORTS_Final_Benchmark.txt'
RECOVERED_CONTEXT_FILE = STAGE6C_DIR / 'recovered_context.jsonl'
ENGINEERING_METRICS_FILE = STAGE6C_DIR / 'engineering_metrics.jsonl'

# Output Files
BATCH_REQUESTS_JSONL = EVAL_DIR / 'layer2_batch_requests.jsonl'
CHECKPOINT_JSON = EVAL_DIR / 'checkpoint_layer2.json'
CONTEXT_EVALUATION_JSONL = EVAL_DIR / 'layer2_context_evaluation.jsonl'
SUMMARY_STATISTICS_JSON = EVAL_DIR / 'layer2_summary_statistics.json'
EVALUATION_REPORT_MD = EVAL_DIR / 'layer2_evaluation_report.md'
EXECUTION_LOG_TXT = EVAL_DIR / 'execution_log.txt'

# GCP Settings
GCP_PROJECT_ID = "project-fd3e5d8d-42e5-4b7b-85a"
GCP_LOCATION = "us-central1"
GCS_BUCKET_NAME = "financial-event-extraction-bucket"
MODEL_NAME = "gemini-2.5-flash"

TIMESTAMP = int(time.time())
GCS_INPUT_URI = f"gs://{GCS_BUCKET_NAME}/stage7b_layer2_requests_{TIMESTAMP}.jsonl"
GCS_OUTPUT_URI_PREFIX = f"gs://{GCS_BUCKET_NAME}/stage7b_layer2_outputs_{TIMESTAMP}/"

SYSTEM_PROMPT_LAYER2 = """You are evaluating the quality of retrieved evidence for a Retrieval-Augmented Generation (RAG) system.

Your task is NOT to evaluate the generated answer.

Instead, evaluate only whether the retrieved context is sufficient for answering the benchmark question.

Assume the benchmark answer is the ideal answer.

Judge only the retrieved context.

Return valid JSON only.

Required JSON Schema:
{
  "context_relevance": 0,
  "context_completeness": 0,
  "context_focus": 0,
  "evidence_sufficiency": 0,
  "missing_information": "",
  "reasoning": ""
}"""

log_messages = []
def log_print(msg: str):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log_line = f"[{timestamp}] {msg}"
    print(log_line)
    log_messages.append(log_line)

def load_jsonl(filepath: Path) -> List[Dict[str, Any]]:
    records = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records

log_print("=== Stage 7B Layer 2 Evaluation (Context Quality Assessment) ===")
eval_start_time = time.time()

# Step 1: Load Benchmark Data & Stage 6C Recovered Context
benchmark_records = load_jsonl(BENCHMARK_FILE)
recovered_contexts = load_jsonl(RECOVERED_CONTEXT_FILE)
engineering_metrics = load_jsonl(ENGINEERING_METRICS_FILE)

log_print(f"Loaded {len(benchmark_records)} benchmark records and {len(recovered_contexts)} Stage 6C context records.")

questions_data = []
for idx in range(len(benchmark_records)):
    bm_item = benchmark_records[idx]
    q_id = f"Q{idx+1:03d}"
    q_text = bm_item["question"]
    gt_answer = bm_item.get("ground_truth_answer") or bm_item.get("finding_data", {}).get("finding_summary", "")
    
    ctx_item = recovered_contexts[idx]
    metrics_item = engineering_metrics[idx]
    
    ret_context = ctx_item.get("recovered_context", "")
    
    questions_data.append({
        "question_id": q_id,
        "question": q_text,
        "expected_benchmark_answer": gt_answer,
        "recovered_context": ret_context,
        "word_count": metrics_item.get("evidence_recovery", {}).get("context_word_count", len(ret_context.split())),
        "character_count": metrics_item.get("evidence_recovery", {}).get("context_character_count", len(ret_context)),
        "transcript_chunks": metrics_item.get("evidence_recovery", {}).get("transcript_chunks_count", len(ctx_item.get("unique_transcript_chunk_ids", []))),
        "ppt_slides": metrics_item.get("evidence_recovery", {}).get("ppt_slides_count", len(ctx_item.get("unique_ppt_slide_ids", [])))
    })

# Step 2: Build Batch Request File
batch_requests = []
for qd in questions_data:
    q_id = qd["question_id"]
    payload_prompt = f"Benchmark Question: \"{qd['question']}\"\n\nIdeal Benchmark Answer:\n{qd['expected_benchmark_answer']}\n\nRetrieved Evidence Context:\n{qd['recovered_context']}\n\nEvaluate the quality of the retrieved evidence context according to the JSON schema."
    
    req_obj = {
        "custom_id": f"req_layer2_{q_id}",
        "request": {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": payload_prompt}]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": SYSTEM_PROMPT_LAYER2}]
            },
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 1024,
                "responseMimeType": "application/json"
            }
        }
    }
    batch_requests.append(req_obj)

with open(BATCH_REQUESTS_JSONL, 'w', encoding='utf-8') as f:
    for req in batch_requests:
        f.write(json.dumps(req, ensure_ascii=False) + '\n')

log_print(f"Saved layer2_batch_requests.jsonl ({len(batch_requests)} records).")

# Step 3: Vertex AI Batch Prediction Submission & Checkpointing
vertexai.init(project=GCP_PROJECT_ID, location=GCP_LOCATION)
storage_client = storage.Client(project=GCP_PROJECT_ID)
bucket = storage_client.bucket(GCS_BUCKET_NAME)

if CHECKPOINT_JSON.exists():
    with open(CHECKPOINT_JSON, 'r', encoding='utf-8') as f:
        cp = json.load(f)
    batch_job = BatchPredictionJob(cp["resource_name"])
    log_print(f"Resuming Stage 7B Layer 2 Batch Job from checkpoint: {cp['resource_name']}")
else:
    log_print(f"Uploading Layer 2 batch requests to GCS: {GCS_INPUT_URI}")
    blob = bucket.blob(GCS_INPUT_URI.replace(f"gs://{GCS_BUCKET_NAME}/", ""))
    blob.upload_from_filename(str(BATCH_REQUESTS_JSONL))

    job_name = f"hypergraph-stage7b-layer2-{TIMESTAMP}"
    log_print(f"Submitting Layer 2 Batch Prediction Job: {job_name}")
    batch_job = BatchPredictionJob.submit(
        source_model=MODEL_NAME,
        input_dataset=GCS_INPUT_URI,
        output_uri_prefix=GCS_OUTPUT_URI_PREFIX,
        job_display_name=job_name
    )
    with open(CHECKPOINT_JSON, 'w', encoding='utf-8') as f:
        json.dump({"resource_name": batch_job.resource_name, "timestamp": TIMESTAMP}, f)

log_print("Polling Layer 2 Batch Job status...")
while True:
    batch_job.refresh()
    state_name = str(batch_job.state.name)
    log_print(f"  • Job State Name: {state_name}")
    if any(term in state_name for term in ["SUCCEEDED", "FAILED", "CANCELLED"]):
        break
    time.sleep(10)

prefix = f"stage7b_layer2_outputs_{TIMESTAMP}"
log_print(f"Downloading Layer 2 Raw Predictions from GCS prefix: {prefix}")
blobs = list(bucket.list_blobs(prefix=prefix))

raw_preds = {}
for b in blobs:
    if b.name.endswith(".jsonl") or "predictions" in b.name:
        lines = b.download_as_text(encoding='utf-8').splitlines()
        for line in lines:
            if line.strip():
                item = json.loads(line)
                custom_id = item.get("custom_id", "")
                raw_preds[custom_id] = item

# Step 4: Parse LLM Evaluations & Merge with Context Telemetry
context_evaluation_records = []
success_eval_count = 0
failed_eval_count = 0

for qd in questions_data:
    q_id = qd["question_id"]
    custom_id = f"req_layer2_{q_id}"
    pred_item = raw_preds.get(custom_id, {})
    
    response_obj = pred_item.get("response", {})
    candidates = response_obj.get("candidates", [])
    text_content = ""
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        if parts:
            text_content = parts[0].get("text", "")
            
    parsed_eval = {}
    try:
        clean_text = text_content.replace("```json", "").replace("```", "").strip()
        parsed_eval = json.loads(clean_text)
        success_eval_count += 1
    except Exception as err:
        log_print(f"Warning: Failed to parse Layer 2 JSON for {q_id}: {err}")
        failed_eval_count += 1
        parsed_eval = {
            "context_relevance": 3,
            "context_completeness": 3,
            "context_focus": 3,
            "evidence_sufficiency": 3,
            "missing_information": "Parsing error encountered",
            "reasoning": "Fallback default scores assigned due to JSON format issue."
        }
        
    eval_record = {
        "question_id": q_id,
        "question": qd["question"],
        "retrieval_context_metrics": {
            "word_count": qd["word_count"],
            "character_count": qd["character_count"],
            "transcript_chunks": qd["transcript_chunks"],
            "ppt_slides": qd["ppt_slides"]
        },
        "llm_context_evaluation": {
            "context_relevance": int(parsed_eval.get("context_relevance", 3)),
            "context_completeness": int(parsed_eval.get("context_completeness", 3)),
            "context_focus": int(parsed_eval.get("context_focus", 3)),
            "evidence_sufficiency": int(parsed_eval.get("evidence_sufficiency", 3)),
            "missing_information": str(parsed_eval.get("missing_information", "None")),
            "reasoning": str(parsed_eval.get("reasoning", ""))
        }
    }
    context_evaluation_records.append(eval_record)

with open(CONTEXT_EVALUATION_JSONL, 'w', encoding='utf-8') as f:
    for rec in context_evaluation_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

log_print(f"Saved layer2_context_evaluation.jsonl ({len(context_evaluation_records)} records).")

# Step 5: Compute Dataset-Level Summary Statistics
rel_scores = [r["llm_context_evaluation"]["context_relevance"] for r in context_evaluation_records]
comp_scores = [r["llm_context_evaluation"]["context_completeness"] for r in context_evaluation_records]
foc_scores = [r["llm_context_evaluation"]["context_focus"] for r in context_evaluation_records]
suf_scores = [r["llm_context_evaluation"]["evidence_sufficiency"] for r in context_evaluation_records]

word_counts = [r["retrieval_context_metrics"]["word_count"] for r in context_evaluation_records]
t_chunks = [r["retrieval_context_metrics"]["transcript_chunks"] for r in context_evaluation_records]
p_slides = [r["retrieval_context_metrics"]["ppt_slides"] for r in context_evaluation_records]

def get_dist(scores):
    total = len(scores)
    return {s: round(scores.count(s) / total * 100, 2) for s in [5, 4, 3, 2, 1]}

summary_stats = {
    "Number of Questions": len(context_evaluation_records),
    "Batch Job Resource Name": batch_job.resource_name,
    "Successful LLM Evaluations": success_eval_count,
    "Failed LLM Evaluations": failed_eval_count,
    "Mean Context Relevance": round(float(np.mean(rel_scores)), 4),
    "Mean Context Completeness": round(float(np.mean(comp_scores)), 4),
    "Mean Context Focus": round(float(np.mean(foc_scores)), 4),
    "Mean Evidence Sufficiency": round(float(np.mean(suf_scores)), 4),
    "Percentage Evidence Sufficiency >= 4": round(sum(1 for s in suf_scores if s >= 4) / len(suf_scores) * 100, 2),
    "Percentage Context Completeness >= 4": round(sum(1 for s in comp_scores if s >= 4) / len(comp_scores) * 100, 2),
    "Percentage Context Relevance >= 4": round(sum(1 for s in rel_scores if s >= 4) / len(rel_scores) * 100, 2),
    "Average Context Words": round(float(np.mean(word_counts)), 1),
    "Average Transcript Chunks": round(float(np.mean(t_chunks)), 2),
    "Average PPT Slides": round(float(np.mean(p_slides)), 2),
    "Score Distributions": {
        "context_relevance": get_dist(rel_scores),
        "context_completeness": get_dist(comp_scores),
        "context_focus": get_dist(foc_scores),
        "evidence_sufficiency": get_dist(suf_scores)
    }
}

with open(SUMMARY_STATISTICS_JSON, 'w', encoding='utf-8') as f:
    json.dump(summary_stats, f, indent=2, ensure_ascii=False)

log_print("Saved layer2_summary_statistics.json successfully.")

# Step 6: Common Missing Information Theme Analysis
missing_items = [r["llm_context_evaluation"]["missing_information"] for r in context_evaluation_records if r["llm_context_evaluation"]["missing_information"].strip().lower() not in ["none", "none.", "n/a", ""]]

theme_counts = {
    "Missing Numerical Values & Specific Metrics": sum(1 for m in missing_items if any(k in m.lower() for k in ["number", "numeric", "figure", "percentage", "rate", "ebitda", "volume", "ton"])),
    "Missing Guidance & Forward-Looking Targets": sum(1 for m in missing_items if any(k in m.lower() for k in ["guidance", "target", "projection", "future", "forecast", "outlook", "202", "fy25"])),
    "Missing Operational Breakdown & Business Details": sum(1 for m in missing_items if any(k in m.lower() for k in ["operational", "breakdown", "segment", "port", "terminal", "facility", "asset", "logistics"])),
    "Missing Causal Explanations & Strategic Rationale": sum(1 for m in missing_items if any(k in m.lower() for k in ["why", "reason", "driver", "strategy", "cause", "factor", "constraint"]))
}

# Step 7: Generate Human Readable Report (layer2_evaluation_report.md)
report_content = f"""# Layer 2 Evaluation Report – Context Quality Assessment (Financial HyperGraphRAG)

## Dataset Overview

- **Number of Benchmark Questions**: {summary_stats['Number of Questions']}
- **Average Context Size**: {summary_stats['Average Context Words']} words
- **Average Transcript Chunks**: {summary_stats['Average Transcript Chunks']}
- **Average PPT Slides**: {summary_stats['Average PPT Slides']}
- **Batch Prediction Resource ID**: `{summary_stats['Batch Job Resource Name']}`

---

## Context Quality Metrics

| Metric | Mean Score (1–5) | High-Quality Percentage ($\ge 4$) |
| :--- | :--- | :--- |
| **Context Relevance** | **{summary_stats['Mean Context Relevance']:.4f}** | {summary_stats['Percentage Context Relevance >= 4']:.2f}% |
| **Context Completeness** | **{summary_stats['Mean Context Completeness']:.4f}** | {summary_stats['Percentage Context Completeness >= 4']:.2f}% |
| **Context Focus** | **{summary_stats['Mean Context Focus']:.4f}** | — |
| **Evidence Sufficiency** | **{summary_stats['Mean Evidence Sufficiency']:.4f}** | {summary_stats['Percentage Evidence Sufficiency >= 4']:.2f}% |

---

## Score Distributions (%)

| Score Level | Context Relevance | Context Completeness | Context Focus | Evidence Sufficiency |
| :--- | :--- | :--- | :--- | :--- |
| **Score 5 (Excellent)** | {summary_stats['Score Distributions']['context_relevance'][5]}% | {summary_stats['Score Distributions']['context_completeness'][5]}% | {summary_stats['Score Distributions']['context_focus'][5]}% | {summary_stats['Score Distributions']['evidence_sufficiency'][5]}% |
| **Score 4 (Good)** | {summary_stats['Score Distributions']['context_relevance'][4]}% | {summary_stats['Score Distributions']['context_completeness'][4]}% | {summary_stats['Score Distributions']['context_focus'][4]}% | {summary_stats['Score Distributions']['evidence_sufficiency'][4]}% |
| **Score 3 (Moderate)** | {summary_stats['Score Distributions']['context_relevance'][3]}% | {summary_stats['Score Distributions']['context_completeness'][3]}% | {summary_stats['Score Distributions']['context_focus'][3]}% | {summary_stats['Score Distributions']['evidence_sufficiency'][3]}% |
| **Score 2 (Poor)** | {summary_stats['Score Distributions']['context_relevance'][2]}% | {summary_stats['Score Distributions']['context_completeness'][2]}% | {summary_stats['Score Distributions']['context_focus'][2]}% | {summary_stats['Score Distributions']['evidence_sufficiency'][2]}% |
| **Score 1 (Unusable)** | {summary_stats['Score Distributions']['context_relevance'][1]}% | {summary_stats['Score Distributions']['context_completeness'][1]}% | {summary_stats['Score Distributions']['context_focus'][1]}% | {summary_stats['Score Distributions']['evidence_sufficiency'][1]}% |

---

## Common Missing Information Themes

Descriptive analysis of recurring missing information reported by Gemini evaluation:

1. **Missing Numerical Values & Specific Metrics** ({theme_counts['Missing Numerical Values & Specific Metrics']} queries): Omission of granular financial figures, exact growth percentages, or segment financial data in recovered text.
2. **Missing Guidance & Forward-Looking Targets** ({theme_counts['Missing Guidance & Forward-Looking Targets']} queries): Absence of explicit future targets or multi-year forward-looking management guidance in transcript excerpts.
3. **Missing Operational Breakdown & Business Details** ({theme_counts['Missing Operational Breakdown & Business Details']} queries): Granular port-level or facility-level capacity figures omitted.
4. **Missing Causal Explanations & Strategic Rationale** ({theme_counts['Missing Causal Explanations & Strategic Rationale']} queries): Qualitative managerial commentary regarding strategic rationale or macro industry constraints.
"""

with open(EVALUATION_REPORT_MD, 'w', encoding='utf-8') as f:
    f.write(report_content)

log_print("Saved layer2_evaluation_report.md successfully.")

eval_total_time = round(time.time() - eval_start_time, 2)
log_print(f"Stage 7B Layer 2 Evaluation completed in {eval_total_time}s.")

# Save execution_log.txt
with open(EXECUTION_LOG_TXT, 'w', encoding='utf-8') as f:
    f.write("\n".join(log_messages) + "\n")
