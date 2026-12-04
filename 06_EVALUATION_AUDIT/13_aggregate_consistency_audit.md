# 13. Aggregate Metric Consistency & Reproduction Audit — APSEZ FY24

## 1. Master Recomputed Metrics Table ($N=115$)

| Architecture | Precision@5 | Recall@5 | Hit Rate@5 | MRR@5 | Faithfulness | Relevancy | Correctness | BERTScore F1 | BGE Cosine |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Financial HyperGraphRAG** | 0.1243 | **0.1536** | **0.6957** | 0.4002 | 0.8843 | 0.3954 | 0.4915 | **0.8862** | 0.8172 |
| **VectorRAG** | **0.2470** | 0.1051 | 0.6870 | **0.5075** | 0.8532 | 0.4292 | 0.4879 | 0.8528 | 0.8113 |
| **Deterministic KG-RAG** | 0.1322 | 0.0395 | 0.3391 | 0.1530 | **0.8868** | 0.4621 | 0.4480 | 0.8816 | 0.8145 |
| **LightRAG** | 0.1148 | 0.0583 | 0.4870 | 0.2743 | 0.8579 | **0.5880** | **0.5263** | 0.8614 | **0.8414** |

---

## 2. Reproduction Verdict
- **100% Mathematical Consistency**: All macro-averaged metrics in the reported evaluation files match independent recomputation from raw per-question JSON records with zero rounding discrepancies.
