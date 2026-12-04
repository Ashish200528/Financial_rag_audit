import json
import os
import re
import sys
import time
import random
import datetime
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple, Optional

import numpy as np
import torch
import faiss
from sentence_transformers import SentenceTransformer

import google.auth
from google.cloud import storage
import vertexai
from vertexai.batch_prediction import BatchPredictionJob

# Multi-threading optimization
torch.set_num_threads(max(1, os.cpu_count() or 8))

# File Paths Setup
BENCHMARK_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph\Hypergraph\Stage6C_Full_Benchmark')
HYPERGRAPH_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph\Hypergraph')
RAG_DIR = Path(r'd:\Internship\Paper 1\RAG\Hypergraph')

BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)

BENCHMARK_FILE = HYPERGRAPH_DIR / 'ADANIPORTS_Final_Benchmark.txt'
HYPEREDGES_FILE = HYPERGRAPH_DIR / 'Financial_Hyperedges.jsonl'
FAISS_INDEX_FILE = HYPERGRAPH_DIR / 'financial_hypergraph.index'
METADATA_MAPPING_FILE = HYPERGRAPH_DIR / 'hyperedge_metadata_mapping.json'

TRANSCRIPT_CORPUS_FILE = RAG_DIR / 'ADANIPORTS_FY24_Transcript_Only.jsonl'
PPT_CORPUS_FILE = RAG_DIR / 'ADANIPORTS_FY24_PPT_Only.jsonl'

# Intermediate and Final Deliverable Artifact Paths
QUERY_UNDERSTANDING_JSONL = BENCHMARK_DIR / 'query_understanding.jsonl'
RETRIEVAL_REPRESENTATION_JSONL = BENCHMARK_DIR / 'retrieval_representation.jsonl'
RETRIEVAL_RESULTS_JSONL = BENCHMARK_DIR / 'retrieval_results.jsonl'
RECOVERED_CONTEXT_JSONL = BENCHMARK_DIR / 'recovered_context.jsonl'
FINAL_GENERATION_PROMPTS_JSONL = BENCHMARK_DIR / 'Final_Generation_Prompts.jsonl'
GENERATED_ANSWERS_JSONL = BENCHMARK_DIR / 'generated_answers.jsonl'
ENGINEERING_METRICS_JSONL = BENCHMARK_DIR / 'engineering_metrics.jsonl'
FULL_RESULTS_JSONL = BENCHMARK_DIR / 'HyperGraphRAG_Full_Benchmark_Results.jsonl'

BATCH_REQUESTS_PASS1 = BENCHMARK_DIR / 'batch_requests_pass1.jsonl'
CHECKPOINT_PASS1 = BENCHMARK_DIR / 'checkpoint_pass1.json'

BATCH_REQUESTS_PASS2 = BENCHMARK_DIR / 'batch_requests_pass2.jsonl'
CHECKPOINT_PASS2 = BENCHMARK_DIR / 'checkpoint_pass2.json'

# GCP Configuration
GCP_PROJECT_ID = "project-fd3e5d8d-42e5-4b7b-85a"
GCP_LOCATION = "us-central1"
GCS_BUCKET_NAME = "financial-event-extraction-bucket"
MODEL_NAME = "gemini-2.5-flash"

TIMESTAMP = int(time.time())
GCS_INPUT_PASS1_URI = f"gs://{GCS_BUCKET_NAME}/stage6c_qu_requests_full_{TIMESTAMP}.jsonl"
GCS_OUTPUT_PASS1_URI_PREFIX = f"gs://{GCS_BUCKET_NAME}/stage6c_qu_outputs_full_{TIMESTAMP}/"

GCS_INPUT_PASS2_URI = f"gs://{GCS_BUCKET_NAME}/stage6c_ans_requests_full_{TIMESTAMP}.jsonl"
GCS_OUTPUT_PASS2_URI_PREFIX = f"gs://{GCS_BUCKET_NAME}/stage6c_ans_outputs_full_{TIMESTAMP}/"

