# 03. Input Data Truth & Lineage Audit — APSEZ FY24 HyperGraphRAG

## 1. Verified Upstream Input Datasets

| Dataset Description | Input Artifact File | Exact Count | Verification Method |
| :--- | :--- | :---: | :--- |
| **Transcript Financial Events** | `Transcript_Annotated_Financial_Events.jsonl` | **592 records** | Direct line count & JSON validation |
| **Presentation Financial Events** | `PPT_Annotated_Financial_Events.jsonl` | **526 records** | Direct line count & JSON validation |
| **Cross-Modal Event Links** | `relationships_threshold_070.jsonl` | **111 records** | Direct line count & JSON validation |
| **Source Transcript Corpus** | `ADANIPORTS_FY24_Transcript_Only.jsonl` | **679 chunks** | Upstream data audit reference |
| **Source Presentation Corpus** | `ADANIPORTS_FY24_PPT_Only.jsonl` | **295 slides** | Upstream data audit reference |
| **Total Ingested Events** | — | **1,118 events** | Exact sum: $592 + 526 = \mathbf{1,118}$ |

---

## 2. Forensic Reconciliations
- **FACT**: Exactly **1,118 financial events** were supplied to Stage 6A.
- **FACT**: Zero events were dropped during construction; all 1,118 events are explicitly present in the `member_events` lists across the 1,029 hyperedges.
