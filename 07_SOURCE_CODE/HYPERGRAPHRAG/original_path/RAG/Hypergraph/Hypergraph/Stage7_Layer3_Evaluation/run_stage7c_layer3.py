import json
import os
import sys
import time
import datetime
import types
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple, Optional

# Standard LangChain Google Vertex AI Import & Module Alias Patch for RAGAS Compatibility
import langchain_google_vertexai
from langchain_google_vertexai import ChatVertexAI

if 'langchain_community.chat_models' not in sys.modules:
    sys.modules['langchain_community.chat_models'] = types.ModuleType('langchain_community.chat_models')
if 'langchain_community.chat_models.vertexai' not in sys.modules:
    sys.modules['langchain_community.chat_models.vertexai'] = langchain_google_vertexai

# Official RAGAS & LangChain Embedding Imports
from ragas import SingleTurnSample, EvaluationDataset, evaluate
from ragas.metrics import Faithfulness, ResponseRelevancy, AnswerCorrectness
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_community.embeddings import HuggingFaceBgeEmbeddings

# Centralized Configuration Section
CONFIG = {
    "PROJECT_ID": "project-fd3e5d8d-42e5-4b7b-85a",
    "REGION": "us-central1",
    "GEMINI_MODEL": "gemini-2.5-flash",
    "EMBEDDING_MODEL": "BAAI/bge-small-en-v1.5",
    "MAX_RETRIES": 3,
    "RETRY_BACKOFF_FACTOR": 2.0,
    "TIMEOUT": 60,
    "OUTPUT_DIR": r"d:\Internship\Paper 1\RAG\Hypergraph\Hypergraph\Stage7_Layer3_Evaluation",
    "STAGE6C_DIR": r"d:\Internship\Paper 1\RAG\Hypergraph\Hypergraph\Stage6C_Full_Benchmark",
    "HYPERGRAPH_DIR": r"d:\Internship\Paper 1\RAG\Hypergraph\Hypergraph"
}

# Path Setup
EVAL_DIR = Path(CONFIG["OUTPUT_DIR"])
STAGE6C_DIR = Path(CONFIG["STAGE6C_DIR"])
HYPERGRAPH_DIR = Path(CONFIG["HYPERGRAPH_DIR"])

EVAL_DIR.mkdir(parents=True, exist_ok=True)

BENCHMARK_FILE = HYPERGRAPH_DIR / 'ADANIPORTS_Final_Benchmark.txt'
FULL_RESULTS_FILE = STAGE6C_DIR / 'HyperGraphRAG_Full_Benchmark_Results.jsonl'

# Deliverable Output Artifacts
CHECKPOINT_FILE = EVAL_DIR / 'checkpoint_layer3.json'
RAGAS_RESULTS_JSONL = EVAL_DIR / 'layer3_ragas_results.jsonl'
SUMMARY_STATISTICS_JSON = EVAL_DIR / 'layer3_summary_statistics.json'
EVALUATION_REPORT_MD = EVAL_DIR / 'layer3_evaluation_report.md'
EXECUTION_LOG_TXT = EVAL_DIR / 'execution_log.txt'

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

def load_checkpoint() -> Tuple[Set[str], List[Dict[str, Any]]]:
    completed_ids = set()
    completed_records = []
    if CHECKPOINT_FILE.exists():
        with open(CHECKPOINT_FILE, 'r', encoding='utf-8') as f:
            cp = json.load(f)
            completed_ids = set(cp.get("completed_question_ids", []))
        if RAGAS_RESULTS_JSONL.exists():
            completed_records = load_jsonl(RAGAS_RESULTS_JSONL)
        log_print(f"Checkpoint detected: Resuming from question count {len(completed_ids)}")
    else:
        log_print("No checkpoint found. Starting fresh evaluation.")
    return completed_ids, completed_records

def save_checkpoint(completed_ids: Set[str], last_idx: int):
    cp_data = {
        "completed_question_ids": list(completed_ids),
        "completed_record_count": len(completed_ids),
        "last_processed_index": last_idx,
        "timestamp": datetime.datetime.now().isoformat()
    }
    with open(CHECKPOINT_FILE, 'w', encoding='utf-8') as f:
        json.dump(cp_data, f, indent=2)

