# 15. Unknowns, Ambiguities, and Missing Telemetry — APSEZ FY24

This document records items in the VectorRAG pipeline where evidence is incomplete or unpersisted.

---

## 1. Unresolved Technical Items
1. **Raw Vertex AI Token Usage Logs**: Per-request input/output token counts for the Gemini generation call in Cell 4 were not saved to JSONL during execution. Token counts were computed post-hoc via `tiktoken cl100k_base` in Audit v2.
2. **GPU vs. CPU Execution Trace**: The notebook contains CUDA initialization fallbacks (`torch.cuda.is_available()`). The exact GPU device used during the primary run (e.g. T4 vs. V100 vs. A100 on Colab) is unrecorded in metadata.
