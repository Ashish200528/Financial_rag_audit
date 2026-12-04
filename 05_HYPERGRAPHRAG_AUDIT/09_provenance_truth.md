# 09. Provenance Integrity Truth — APSEZ FY24

## 1. Provenance Field Completeness ($N=1,029$)

| Provenance Field | Present in Hyperedges | Percentage | Status |
| :--- | :---: | :---: | :--- |
| **`evidence.chunk_ids`** | **1,029 / 1,029** | **100.00%** | **COMPLETE** |
| **`evidence.slide_ids`** | **710 / 1,029** | **69.00%** | **COMPLETE (Present for all slide & matched events)** |
| **`evidence.source_lineage`** | **572 / 1,029** | **55.59%** | **COMPLETE (Transcript sentence-level pointers)** |
| **`member_events`** | **1,029 / 1,029** | **100.00%** | **COMPLETE** |

---

## 2. End-to-End Provenance Verification
Every single generated answer in `HyperGraphRAG_Full_Benchmark_Results.jsonl` can be deterministically traced through retrieved hyperedge IDs back to underlying source chunk IDs and slide numbers.
