# 10. Controlled Baseline Comparison: LightRAG vs. Baselines — APSEZ FY24

## 1. Experimental Variables Matrix

| Variable | VectorRAG | Deterministic KG-RAG | Financial HyperGraphRAG | LightRAG | Evaluation Fairness Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Benchmark ($N=115$)** | Identical 115 Qs | Identical 115 Qs | Identical 115 Qs | Identical 115 Qs | **CONTROLLED** |
| **Source Data** | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | **CONTROLLED** |
| **Generation Model** | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | **CONTROLLED** |
| **Generation Temp** | `0.1` | `0.1` | `0.1` | `0.1` | **CONTROLLED** |
| **Chunking Unit** | 974 Atomic Units | 974 Atomic Units | 974 Atomic Units | **174 Large 1200t Chunks** | **UNEVEN** |
| **Embedding Model** | BGE-Large (1024d) | None (Graph Traversal) | BGE-Large (1024d) | **Vertex text-emb-004 (768d)** | **UNEVEN** |
| **Context Budget** | **656.9 prompt tokens** | **626.0 prompt tokens** | **4,989.8 prompt tokens** | **15,038.5 prompt tokens** | **SEVERE DISPARITY** |
| **Retrieved Items** | 5 chunks | Subgraph Triples | Top-5 Hyperedges | **15 chunks + Graph Subgraph** | **UNEVEN** |

---

## 2. Key Methodological Takeaways

1. **The Context Budget Advantage**: LightRAG feeds the LLM an average of **14,210.6 context tokens** per query, allowing it to provide broad information coverage across multiple quarters.
2. **The Noise Penalty**: Because 1-hop graph expansion pulls in broad generic hub nodes (`Growth`, `Volumes`), Layer 2 diagnostics show LightRAG injects **7.03 irrelevant noise chunks per query** (vs. 2.16 for VectorRAG and 0.00 for HyperGraphRAG).
3. **Retrieval Metric Mismatch**: In Layer 1 evaluation, LightRAG achieves only **0.0583 Recall@5** and **0.1148 Precision@5** because its large 1,200-token chunks do not map cleanly to the benchmark's fine-grained gold chunk IDs.