SYSTEM_PROMPT_PASS1 = """You are a Financial Query Understanding System.

Your task is NOT to answer the question.

Your task is to analyze a financial question and convert it into a structured semantic query representation for retrieval.

The output will later be embedded and matched against Financial Hyperedges.

Use only the information explicitly contained in the question.

Do not infer facts.

Priority Rule for Financial Metrics:

If the user's question explicitly mentions one or more financial metrics (Revenue, EBITDA, PAT, Margin, Cargo Volume, Net Debt, ROCE, CapEx, Cash Flow, Guidance, etc.), those metrics MUST always appear in the extracted "financial_metrics" field.

Do not replace explicitly mentioned financial metrics with related operational concepts.

Only include additional inferred metrics if they clearly improve retrieval.

Always prioritize the metrics explicitly stated in the question.

Return

1. Original Question
2. Retrieval Intent
3. Business Entities
4. Financial Metrics
5. Financial Dimensions
6. Time Period
7. Statement Type
8. Retrieval Summary
9. Retrieval Keywords

The Retrieval Summary should describe what information should be retrieved.

Do NOT answer the question.

Return only valid JSON.

{
    "original_question":"",
    "retrieval_intent":"",
    "business_entities":[],
    "financial_metrics":[],
    "financial_dimensions":[],
    "time_period":null,
    "statement_type":"",
    "retrieval_summary":"",
    "retrieval_keywords":[]
}"""

SYSTEM_PROMPT_PASS2 = """You are a Financial Question Answering System.

Answer the user's question using ONLY the supplied evidence.

The evidence consists of transcript excerpts and investor presentation slides retrieved from a Financial HyperGraphRAG system.

Rules

1. Use only the supplied evidence.

2. Do not use external knowledge.

3. Do not infer unsupported facts.

4. Combine multiple evidence pieces when they describe the same financial fact.

5. Preserve numerical values exactly.

6. Preserve financial terminology.

7. If the supplied evidence is insufficient, explicitly state that the available evidence is insufficient.

Return only valid JSON.

{
    "answer":"",
    "confidence":""
}"""

def load_jsonl(filepath: Path) -> List[Dict[str, Any]]:
    records = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records

print("=== Stage 6C Full Benchmark Pipeline Execution (115 Questions) ===")
pipeline_start_time = time.time()

# Step 1: Load All 115 Benchmark Questions
all_benchmark_records = load_jsonl(BENCHMARK_FILE)

questions_data = []
for idx, record in enumerate(all_benchmark_records):
    q_id = f"Q{idx+1:03d}"
    q_text = record["question"]
    gt_answer = record.get("ground_truth_answer") or record.get("finding_data", {}).get("finding_summary", "")
    questions_data.append({
        "question_id": q_id,
        "original_index": idx,
        "question": q_text,
        "expected_benchmark_answer": gt_answer
    })

print(f"Loaded all {len(questions_data)} benchmark questions ({questions_data[0]['question_id']} to {questions_data[-1]['question_id']}).")

# Step 2: Pass 1 Batch Prediction — Query Understanding (Vertex AI Batch)
vertexai.init(project=GCP_PROJECT_ID, location=GCP_LOCATION)
storage_client = storage.Client(project=GCP_PROJECT_ID)
bucket = storage_client.bucket(GCS_BUCKET_NAME)

batch_requests_p1 = []
for qd in questions_data:
    q_id = qd["question_id"]
    q_text = qd["question"]
    payload_prompt = f"Financial Question: \"{q_text}\"\n\nExtract structured semantic query representation."
    req_obj = {
        "custom_id": f"req_pass1_{q_id}",
        "request": {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": payload_prompt}]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": SYSTEM_PROMPT_PASS1}]
            },
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json"
            }
        }
    }
    batch_requests_p1.append(req_obj)

with open(BATCH_REQUESTS_PASS1, 'w', encoding='utf-8') as f:
    for req in batch_requests_p1:
        f.write(json.dumps(req, ensure_ascii=False) + '\n')

if CHECKPOINT_PASS1.exists():
    with open(CHECKPOINT_PASS1, 'r', encoding='utf-8') as f:
        cp1 = json.load(f)
    batch_job_p1 = BatchPredictionJob(cp1["resource_name"])
    print(f"Resuming Pass 1 Batch Job from checkpoint: {cp1['resource_name']}")
