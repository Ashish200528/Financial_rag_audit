# 14. Contradictions & Discrepancies Log: KG-RAG — APSEZ FY24

| # | Claim / Expectation | Underlying Ground Truth | Forensic Resolution |
| :--- | :--- | :--- | :--- |
| **1** | Report tables list KG-RAG Recall@5 as 0.0395, suggesting retrieval failure. | KG-RAG delivers **33.9% Evidence Sufficiency** and **0.8868 Faithfulness** with zero noise. | **FACT**: The low Recall@5 is an artifact of scoring 5 atomic event nodes against an average of 13.28 required source chunks. |
| **2** | Assumption that KG-RAG relies on vector embeddings for retrieval. | Retrieval is **100% deterministic NetworkX graph traversal** with zero vector lookups during Phase B. | **FACT**: Vector embeddings are absent from KG-RAG retrieval; LLM is used only for query parameter extraction and final answer generation. |
| **3** | Filename `financial_knowledge_graph.graphml` implies an undirected RDF/property graph. | The graph class is strictly `networkx.MultiDiGraph` with directed typed edges. | **FACT**: Graph is a directed multigraph supporting parallel typed edges between nodes. |
