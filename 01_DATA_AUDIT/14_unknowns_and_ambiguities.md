# 14. Unknowns, Ambiguities, and Unresolved Questions — APSEZ FY24

This document records aspects of the APSEZ FY24 repository where evidence is incomplete, ambiguous, or where original execution runtime parameters could not be established with 100% certainty.

---

## 1. Unresolved Technical & Procedural Items

1. **Initial Raw PDF-to-Text Parsing Tooling**:
   - *Status*: **AMBIGUOUS**.
   - *Detail*: While `tran_Q[1-4].txt` and `ppt_Q[1-4]_extracted.txt` exist in `Data/ADANIPORTS/`, the exact script or PDF extraction library (e.g. `pypdf`, `pdfplumber`, `PyMuPDF`, or an external OCR tool) used to convert `ppt_Q1.pdf` into `ppt_Q1_extracted.txt` is not present in the workspace root or company folders.
2. **Intermediate Benchmark Variations (250 Questions)**:
   - *Status*: **OBSOLETE / EXPERIMENTAL ARTIFACTS**.
   - *Detail*: `ADANIPORTS_Master_Benchmark_250.jsonl` (78 records) and `ADANIPORTS_Refined_Benchmark_250.jsonl` (52 records) contain question subsets with schema mismatches (`original_question`, `reasoning_path`). These represent aborted intermediate iterations before the final 115-question pipeline in `Synthetic QA Generator7.ipynb` was adopted.
3. **Discrepancy in Raw GCS Prediction Log Timestamps**:
   - *Status*: **RESOLVED / HISTORICAL EVIDENCE**.
   - *Detail*: GCS prediction filename `batch_outputs_ppt_prediction-model-2026-07-24T16_15_35.195818Z_predictions.jsonl` confirms the exact execution timestamp of the Vertex AI batch job on Google Cloud.
