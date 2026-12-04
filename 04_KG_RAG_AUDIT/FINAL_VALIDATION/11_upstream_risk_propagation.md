# 11. Upstream Risk Propagation Audit — APSEZ FY24

## 1. Upstream Data Issue Mapping to Deterministic KG-RAG

| Upstream Issue (Data Audit) | Propagation into KG-RAG | Observable Effect in Graph / Traversal | Mitigation in KG-RAG |
| :--- | :--- | :--- | :--- |
| **A. Missing Financial Attributes in Events** | **Directly Inherited** | Event nodes lack quantitative attributes in `financial_dimensions` metadata list. | **Mitigated**: Context reconstruction performs an exact join back to the raw source text chunk, providing the full prose to Gemini. |
| **B. Unit = null in Normalized Events** | **Directly Inherited** | In 11.2% of events, the `unit` field is `null`. | **Mitigated**: Raw percentages/units are preserved in the source text joined in Phase C. |
| **C. NO_EVENT Presentation Slides (158 slides)** | **Directly Inherited** | Visual slides with pure graphical charts have zero event nodes in the graph. | **Unmitigated**: Queries targeting chart-only visual facts cannot retrieve these slides via graph traversal. |
| **D. Borderline Cross-Modal Links** | **Filtered by Threshold** | Stage 4 candidate links with cosine $<0.65$ were excluded. | **Controlled**: 111 high-confidence links were preserved as `SAME_FINANCIAL_FACT` edges. |
| **E. Candidate Gate Limitations** | **Inherited** | Multi-hop reasoning is constrained to explicit graph paths. | **Observed**: Traversal horizon limitation in 67.8% of queries. |
