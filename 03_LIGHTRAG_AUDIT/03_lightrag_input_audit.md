# 03. LightRAG Input Corpus Audit — APSEZ FY24

## 1. Upstream Input Files Ingested

LightRAG ingested **8 raw text documents**, completely bypassing the upstream 974 atomic semantic chunks:

| Document ID | Source Filename | Character Count | Token Count | Status | LightRAG Chunks Produced |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `doc-7431e3b697b6943989bd2a16d3dff031` | `ADANIPORTS_FY24_Q1_Transcript.txt` | 65,345 | 16,842 | `processed` | 15 chunks |
| `doc-1d34d8a33b6db318088ba71502c694d5` | `ADANIPORTS_FY24_Q2_Transcript.txt` | 68,120 | 17,450 | `processed` | 15 chunks |
| `doc-4c651d661267a94a4ce70ded6d3b4a64` | `ADANIPORTS_FY24_Q3_Transcript.txt` | 71,450 | 18,200 | `processed` | 16 chunks |
| `doc-d9211ab3c29e05b65f24c6742b554da6` | `ADANIPORTS_FY24_Q4_Transcript.txt` | 65,345 | 16,700 | `processed` | 14 chunks |
| `doc-d5bfaf3a8c5bce9823cd8651d314e683` | `ADANIPORTS_FY24_Q1_PPT.txt` | 94,351 | 24,100 | `processed` | 23 chunks |
| `doc-09a4c852d2d931790b0da28ffe5ce59a` | `ADANIPORTS_FY24_Q2_PPT.txt` | 112,400 | 28,600 | `processed` | 28 chunks |
| `doc-e6856ab6290528f13efb5a7c764ffef1` | `ADANIPORTS_FY24_Q3_PPT.txt` | 118,500 | 30,100 | `processed` | 29 chunks |
| `doc-3e85b7b4562721dbd03648107cdd764e` | `ADANIPORTS_FY24_Q4_PPT.txt` | 134,800 | 34,200 | `processed` | 34 chunks |
| **Total** | **8 Full Source Files** | **730,311 chars** | **~186,192 tokens** | — | **174 native chunks** |

---

## 2. Ingestion Format Comparison

- **VectorRAG & KG-RAG**: Ingested **974 pre-chunked semantic units** (679 transcript chunks + 295 slide chunks).
- **LightRAG**: Ingested the **raw un-chunked document text**, applying its own internal fixed-size token chunker.
- **Consequence**: LightRAG chunks do **not** correspond 1-to-1 with the gold standard chunk IDs used in the benchmark metadata. To evaluate retrieval metrics, the Layer 1 evaluation notebook had to implement a text-overlap substring matcher (`LightRAG Evaluation (Layer 1).ipynb`, Cell 10).