else:
    print(f"Uploading Pass 1 requests to GCS: {GCS_INPUT_PASS1_URI}")
    blob_p1 = bucket.blob(GCS_INPUT_PASS1_URI.replace(f"gs://{GCS_BUCKET_NAME}/", ""))
    blob_p1.upload_from_filename(str(BATCH_REQUESTS_PASS1))

    job_name_p1 = f"hypergraph-pass1-qu-full-{TIMESTAMP}"
    print(f"Submitting Pass 1 Batch Prediction Job: {job_name_p1}")
    batch_job_p1 = BatchPredictionJob.submit(
        source_model=MODEL_NAME,
        input_dataset=GCS_INPUT_PASS1_URI,
        output_uri_prefix=GCS_OUTPUT_PASS1_URI_PREFIX,
        job_display_name=job_name_p1
    )
    with open(CHECKPOINT_PASS1, 'w', encoding='utf-8') as f:
        json.dump({"resource_name": batch_job_p1.resource_name, "timestamp": TIMESTAMP}, f)

print("Polling Pass 1 Batch Job status...")
while True:
    batch_job_p1.refresh()
    state_name = str(batch_job_p1.state.name)
    print(f"  • [{time.strftime('%H:%M:%S')}] Pass 1 Job State: {state_name}")
    if any(term in state_name for term in ["SUCCEEDED", "FAILED", "CANCELLED"]):
        break
    time.sleep(10)

prefix_p1 = f"stage6c_qu_outputs_full_{TIMESTAMP}"
print(f"Downloading Pass 1 Raw Predictions from GCS prefix: {prefix_p1}")
blobs_p1 = list(bucket.list_blobs(prefix=prefix_p1))

raw_preds_p1 = {}
for b in blobs_p1:
    if b.name.endswith(".jsonl") or "predictions" in b.name:
        lines = b.download_as_text(encoding='utf-8').splitlines()
        for line in lines:
            if line.strip():
                item = json.loads(line)
                custom_id = item.get("custom_id", "")
                raw_preds_p1[custom_id] = item

query_understanding_records = []
for qd in questions_data:
    q_id = qd["question_id"]
    custom_id = f"req_pass1_{q_id}"
    pred_item = raw_preds_p1.get(custom_id, {})
    
    response_obj = pred_item.get("response", {})
    candidates = response_obj.get("candidates", [])
    text_content = ""
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        if parts:
            text_content = parts[0].get("text", "")
            
    parsed_json = {}
    try:
        clean_text = re.sub(r"```json|```", "", text_content).strip()
        parsed_json = json.loads(clean_text)
    except Exception as err:
        print(f"Warning: Failed to parse JSON for {q_id}: {err}")
        parsed_json = {
            "original_question": qd["question"],
            "retrieval_intent": "financial_query",
            "business_entities": [],
            "financial_metrics": [],
            "financial_dimensions": [],
            "time_period": None,
            "statement_type": "",
            "retrieval_summary": qd["question"],
            "retrieval_keywords": []
        }
        
    qu_rec = {
        "question_id": q_id,
        "question": qd["question"],
        "expected_benchmark_answer": qd["expected_benchmark_answer"],
        "semantic_query_frame": parsed_json,
        "pass1_batch_job_id": batch_job_p1.resource_name,
        "pass1_status": "SUCCESS" if parsed_json else "PARSE_FAILED"
    }
    query_understanding_records.append(qu_rec)

with open(QUERY_UNDERSTANDING_JSONL, 'w', encoding='utf-8') as f:
    for rec in query_understanding_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved query_understanding.jsonl ({len(query_understanding_records)} records)")

# Step 3: Construct Retrieval Representation
retrieval_rep_records = []
for qu_rec in query_understanding_records:
    q_id = qu_rec["question_id"]
    sqf = qu_rec["semantic_query_frame"]
    
    sections = []
    sections.append(f"Original Question:\n{sqf.get('original_question') or qu_rec['question']}")
    
    intent = sqf.get('retrieval_intent')
    if intent:
        sections.append(f"Intent:\n{intent}")
        
    summary = sqf.get('retrieval_summary')
    if summary:
        sections.append(f"Summary:\n{summary}")
        
    ents = sqf.get('business_entities')
    if ents:
        sections.append("Business Entities:\n" + ", ".join(ents))
        
    mets = sqf.get('financial_metrics')
    if mets:
        sections.append("Financial Metrics:\n" + ", ".join(mets))
        
    dims = sqf.get('financial_dimensions')
    if dims:
        sections.append("Financial Dimensions:\n" + ", ".join(dims))
        
    tp = sqf.get('time_period')
    if tp:
        sections.append(f"Time Period:\n{tp if isinstance(tp, str) else ', '.join(tp)}")
        
    st = sqf.get('statement_type')
    if st:
        sections.append(f"Statement Type:\n{st}")
        
    ret_text = "\n\n".join(sections)
    
    ret_rep_item = {
        "question_id": q_id,
        "question": qu_rec["question"],
        "retrieval_text": ret_text
    }
    retrieval_rep_records.append(ret_rep_item)

