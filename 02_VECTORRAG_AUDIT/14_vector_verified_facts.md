# 14. Verified Ground-Truth Facts for VectorRAG — APSEZ FY24

This document records ONLY facts directly verified from code execution, vector shapes, JSONL file counts, and mathematical calculations.

---

## 1. Verified Inventory & Index Facts
- **Indexed Document Count**: Exactly **974 documents** (679 Earnings Call chunks + 295 Presentation slides).
- **Embedding Model**: Exactly `BAAI/bge-large-en-v1.5` (Dense dimension = 1,024, normalized).
- **Query Prefix**: Exactly `"Represent this sentence for searching relevant passages: "`.
- **Top-$K$ Retrieved**: Exactly **$K = 5$** chunks selected via dual search (Top-5 EC + Top-5 PPT $\to$ Global Sort $\to$ Top 5).
- **Generation Model**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.1`).

---

## 2. Verified Empirical Benchmark Results ($N=115$)
- **Layer 1 Precision@5**: **0.2470**
- **Layer 1 Recall@5**: **0.1051**
- **Layer 1 Hit Rate@5**: **0.6870**
- **Layer 1 MRR@5**: **0.5075**
- **Layer 2 Context Relevance**: Mean **1.20 useful chunks**, **2.16 irrelevant noise chunks** per query.
- **Layer 2B Evidence Sufficiency**: Exactly **34 / 115 Sufficient (29.57% ~ 29.6%)**, **17 / 115 Partially Sufficient (14.78%)**, **64 / 115 Insufficient (55.65%)**.
- **Layer 3 RAGAS Faithfulness**: **0.8532**
- **Layer 3 RAGAS Answer Relevancy**: **0.4292** (58 zero-score occurrences due to abstention penalties).
- **Layer 3 RAGAS Answer Correctness**: **0.4879**
- **Deterministic BERTScore F1**: **0.8528**
- **Deterministic BGE Cosine Similarity**: **0.8113**
- **Audit v2 Standardized Retrieval Latency**: **0.3502 seconds** (Median: 0.3041s).
- **Mean Prompt Tokens (`tiktoken cl100k_base`)**: **656.9 tokens**.
