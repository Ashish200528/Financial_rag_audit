# 12. Verified Facts: LightRAG Implementation — APSEZ FY24

This document records ONLY facts directly verified from codebase files, GraphML parsing, and JSON stores.

---

## 1. Verified Inventory & Architecture Facts
- **Source Documents Ingested**: Exactly **8 raw files** (4 Transcripts + 4 Presentations).
- **Native Chunks Produced**: Exactly **174 chunks** (`kv_store_text_chunks.json`, `chunk_token_size=1200`, `chunk_overlap=100`).
- **Graph Topology**: Exactly **3,468 entity nodes** and **6,146 relationship edges** (`graph_chunk_entity_relation.graphml`).
- **Vector Database**: Google Cloud Vertex AI `text-embedding-004` (768 dimensions, `NanoVectorDB`).
- **Generation Model**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature=0.1`).
- **Query Mode**: `mix` mode (Dual vector search + 1-hop graph neighbor expansion).

---

## 2. Verified Empirical Benchmark Results ($N=115$)
- **Mean Context Tokens**: **14,210.6 tokens** (`tiktoken cl100k_base`).
- **Mean Prompt Tokens**: **15,038.5 tokens** (`tiktoken cl100k_base`).
- **Layer 1 Precision@5**: **0.1148**
- **Layer 1 Recall@5**: **0.0583**
- **Layer 1 Hit Rate@5**: **0.4870**
- **Layer 1 MRR@5**: **0.2743**
- **Layer 2 Irrelevant Noise**: **7.03 chunks / query**
- **Layer 2B Evidence Sufficiency**: **41.7%** (48 / 115 Sufficient)
- **Layer 3 Faithfulness**: **0.8579**
- **Layer 3 Answer Relevancy**: **0.5880**
- **Layer 3 Answer Correctness**: **0.5263**
- **Deterministic BERTScore F1**: **0.8614**
- **Deterministic BGE Cosine Sim**: **0.8414**