with open(RETRIEVAL_REPRESENTATION_JSONL, 'w', encoding='utf-8') as f:
    for item in retrieval_rep_records:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')

print(f"Saved retrieval_representation.jsonl ({len(retrieval_rep_records)} records)")

# Step 4: Top-10 Hypergraph Dense Retrieval (BGE-large + FAISS k=10)
print("Loading BAAI/bge-large-en-v1.5 and FAISS index for k=10...")
bge_model = SentenceTransformer('BAAI/bge-large-en-v1.5')
bge_model.max_seq_length = 512

faiss_index = faiss.read_index(str(FAISS_INDEX_FILE))
metadata_mapping = json.load(open(METADATA_MAPPING_FILE, 'r', encoding='utf-8'))

retrieval_results_records = []
embedding_times = []
faiss_search_times = []

for item in retrieval_rep_records:
    q_id = item["question_id"]
    ret_text = item["retrieval_text"]
    
    t0_emb = time.time()
    q_emb = bge_model.encode([ret_text], normalize_embeddings=True)
    q_emb = np.array(q_emb, dtype=np.float32)
    t1_emb = time.time()
    emb_time = round(t1_emb - t0_emb, 4)
    embedding_times.append(emb_time)
    
    t0_search = time.time()
    distances, indices = faiss_index.search(q_emb, k=10) # k=10 frozen depth
    t1_search = time.time()
    search_time = round(t1_search - t0_search, 4)
    faiss_search_times.append(search_time)
    
    top10_hyperedges = []
    for rank, (idx, score) in enumerate(zip(indices[0], distances[0]), 1):
        meta = metadata_mapping[str(idx)]
        top10_hyperedges.append({
            "rank": rank,
            "similarity_score": round(float(score), 4),
            "hyperedge_id": meta["hyperedge_id"],
            "canonical_event_name": meta["canonical_event_name"],
            "construction_type": meta["construction_type"],
            "member_events": meta["member_events"],
            "chunk_ids": meta["chunk_ids"],
            "slide_ids": meta["slide_ids"]
        })
        
    ret_res = {
        "question_id": q_id,
        "question": item["question"],
        "retrieved_hyperedges": top10_hyperedges,
        "embedding_latency_seconds": emb_time,
        "faiss_search_latency_seconds": search_time
    }
    retrieval_results_records.append(ret_res)

with open(RETRIEVAL_RESULTS_JSONL, 'w', encoding='utf-8') as f:
    for rec in retrieval_results_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved retrieval_results.jsonl ({len(retrieval_results_records)} records)")

# Step 5: Evidence Recovery & Deduplication
transcript_corpus = load_jsonl(TRANSCRIPT_CORPUS_FILE)
ppt_corpus = load_jsonl(PPT_CORPUS_FILE)

transcript_chunk_map = {c["chunk_id"]: c for c in transcript_corpus if "chunk_id" in c}
ppt_slide_map = {}
for s in ppt_corpus:
    if "chunk_id" in s:
        ppt_slide_map[s["chunk_id"]] = s
    for lsid in s.get("metadata", {}).get("linked_slide_ids", []):
        ppt_slide_map[lsid] = s

recovered_context_records = []
final_generation_prompts_records = []

