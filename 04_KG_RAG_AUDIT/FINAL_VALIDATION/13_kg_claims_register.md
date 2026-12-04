# 13. KG-RAG Claims Register — APSEZ FY24

This claims register catalogs all key findings and explicitly classifies each as **FACT**, **INFERENCE**, **HYPOTHESIS**, or **UNKNOWN**.

| Claim ID | Claim Statement | Classification | Empirical Evidence / Source Artifact | Confidence Level |
| :---: | :--- | :---: | :--- | :---: |
| **C-01** | The evaluated knowledge graph contains exactly 2,510 nodes and 3,941 directed edges. | **FACT** | `financial_knowledge_graph.gpickle`, `kg_statistics.json` | **100%** |
| **C-02** | Exactly 1,118 `Event` nodes exist in the graph (1,117 financial events + 1 administrative notice). | **FACT** | `all_financial_events.json`, node iteration in NetworkX | **100%** |
| **C-03** | Phase B graph traversal and candidate ranking are 100% deterministic. | **FACT** | NetworkX neighbor operations, set-intersection scoring | **100%** |
| **C-04** | Phase A (query parsing) and Phase D (answer generation) utilize probabilistic LLMs (`gemini-2.5-flash`). | **FACT** | `KG_RAG_Answer_Generation_Batch.ipynb` Cells 6 & 11 | **100%** |
| **C-05** | KG-RAG achieved the highest observed Faithfulness score (0.8868) among evaluated baselines. | **FACT** | `evaluation_results_kgrag.jsonl` ($N=115$) | **100%** |
| **C-06** | KG-RAG introduces 0.00 irrelevant context noise chunks per query. | **FACT** | Layer 2 diagnostic results ($N=115$) | **100%** |
| **C-07** | KG-RAG achieves the fastest standardized retrieval latency (0.1842s). | **FACT** | Audit v2 standardized benchmark telemetry | **100%** |
| **C-08** | In 96.52% of questions (111/115), gold events exist in the knowledge graph. | **FACT** | `kg_graph_coverage_statistics.json` | **100%** |
| **C-09** | Traversal horizon limitation (67.83%) is the dominant retrieval bottleneck, not graph coverage. | **FACT** | Question-level reachability trace ($N=115$) | **100%** |
| **C-10** | Layer 1 Recall@5 (0.0395) is structurally suppressed by atomic event vs. multi-chunk evaluation mismatch. | **INFERENCE** | Gold evidence requirement (mean 13.28 chunks) vs. Top-5 event slicing | **High** |
| **C-11** | Extending traversal to 2-hop or 3-hop would substantially increase evidence sufficiency above 33.9%. | **HYPOTHESIS** | Candidate reachability analysis across multi-quarter nodes | **Medium** |
| **C-12** | Cumulative wall-clock indexing time for offline entity canonicalization. | **UNKNOWN** | Unpersisted metadata during initial compilation | **N/A** |
