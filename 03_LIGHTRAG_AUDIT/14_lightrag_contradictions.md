# 14. Contradictions & Discrepancies Log: LightRAG — APSEZ FY24

| # | Claim / Expectation | Underlying Ground Truth | Forensic Resolution |
| :--- | :--- | :--- | :--- |
| **1** | Assumption that LightRAG indexed the 974 semantic chunks from the data pipeline. | LightRAG ingested 8 raw full text files and created **174 native 1,200-token chunks**. | **FACT**: LightRAG operates on a completely different chunk partition than VectorRAG and HyperGraphRAG. |
| **2** | LightRAG achieves high Answer Correctness (0.5263) because its retrieval precision is superior. | Layer 1 Precision@5 is only **0.1148** and Irrelevant Noise is **7.03 chunks**. | **FACT**: Answer Correctness is driven by massive context delivery (**15,038.5 prompt tokens**), not high retrieval precision. |
| **3** | LightRAG uses `BAAI/bge-large-en-v1.5` embeddings. | Storage files (`vdb_*.json`) confirm 768-dimensional embeddings from Vertex AI `text-embedding-004`. | **FACT**: LightRAG uses Google Vertex embeddings, unlike VectorRAG/HyperGraphRAG which use BGE-Large. |