for idx_q, ret_res in enumerate(retrieval_results_records):
    q_id = ret_res["question_id"]
    q_text = ret_res["question"]
    top10 = ret_res["retrieved_hyperedges"]
    
    all_member_events = []
    raw_chunk_ids = []
    raw_slide_ids = []
    
    for h in top10:
        all_member_events.extend(h.get("member_events", []))
        raw_chunk_ids.extend(h.get("chunk_ids", []))
        raw_slide_ids.extend(h.get("slide_ids", []))
        
    unique_member_events = sorted(list(set(all_member_events)))
    unique_chunk_ids = sorted(list(set(raw_chunk_ids)))
    unique_slide_ids = sorted(list(set(raw_slide_ids)))
    
    dup_chunks_removed = len(raw_chunk_ids) - len(unique_chunk_ids)
    dup_slides_removed = len(raw_slide_ids) - len(unique_slide_ids)
    
    context_blocks = []
    
    transcript_blocks = []
    for cid in unique_chunk_ids:
        chunk_obj = transcript_chunk_map.get(cid)
        if chunk_obj and chunk_obj.get("text"):
            transcript_blocks.append(f"[Transcript Chunk ID: {cid}]\n{chunk_obj['text'].strip()}")
            
    if transcript_blocks:
        context_blocks.append("--- Transcript Evidence Excerpts ---\n" + "\n\n".join(transcript_blocks))
        
    ppt_blocks = []
    for sid in unique_slide_ids:
        slide_obj = ppt_slide_map.get(sid)
        if slide_obj and slide_obj.get("text"):
            ppt_blocks.append(f"[Presentation Slide ID: {sid}]\n{slide_obj['text'].strip()}")
            
    if ppt_blocks:
        context_blocks.append("--- Investor Presentation Evidence Slides ---\n" + "\n\n".join(ppt_blocks))
        
    recovered_context_text = "\n\n========================================\n\n".join(context_blocks)
    
    context_char_count = len(recovered_context_text)
    context_token_count = len(recovered_context_text.split())
    
    exact_gemini_prompt = f"Question: \"{q_text}\"\n\nSupplied Evidence:\n{recovered_context_text}\n\nAnswer the question strictly using the supplied evidence."
    
    ctx_rec = {
        "question_id": q_id,
        "question": q_text,
        "expected_benchmark_answer": questions_data[idx_q]["expected_benchmark_answer"],
        "recovered_context": recovered_context_text,
        "exact_gemini_prompt": exact_gemini_prompt,
        "unique_member_events": unique_member_events,
        "unique_transcript_chunk_ids": unique_chunk_ids,
        "unique_ppt_slide_ids": unique_slide_ids,
        "duplicate_transcript_chunks_removed": dup_chunks_removed,
        "duplicate_ppt_slides_removed": dup_slides_removed,
        "context_character_count": context_char_count,
        "context_word_count": context_token_count
    }
    recovered_context_records.append(ctx_rec)
    
    final_generation_prompts_records.append({
        "question_id": q_id,
        "question": q_text,
        "retrieved_hyperedges": [
            {
                "hyperedge_id": h["hyperedge_id"],
                "canonical_event_name": h["canonical_event_name"],
                "similarity_score": h["similarity_score"]
            } for h in top10
        ],
        "retrieved_evidence": {
            "transcript_chunk_ids": unique_chunk_ids,
            "ppt_slide_ids": unique_slide_ids
        },
        "exact_prompt_sent_to_gemini": exact_gemini_prompt
    })

with open(RECOVERED_CONTEXT_JSONL, 'w', encoding='utf-8') as f:
    for rec in recovered_context_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

with open(FINAL_GENERATION_PROMPTS_JSONL, 'w', encoding='utf-8') as f:
    for rec in final_generation_prompts_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved recovered_context.jsonl ({len(recovered_context_records)} records)")
print(f"Saved Final_Generation_Prompts.jsonl ({len(final_generation_prompts_records)} records)")

# Step 6: Pass 2 Batch Prediction — Answer Generation (Vertex AI Batch)
batch_requests_p2 = []
for ctx_rec in recovered_context_records:
    q_id = ctx_rec["question_id"]
    payload_prompt = ctx_rec["exact_gemini_prompt"]
    req_obj = {
        "custom_id": f"req_pass2_{q_id}",
        "request": {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": payload_prompt}]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": SYSTEM_PROMPT_PASS2}]
            },
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 2048,
                "responseMimeType": "application/json"
            }
        }
    }
    batch_requests_p2.append(req_obj)

with open(BATCH_REQUESTS_PASS2, 'w', encoding='utf-8') as f:
    for req in batch_requests_p2:
        f.write(json.dumps(req, ensure_ascii=False) + '\n')

if CHECKPOINT_PASS2.exists():
    with open(CHECKPOINT_PASS2, 'r', encoding='utf-8') as f:
        cp2 = json.load(f)
    batch_job_p2 = BatchPredictionJob(cp2["resource_name"])
    print(f"Resuming Pass 2 Batch Job from checkpoint: {cp2['resource_name']}")
