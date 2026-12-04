# 15. Contradictions and Inconsistencies Log — APSEZ FY24

This document logs explicit contradictions between documentation reports, notebook comments, filenames, and actual underlying data files.

---

## 1. Log of Identified Contradictions

| # | Artifact A (Claim / Report) | Artifact B (Underlying Ground Truth) | Forensic Resolution |
| :--- | :--- | :--- | :--- |
| **1** | `ADANIPORTS_FY24_Master_Corpus.jsonl` claimed to be the "Full FY24 Master Corpus" (869 records). | The true corpus contains 974 records (679 transcripts + 295 slides). | **FACT**: The 869 file only contained 190 orphan slides; 105 linked slides were omitted during merger. |
| **2** | Filename `ADANIPORTS_Master_Benchmark_250.jsonl` indicates 250 benchmark questions. | File actually contains only **78 records**; `ADANIPORTS_Refined_Benchmark_250.jsonl` contains **52 records**. | **FACT**: The generation run was stopped early due to rate limits/costs, and later replaced by `Synthetic QA Generator7.ipynb` (115 questions). |
| **3** | Report comments in `KG_PIPELINE_END_TO_END_DOCUMENTATION.md` reference 1,120 extracted events. | `All_Combined_Financial_Events.jsonl` contains exactly **1,118 events** (592 transcript + 526 PPT). | **FACT**: 2 duplicate raw PPT events were dropped during deduplication in `combine_and_deduplicate_ppt_events.py`. |
| **4** | Some evaluation notebooks describe benchmark questions as single-hop retrieval targets. | Empirical metadata audit proves that **100% of benchmark questions require multi-hop, cross-modal evidence** (avg 13.28 evidence items). | **FACT**: The benchmark is exclusively a complex reasoning multi-hop benchmark, not a single-hop lookup test. |
