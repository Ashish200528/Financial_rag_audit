# 01. VectorRAG Repository Inventory — APSEZ FY24

## Executive Overview
This document catalogs all scripts, notebooks, configuration files, vector embeddings, benchmark datasets, intermediate trace logs, and evaluation result files involved in the **APSEZ FY24 VectorRAG** baseline implementation.

---

## 1. VectorRAG Component Inventory Table

| File Path | Filename | Format | Role / Purpose | Stage | Dependencies | Consumers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RAG/ADANIPORTS/` | `Vector Rag Pipeline (Gemini).ipynb` | `.ipynb` | Primary end-to-end VectorRAG execution notebook (Embedding loading, retrieval, prompt assembly, Gemini generation, Layer 1/2/3 evaluation) | Active Code | `BAAI/bge-large-en-v1.5`, Gemini 2.5 Flash API | `ADANIPORTS_GeminiFlash_Results.jsonl`, `evaluation_results_vectorrag.jsonl` | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `Vector Rag Pipeline (Gemini) copy.ipynb` | `.ipynb` | Historical intermediate development snapshot of Gemini VectorRAG pipeline | Duplicate | N/A | Superseded | OBSOLETE |
| `RAG/ADANIPORTS/` | `Vector Rag Pipeline (Gemini) copy 2.ipynb` | `.ipynb` | Historical intermediate development snapshot of Gemini VectorRAG pipeline | Duplicate | N/A | Superseded | OBSOLETE |
| `RAG/ADANIPORTS/` | `Embedding_generation.ipynb` | `.ipynb` | Embedding generation notebook for transcript and PPT corpora; includes prototype search and topic cleanup | Active Code | `BAAI/bge-large-en-v1.5`, `ADANIPORTS_FY24_Transcript_Only.jsonl`, `ADANIPORTS_FY24_PPT_Only.jsonl` | `ADANIPORTS_FY24_Transcript_Embeddings_Cleaned.jsonl`, `ADANIPORTS_FY24_PPT_Embeddings.jsonl` | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `Master_data_preprocess.ipynb` | `.ipynb` | Preprocessing script constructing pure transcript corpus (`_EC_`) and presentation corpus (`_PPT_`) | Upstream Data | `ADANIPORTS_FY24_Master_Corpus_Structured.jsonl`, `extracted_ppt/` | `Embedding_generation.ipynb` | **ACTIVE / UPSTREAM** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_Transcript_Only.jsonl` | `.jsonl` | 679 pure Earnings Call transcript chunks with metadata | Source Corpus | `Master_data_preprocess.ipynb` | Vector DB Loader | **ACTIVE / UPSTREAM** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_PPT_Only.jsonl` | `.jsonl` | 295 pure investor presentation slide chunks with metadata | Source Corpus | `Master_data_preprocess.ipynb` | Vector DB Loader | **ACTIVE / UPSTREAM** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_Transcript_Embeddings.jsonl` | `.jsonl` | 679 1024-dim BGE-Large embeddings for transcript chunks | Raw Embeddings | `Embedding_generation.ipynb` | Topic cleaner | INTERMEDIATE |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_Transcript_Embeddings_Cleaned.jsonl` | `.jsonl` | 679 1024-dim BGE-Large embeddings with sanitized topic metadata | Active Embeddings | `Embedding_generation.ipynb` (Cell 6) | `Vector Rag Pipeline (Gemini).ipynb` (Cell 2) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_PPT_Embeddings.jsonl` | `.jsonl` | 295 1024-dim BGE-Large embeddings for presentation slides | Active Embeddings | `Embedding_generation.ipynb` | `Vector Rag Pipeline (Gemini).ipynb` (Cell 2) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Final_Benchmark.jsonl` | `.jsonl` | 115 validated multi-quarter benchmark questions with ground truth and provenance | Benchmark Input | `Synthetic QA Generator7.ipynb` | `Vector Rag Pipeline (Gemini).ipynb` (Cell 4) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Retrieval_Only_Results.jsonl` | `.jsonl` | 115 records containing Top-5 retrieved chunk IDs and cosine scores | Layer 1 Trace | `Vector Rag Pipeline (Gemini).ipynb` (Cell 5) | Layer 1 Evaluator (`Cell 6`) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_GeminiFlash_Results.jsonl` | `.jsonl` | 115 benchmark records with generated `gemini_flash_answer` | Generation Output | `Vector Rag Pipeline (Gemini).ipynb` (Cell 4) | Layer 2/3 Evaluators | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Layer2_Input.jsonl` | `.jsonl` | Formatted inputs (question, ground truth, retrieved contexts) for LLM context diagnostics | Layer 2 Intermediate | `Vector Rag Pipeline (Gemini).ipynb` (Cell 8) | Layer 2 Diagnostics (`Cell 9`) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Layer2_LLM_Diagnostics.jsonl` | `.jsonl` | 115 diagnostic records evaluating context usefulness, noise, redundancy, and missing concepts | Layer 2 Output | `Vector Rag Pipeline (Gemini).ipynb` (Cell 9) | Layer 2 Aggregator (`Cell 10`) | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Layer2B_Sufficiency.jsonl` | `.jsonl` | 115 records scoring binary/categorical evidence sufficiency (Sufficient, Partially Sufficient, Insufficient) | Layer 2B Output | Gemini Flash Judge (`Cell 13/14`) | Consolidated Report | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Layer3_Evaluation_Results.jsonl` | `.jsonl` | 115 records containing RAGAS scores (Faithfulness, Answer Relevancy, Answer Correctness) | Layer 3 Output | `Vector Rag Pipeline (Gemini).ipynb` (Cell 36/38) | Consolidated Report | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `ADANIPORTS_Layer3_Audit_Zeros.json` | `.json` | 62 flagged samples where Answer Relevancy scored 0.0 | Post-Hoc Diagnostic | Post-hoc analysis script (`Cell 42`) | `ADANIPORTS_Layer3_Audit_Zeros_Analysis.jsonl` | **ACTIVE / PRODUCTION** |
| `RAG/ADANIPORTS/` | `run_posthoc_analysis.py` | `.py` | Standalone Python script computing BERTScore F1 and BGE Cosine similarity | Evaluation Metric | `ADANIPORTS_GeminiFlash_Results.jsonl` | `evaluation_results_vectorrag.jsonl` | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `system_outputs_vectorrag.jsonl` | `.jsonl` | 115 standardized system output records containing answers, retrieved chunk IDs, source files, and latency telemetry | Standardized Output | Final results compilation script | Master Visualization Notebook | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `evaluation_results_vectorrag.jsonl` | `.jsonl` | 115 standardized multi-layer evaluation records (Layer 1, Layer 2, Layer 2B, Layer 3, Deterministic metrics) | Standardized Evaluation | Final results compilation script | Master visualization & report | **ACTIVE / PRODUCTION** |

---

## 2. Model & Dependency Configuration
- **Embedding Model**: `BAAI/bge-large-en-v1.5` (1,024 embedding dimensions, HuggingFace / SentenceTransformers).
- **Generation Model**: `gemini-2.5-flash` via Google Cloud Vertex AI SDK (`temperature = 0.1`, max token limit default 2048, unstructured markdown output).
- **Judge LLM (Layer 2 & Layer 2B)**: `gemini-2.5-flash` (`temperature = 0.0 / 0.1`, JSON response mode).
- **RAGAS Evaluator (Layer 3)**: RAGAS v0.2.x framework with Gemini / HuggingFace embeddings backend.