def evaluate_single_question_with_retry(
    q_id: str,
    q_text: str,
    gen_answer: str,
    ref_answer: str,
    recovered_context: str,
    evaluator_llm: Any,
    evaluator_embeddings: Any,
    metrics_list: List[Any]
) -> Dict[str, Any]:
    sample = SingleTurnSample(
        user_input=q_text,
        response=gen_answer,
        reference=ref_answer,
        retrieved_contexts=[recovered_context]
    )
    dataset = EvaluationDataset([sample])
    
    retries = 0
    backoff = 2.0
    while retries <= CONFIG["MAX_RETRIES"]:
        try:
            results = evaluate(
                dataset=dataset,
                metrics=metrics_list,
                llm=evaluator_llm,
                embeddings=evaluator_embeddings
            )
            df = results.to_pandas()
            
            f_score = round(float(df["faithfulness"].iloc[0]), 4) if "faithfulness" in df and not np.isnan(df["faithfulness"].iloc[0]) else 0.0
            r_score = round(float(df["answer_relevancy"].iloc[0]), 4) if "answer_relevancy" in df and not np.isnan(df["answer_relevancy"].iloc[0]) else 0.0
            c_score = round(float(df["answer_correctness"].iloc[0]), 4) if "answer_correctness" in df and not np.isnan(df["answer_correctness"].iloc[0]) else 0.0
            
            return {
                "question_id": q_id,
                "question": q_text,
                "generated_answer": gen_answer,
                "ground_truth_answer": ref_answer,
                "faithfulness": f_score,
                "answer_relevancy": r_score,
                "answer_correctness": c_score,
                "evaluation_status": "SUCCESS",
                "error_message": None
            }
        except Exception as err:
            retries += 1
            log_print(f"Warning: Exception evaluating {q_id} (Attempt {retries}/{CONFIG['MAX_RETRIES']}): {err}")
            if retries <= CONFIG["MAX_RETRIES"]:
                time.sleep(backoff)
                backoff *= CONFIG["RETRY_BACKOFF_FACTOR"]
            else:
                return {
                    "question_id": q_id,
                    "question": q_text,
                    "generated_answer": gen_answer,
                    "ground_truth_answer": ref_answer,
                    "faithfulness": 0.0,
                    "answer_relevancy": 0.0,
                    "answer_correctness": 0.0,
                    "evaluation_status": "FAILED",
                    "error_message": str(err)
                }

