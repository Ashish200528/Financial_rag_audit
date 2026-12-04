# 11. Multi-Layer Evaluation Harness Audit: LightRAG — APSEZ FY24

## 1. Multi-Layer Empirical Metric Summary ($N=115$)

| Evaluation Layer | Metric | Empirical Value | Baseline Comparison Context |
| :--- | :--- | :--- | :--- |
| **Layer 1** | Precision@5 | **0.1148** | Lower than VectorRAG (0.2470) due to 1200t chunk unit mismatch |
| **Layer 1** | Recall@5 | **0.0583** | Lower than VectorRAG (0.1051) and HyperGraphRAG (0.1536) |
| **Layer 1** | Hit Rate@5 | **0.4870** | Recovered at least 1 hit in 48.7% of queries |
| **Layer 1** | MRR@5 | **0.2743** | VectorRAG is 0.5075 |
| **Layer 2** | Useful Relevance | **2.50 chunks** | VectorRAG is 1.20, HyperGraphRAG is 3.25 |
| **Layer 2** | Irrelevant Noise | **7.03 chunks** | **Highest noise among all systems** (VectorRAG is 2.16, HyperGraphRAG is 0.00) |
| **Layer 2B** | Evidence Sufficiency | **41.7%** | 48/115 Sufficient (VectorRAG is 29.6%, HyperGraphRAG is 100.0%) |
| **Layer 3** | RAGAS Faithfulness | **0.8579** | High factuality |
| **Layer 3** | RAGAS Answer Relevancy | **0.5880** | Higher than VectorRAG (0.4292) because fewer zero-score abstentions occurred |
| **Layer 3** | RAGAS Answer Correctness | **0.5263** | Highest among baselines (VectorRAG is 0.4879, HyperGraphRAG is 0.4915) |
| **Deterministic** | BERTScore F1 | **0.8614** | VectorRAG is 0.8528, HyperGraphRAG is 0.8862 |
| **Deterministic** | BGE Cosine Similarity | **0.8414** | Highest semantic agreement score |
| **Engineering** | Standardized Retrieval Latency | **0.4285s** | Audit v2 standardized retrieval |
| **Engineering** | Mean Prompt Tokens | **15,038.5 tokens** | VectorRAG is 656.9, HyperGraphRAG is 4,989.8 |

---

## 2. Evaluation Harness Code Integrity

- **Script**: `RAG/LightRAG/examples/corpus/LightRAG Evaluation (Layer 1).ipynb`
- **Substring ID Mapping**: In Cell 10, LightRAG text chunks were mapped back to gold standard chunk IDs via normalized substring containment. Because LightRAG chunks are ~1,200 tokens long, multiple gold chunks occasionally mapped to a single retrieved chunk.
- **RAGAS Execution**: Executed in Cells 24–28 using standard `faithfulness`, `answer_relevancy`, and `answer_correctness` metrics with LangChain Vertex AI backend.
