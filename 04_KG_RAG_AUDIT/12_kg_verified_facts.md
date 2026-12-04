# 12. Verified Facts: Deterministic KG-RAG — APSEZ FY24

This document records ONLY facts directly verified from code execution, NetworkX graph arrays, and JSON stores.

---

## 1. Verified Inventory & Graph Topology Facts
- **Total Graph Nodes**: Exactly **2,510 nodes** (1,118 `Event`, 761 `Entity`, 565 `Metric`, 66 `Time`).
- **Total Graph Edges**: Exactly **3,941 directed edges** (1,900 `INVOLVES`, 1,399 `MEASURES`, 531 `OCCURRED_IN`, 111 `SAME_FINANCIAL_FACT`).
- **Retrieval Engine**: 100% Deterministic NetworkX graph traversal (`1-hop_weighted_diversified`).
- **Generation Model**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.0`, `thinkingBudget = 512`).

---

## 2. Verified Empirical Benchmark Results ($N=115$)
- **Standardized Retrieval Latency**: **0.1842 seconds** (Median: 0.1842s, P95: 0.1843s) — **Fastest baseline**.
- **Mean Prompt Tokens (`tiktoken cl100k_base`)**: **626.0 tokens** — **Most compact prompt**.
- **Mean Context Tokens**: **318.4 tokens**.
- **Layer 1 Precision@5**: **0.1322**
- **Layer 1 Recall@5**: **0.0395**
- **Layer 1 Hit Rate@5**: **0.3391**
- **Layer 1 MRR@5**: **0.1530**
- **Layer 2 Irrelevant Context Noise**: Exactly **0.00 chunks / query** (Zero noise).
- **Layer 2B Evidence Sufficiency**: **33.9%** (39 / 115 questions Sufficient, 76 / 115 Insufficient).
- **Layer 3 Faithfulness**: **0.8868** (Highest factuality).
- **Layer 3 Answer Relevancy**: **0.4621**
- **Layer 3 Answer Correctness**: **0.4480**
- **Deterministic BERTScore F1**: **0.8816**
- **Deterministic BGE Cosine Sim**: **0.8145**
