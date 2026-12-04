# 16. Failure Mode Decomposition Truth — APSEZ FY24

## 1. Verified Failure Mode Categorization ($N=115$)

| Failure Mechanism | Question Count | Percentage ($N=115$) | Mutual Exclusivity / Overlap | Root Cause Explanation |
| :--- | :---: | :---: | :--- | :--- |
| **Multi-Quarter Evidence Fragmentation** | **46** | **40.00%** | Overlaps with Top-5 budget constraints | Full-year questions require 3–5 quarterly hyperedges; Top-5 budget only retrieves 2–3. |
| **Dense Semantic Miss (Rank > 10)** | **34** | **29.57%** | Mutually exclusive from Top-10 hits | Free-form financial query phrasing failed to score in top 10 vectors. |
| **Top-5 Truncation (Ranks 6–10)** | **12** | **10.43%** | Mutually exclusive from Top-5 hits | Gold hyperedges ranked at positions 6–10 and were pruned by the $K=5$ context cutoff. |
| **Full / Multi-Hit Retrieval (Top-5)** | **65** | **56.52%** | Mutually exclusive from misses | At least one gold hyperedge retrieved in Top-5 context. |
