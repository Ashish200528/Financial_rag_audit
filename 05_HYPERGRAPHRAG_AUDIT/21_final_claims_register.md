# 21. Final Claims Register — APSEZ FY24 HyperGraphRAG

| Claim ID | Claim Statement | Classification | Empirical Evidence / Artifact | Confidence Level |
| :---: | :--- | :---: | :--- | :---: |
| **TRUTH-01** | The compiled hypergraph contains exactly 1,029 hyperedges representing 1,118 financial events. | **FACT** | `Financial_Hyperedges.jsonl` | **100%** |
| **TRUTH-02** | 79.69% of hyperedges bind $\ge 3$ heterogeneous nodes (mean cardinality = 4.74 nodes). | **FACT** | `05_hyperedge_cardinality_truth.json` | **100%** |
| **TRUTH-03** | 33 matched composite hyperedges fuse 122 events across audio transcripts and presentation slides. | **FACT** | `Financial_Hyperedges.jsonl` | **100%** |
| **TRUTH-04** | HyperGraphRAG achieved the highest Recall@5 (0.1536) and Hit Rate@5 (0.6957) among all 4 evaluated baselines. | **FACT** | `evaluation_results_hypergraphrag.jsonl` | **100%** |
| **TRUTH-05** | HyperGraphRAG achieved the highest Answer Correctness (0.4915) and BERTScore F1 (0.8862) among all 4 baselines. | **FACT** | `evaluation_results_hypergraphrag.jsonl` | **100%** |
| **TRUTH-06** | Multi-quarter evidence fragmentation affects 46 benchmark questions (40.0%). | **FACT** | Question-level analysis ($N=115$) | **100%** |
| **TRUTH-07** | In 12 questions (10.43%), gold hyperedges ranked at positions 6–10 and were pruned by Top-5 cutoff. | **FACT** | `hypergraph_115_retrieval_truth.jsonl` | **100%** |
| **TRUTH-08** | Expanding retrieval budget to Top-10 ($K=10$) or constructing temporal trajectory hyperedges will increase complete sufficiency. | **HYPOTHESIS** | Rank distribution analysis | **High** |