else:
    print(f"Uploading Pass 2 requests to GCS: {GCS_INPUT_PASS2_URI}")
    blob_p2 = bucket.blob(GCS_INPUT_PASS2_URI.replace(f"gs://{GCS_BUCKET_NAME}/", ""))
    blob_p2.upload_from_filename(str(BATCH_REQUESTS_PASS2))

    job_name_p2 = f"hypergraph-pass2-ans-full-{TIMESTAMP}"
    print(f"Submitting Pass 2 Batch Prediction Job: {job_name_p2}")
    batch_job_p2 = BatchPredictionJob.submit(
        source_model=MODEL_NAME,
        input_dataset=GCS_INPUT_PASS2_URI,
        output_uri_prefix=GCS_OUTPUT_PASS2_URI_PREFIX,
        job_display_name=job_name_p2
    )
    with open(CHECKPOINT_PASS2, 'w', encoding='utf-8') as f:
        json.dump({"resource_name": batch_job_p2.resource_name, "timestamp": TIMESTAMP}, f)

print("Polling Pass 2 Batch Job status...")
while True:
    batch_job_p2.refresh()
    state_name = str(batch_job_p2.state.name)
    print(f"  • [{time.strftime('%H:%M:%S')}] Pass 2 Job State: {state_name}")
    if any(term in state_name for term in ["SUCCEEDED", "FAILED", "CANCELLED"]):
        break
    time.sleep(10)

prefix_p2 = f"stage6c_ans_outputs_full_{TIMESTAMP}"
print(f"Downloading Pass 2 Raw Predictions from GCS prefix: {prefix_p2}")
blobs_p2 = list(bucket.list_blobs(prefix=prefix_p2))

raw_preds_p2 = {}
for b in blobs_p2:
    if b.name.endswith(".jsonl") or "predictions" in b.name:
        lines = b.download_as_text(encoding='utf-8').splitlines()
        for line in lines:
            if line.strip():
                item = json.loads(line)
                custom_id = item.get("custom_id", "")
                raw_preds_p2[custom_id] = item

generated_answers_records = []
for ctx_rec in recovered_context_records:
    q_id = ctx_rec["question_id"]
    custom_id = f"req_pass2_{q_id}"
    pred_item = raw_preds_p2.get(custom_id, {})
    
    response_obj = pred_item.get("response", {})
    candidates = response_obj.get("candidates", [])
    text_content = ""
    usage_metadata = response_obj.get("usageMetadata", {})
    
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        if parts:
            text_content = parts[0].get("text", "")
            
    clean_text = text_content.replace('```json', '').replace('```', '').strip()
    ans_val = clean_text
    conf_val = "High"
    
    if '"answer":' in clean_text:
        m_ans = re.search(r'"answer"\s*:\s*"(.*?)"(?:\s*,\s*"confidence"|\s*\}|\s*$)', clean_text, re.DOTALL)
        if m_ans:
            ans_val = m_ans.group(1).replace('\n', ' ').strip()
        else:
            parts = clean_text.split('"answer":')
            if len(parts) > 1:
                ans_part = parts[1].split('"confidence":')[0]
                ans_val = ans_part.strip(' \n\r\t",}')
                
    if '"confidence":' in clean_text:
        m_conf = re.search(r'"confidence"\s*:\s*"(.*?)"', clean_text, re.IGNORECASE)
        if m_conf:
            conf_val = m_conf.group(1).strip()
            
    ans_rec = {
        "question_id": q_id,
        "question": ctx_rec["question"],
        "expected_benchmark_answer": ctx_rec["expected_benchmark_answer"],
        "generated_answer": ans_val,
        "confidence": conf_val,
        "pass2_batch_job_id": batch_job_p2.resource_name,
        "prompt_token_count": usage_metadata.get("promptTokenCount", 0),
        "candidates_token_count": usage_metadata.get("candidatesTokenCount", 0),
        "total_token_count": usage_metadata.get("totalTokenCount", 0)
    }
    generated_answers_records.append(ans_rec)

with open(GENERATED_ANSWERS_JSONL, 'w', encoding='utf-8') as f:
    for rec in generated_answers_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved generated_answers.jsonl ({len(generated_answers_records)} records)")

