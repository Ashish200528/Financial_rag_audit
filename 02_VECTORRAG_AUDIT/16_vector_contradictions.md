# 16. Contradictions and Discrepancies Log — APSEZ FY24

This document logs contradictions identified between VectorRAG code, reports, and execution logs.

---

## 1. Log of Identified Inconsistencies

| # | Artifact A (Claim / Report) | Artifact B (Underlying Ground Truth) | Forensic Resolution |
| :--- | :--- | :--- | :--- |
| **1** | Cell comments in `Embedding_generation.ipynb` reference a single unified FAISS database. | Active execution in `Vector Rag Pipeline (Gemini).ipynb` implements **dual independent in-memory NumPy matrix multiplication** (`t_matrix` and `p_matrix`). | **FACT**: Dual search was adopted to prevent presentation slides from dominating top results. |
| **2** | Filename `Vector Rag Pipeline (Gemini).ipynb` suggests Gemini embeddings. | Code strictly uses `BAAI/bge-large-en-v1.5` embeddings; Gemini is used only for generation and evaluation. | **FACT**: Dense embedding model is BGE-Large, not Google Vertex embedding. |
| **3** | Report tables list VectorRAG Answer Relevancy as 0.4292 without qualification. | `ADANIPORTS_Layer3_Audit_Zeros.json` reveals that 58 of the 115 questions received `0.0` due to abstention penalties. | **FACT**: The low relevancy score reflects metric behavior on abstentions rather than poor generation quality. |