def run_pipeline():
    log_print("=== Starting Stage 7C Layer 3 Evaluation Pipeline ===")
    pipeline_start_time = time.time()
    
    benchmark_records = load_jsonl(BENCHMARK_FILE)
    full_results = load_jsonl(FULL_RESULTS_FILE)

    log_print(f"Loaded {len(benchmark_records)} benchmark questions and Stage 6C full benchmark outputs.")
    completed_ids, existing_records = load_checkpoint()
    
    log_print("Initializing Vertex AI Gemini 2.5 Flash LLM for RAGAS...")
    evaluator_llm = ChatVertexAI(
        model_name=CONFIG["GEMINI_MODEL"],
        project=CONFIG["PROJECT_ID"],
        location=CONFIG["REGION"],
        temperature=0.0
    )
    
    log_print(f"Initializing BGE Embeddings ({CONFIG['EMBEDDING_MODEL']}) for RAGAS...")
    hg_embeddings = HuggingFaceBgeEmbeddings(
        model_name=CONFIG["EMBEDDING_MODEL"],
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    evaluator_embeddings = LangchainEmbeddingsWrapper(hg_embeddings)

    log_print("Initializing RAGAS Metric Objects...")
    metrics_list = [Faithfulness(), ResponseRelevancy(), AnswerCorrectness()]

    total_questions = len(benchmark_records)
    for idx in range(total_questions):
        bm_item = benchmark_records[idx]
        q_id = f"Q{idx+1:03d}"
        
        if q_id in completed_ids:
            continue
            
        q_text = bm_item["question"]
        ref_answer = bm_item.get("ground_truth_answer") or bm_item.get("finding_data", {}).get("finding_summary", "")
        
        stage6c_item = full_results[idx]
        gen_answer = stage6c_item.get("generated_answer", "")
        recovered_context = stage6c_item.get("recovered_context", "")
        
        t0 = time.time()
        eval_result = evaluate_single_question_with_retry(
            q_id=q_id,
            q_text=q_text,
            gen_answer=gen_answer,
            ref_answer=ref_answer,
            recovered_context=recovered_context,
            evaluator_llm=evaluator_llm,
            evaluator_embeddings=evaluator_embeddings,
            metrics_list=metrics_list
        )
        t_elapsed = round(time.time() - t0, 2)
        
        with open(RAGAS_RESULTS_JSONL, 'a', encoding='utf-8') as f:
            f.write(json.dumps(eval_result, ensure_ascii=False) + '\n')
            
        completed_ids.add(q_id)
        existing_records.append(eval_result)
        save_checkpoint(completed_ids, idx)
        
        log_print(f"[{len(completed_ids)}/{total_questions}] {q_id} | Status: {eval_result['evaluation_status']} | F: {eval_result['faithfulness']} | R: {eval_result['answer_relevancy']} | C: {eval_result['answer_correctness']} ({t_elapsed}s)")

    pipeline_total_time = round(time.time() - pipeline_start_time, 2)
    success_records = [r for r in existing_records if r.get("evaluation_status") == "SUCCESS"]
    failed_records = [r for r in existing_records if r.get("evaluation_status") == "FAILED"]
    
    mean_faithfulness = round(float(np.mean([r["faithfulness"] for r in success_records])), 4) if success_records else 0.0
    mean_relevancy = round(float(np.mean([r["answer_relevancy"] for r in success_records])), 4) if success_records else 0.0
    mean_correctness = round(float(np.mean([r["answer_correctness"] for r in success_records])), 4) if success_records else 0.0
    
    summary_stats = {
        "Number of Questions": total_questions,
        "Successful Evaluations": len(success_records),
        "Failed Evaluations": len(failed_records),
        "Mean Faithfulness": mean_faithfulness,
        "Mean Answer Relevancy": mean_relevancy,
        "Mean Answer Correctness": mean_correctness,
        "Total Pipeline Runtime Seconds": pipeline_total_time,
        "Average Time Per Question Seconds": round(pipeline_total_time / total_questions, 2) if total_questions > 0 else 0.0
    }
    
    with open(SUMMARY_STATISTICS_JSON, 'w', encoding='utf-8') as f:
        json.dump(summary_stats, f, indent=2, ensure_ascii=False)

    report_md = f"""# Layer 3 Evaluation Report – RAGAS Answer Quality (Financial HyperGraphRAG)

## Dataset Overview

- **Number of benchmark questions**: {total_questions}
- **Successful evaluations**: {len(success_records)}
- **Failed evaluations**: {len(failed_records)}

---

## RAGAS Results

| Metric | Mean Score |
| :--- | ---: |
| **Faithfulness** | {mean_faithfulness:.4f} |
| **Answer Relevancy** | {mean_relevancy:.4f} |
| **Answer Correctness** | {mean_correctness:.4f} |

---

## Runtime Statistics

- **Total execution time**: {pipeline_total_time:.2f} seconds
- **Average time per question**: {summary_stats['Average Time Per Question Seconds']:.2f} seconds
- **Configured maximum retries**: {CONFIG['MAX_RETRIES']}
- **Completed evaluations loaded from checkpoint**: {len(completed_ids)}
"""
    with open(EVALUATION_REPORT_MD, 'w', encoding='utf-8') as f:
        f.write(report_md)

    log_print(f"Stage 7C Layer 3 Evaluation completed successfully in {pipeline_total_time}s.")
    
    with open(EXECUTION_LOG_TXT, 'w', encoding='utf-8') as f:
        f.write("\n".join(log_messages) + "\n")

if __name__ == "__main__":
    run_pipeline()