# Step 7: Engineering Metadata & Telemetry Collection
pipeline_total_time = round(time.time() - pipeline_start_time, 2)

engineering_metrics_records = []
pilot_results_records = []

for i in range(len(questions_data)):
    q_id = questions_data[i]["question_id"]
    qu_rec = query_understanding_records[i]
    ret_res = retrieval_results_records[i]
    ctx_rec = recovered_context_records[i]
    ans_rec = generated_answers_records[i]
    
    metrics_item = {
        "question_id": q_id,
        "question": questions_data[i]["question"],
        "retrieval_k": 10,
        "query_understanding": {
            "semantic_query_frame": qu_rec["semantic_query_frame"],
            "batch_job_id": qu_rec["pass1_batch_job_id"],
            "status": qu_rec["pass1_status"]
        },
        "retrieval": {
            "retrieved_hyperedges": [h["hyperedge_id"] for h in ret_res["retrieved_hyperedges"]],
            "canonical_event_names": [h["canonical_event_name"] for h in ret_res["retrieved_hyperedges"]],
            "similarity_scores": [h["similarity_score"] for h in ret_res["retrieved_hyperedges"]],
            "construction_types": [h["construction_type"] for h in ret_res["retrieved_hyperedges"]],
            "embedding_time_seconds": ret_res["embedding_latency_seconds"],
            "faiss_search_time_seconds": ret_res["faiss_search_latency_seconds"]
        },
        "evidence_recovery": {
            "unique_member_events": ctx_rec["unique_member_events"],
            "unique_transcript_chunk_ids": ctx_rec["unique_transcript_chunk_ids"],
            "unique_ppt_slide_ids": ctx_rec["unique_ppt_slide_ids"],
            "transcript_chunks_count": len(ctx_rec["unique_transcript_chunk_ids"]),
            "ppt_slides_count": len(ctx_rec["unique_ppt_slide_ids"]),
            "duplicate_transcript_chunks_removed": ctx_rec["duplicate_transcript_chunks_removed"],
            "duplicate_ppt_slides_removed": ctx_rec["duplicate_ppt_slides_removed"],
            "context_character_count": ctx_rec["context_character_count"],
            "context_word_count": ctx_rec["context_word_count"]
        },
        "answer_generation": {
            "generated_answer": ans_rec["generated_answer"],
            "confidence": ans_rec["confidence"],
            "batch_job_id": ans_rec["pass2_batch_job_id"],
            "prompt_tokens": ans_rec["prompt_token_count"],
            "completion_tokens": ans_rec["candidates_token_count"],
            "total_tokens": ans_rec["total_token_count"]
        }
    }
    engineering_metrics_records.append(metrics_item)
    
    pilot_rec = {
        "question_id": q_id,
        "question": questions_data[i]["question"],
        "expected_benchmark_answer": questions_data[i]["expected_benchmark_answer"],
        "query_understanding": qu_rec["semantic_query_frame"],
        "retrieval_text": retrieval_rep_records[i]["retrieval_text"],
        "retrieved_hyperedges": ret_res["retrieved_hyperedges"],
        "recovered_context": ctx_rec["recovered_context"],
        "exact_gemini_prompt": ctx_rec["exact_gemini_prompt"],
        "evidence_summary": {
            "unique_transcript_chunk_ids": ctx_rec["unique_transcript_chunk_ids"],
            "unique_ppt_slide_ids": ctx_rec["unique_ppt_slide_ids"],
            "context_word_count": ctx_rec["context_word_count"]
        },
        "generated_answer": ans_rec["generated_answer"],
        "confidence": ans_rec["confidence"],
        "engineering_metrics": metrics_item
    }
    pilot_results_records.append(pilot_rec)

with open(ENGINEERING_METRICS_JSONL, 'w', encoding='utf-8') as f:
    for rec in engineering_metrics_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

with open(FULL_RESULTS_JSONL, 'w', encoding='utf-8') as f:
    for rec in pilot_results_records:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print(f"Saved engineering_metrics.jsonl ({len(engineering_metrics_records)} records)")
print(f"Saved HyperGraphRAG_Full_Benchmark_Results.jsonl ({len(pilot_results_records)} records)")
print(f"Total Full Benchmark Pipeline Execution Time: {pipeline_total_time}s")
