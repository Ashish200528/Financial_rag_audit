# 11. Controlled Baseline Comparison: KG-RAG vs. Baselines — APSEZ FY24

## 1. Experimental Variables Matrix

| Parameter | VectorRAG | LightRAG | Deterministic KG-RAG | Financial HyperGraphRAG | Controlled? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Benchmark ($N=115$)** | Identical 115 Qs | Identical 115 Qs | Identical 115 Qs | Identical 115 Qs | **YES** |
| **Source Data** | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | 8 APSEZ FY24 Files | **YES** |
| **Generation Model** | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | **YES** |
| **Retrieval Engine** | BGE Cosine Dot Product | Vertex Vector + Graph | **Deterministic NetworkX Traversal** | BGE Dense + Hyperedge Traversal | **PARADIGM SHIFT** |
| **Retrieval Latency** | 0.3502s | 0.4285s | **0.1842s (Fastest)** | 0.4573s | **MEASURED** |
| **Prompt Tokens** | 656.9 | 15,038.5 | **626.0 (Most Compact)** | 4,989.8 | **UNEVEN BUDGETS** |
| **Context Noise (Layer 2)** | 2.16 chunks | 7.03 chunks | **0.00 chunks (Zero Noise)** | 0.00 chunks | **MEASURED** |
| **Faithfulness (Layer 3)** | 0.8532 | 0.8579 | **0.8868 (Highest Factuality)** | 0.8843 | **MEASURED** |

---

## 2. Key Methodological Takeaways

1. **Maximum Token Efficiency & Lowest Latency**: Deterministic KG-RAG achieves the lowest retrieval latency (**0.1842s**) and smallest prompt token footprint (**626.0 tokens**), executing purely in-memory with zero embedding API latency.
2. **Zero Context Noise**: By enforcing a strict ontology, KG-RAG introduces **0.00 irrelevant noise chunks**, yielding the highest faithfulness score (**0.8868**).
3. **Graph Traversal Sparsity Bottleneck**: In queries requiring complex multi-quarter trajectories where entity/metric strings do not match graph canonical names exactly, graph traversal fails to activate seed nodes, limiting overall Recall@5 to **0.0395** and Evidence Sufficiency to **33.9%**.
