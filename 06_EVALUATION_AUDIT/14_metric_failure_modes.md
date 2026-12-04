# 14. Metric Failure Modes & Methodological Limitations — APSEZ FY24

| Metric | Primary Methodological Limitation | Affected Architectures | Severity | Forensic Remedy / Interpretation |
| :--- | :--- | :--- | :---: | :--- |
| **Recall@5** | Slicing at fixed $K=5$ when gold set averages 13.28 items enforces a mathematical ceiling of ~0.38. | All 4 architectures | **HIGH** | Use Recall@5 for relative comparisons only, not absolute recall. |
| **Precision@5** | Penalizes composite retrieval units that unpack multiple relevant items inside a single slot. | HyperGraphRAG, LightRAG | **MEDIUM** | Evaluate source-object precision alongside item precision. |
| **Answer Relevancy** | Assigns 0.00 to faithful abstention / partial evidence statements. | All 4 architectures (50–55% zeros) | **HIGH** | Disregard 0.00 scores caused by faithful abstention. |
| **BERTScore F1** | Fails to penalize numerical discrepancies (e.g. 15,864 vs 14,864). | All 4 architectures | **MEDIUM** | Rely on Answer Correctness for financial quantitative verification. |
| **Retrieval Latency** | Timing boundaries vary between in-memory graph lookups and remote API embeddings. | Deterministic KG-RAG vs Vector/Hyper | **LOW** | Standardize retrieval-only vs end-to-end latency reporting. |
