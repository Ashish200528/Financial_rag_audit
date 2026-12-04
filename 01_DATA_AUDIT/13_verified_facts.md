# 13. Verified Ground-Truth Facts — APSEZ FY24

This document records ONLY facts verified directly from actual code execution, file contents, data schemas, and mathematical calculations. No assumptions, hypotheses, or extrapolated claims are included.

---

## 1. Corpus Statistics (Verified)
- **Active Transcript Corpus Records**: Exactly **679 chunks** in `ADANIPORTS_FY24_Transcript_Only.jsonl`.
  - Q1 FY24: 150 chunks
  - Q2 FY24: 174 chunks
  - Q3 FY24: 141 chunks
  - Q4 FY24: 214 chunks
- **Active Presentation Corpus Records**: Exactly **295 slides** in `ADANIPORTS_FY24_PPT_Only.jsonl`.
  - Q1 FY24: 56 slides (`S001` to `S056`)
  - Q2 FY24: 76 slides (`S001` to `S076`)
  - Q3 FY24: 78 slides (`S001` to `S078`)
  - Q4 FY24: 85 slides (`S001` to `S085`)
- **Combined Active Corpus Records**: Exactly **974 records** (679 transcript + 295 presentation).
- **Historical Master Corpus Records**: Exactly **869 records** in `Data/ADANIPORTS/ADANIPORTS_FY24_Master_Corpus.jsonl` (679 transcript chunks + 190 orphan slides).

---

## 2. Event Extraction & Linking Facts (Verified)
- **Raw Transcript Events Extracted**: Exactly **592 events** from 353 transcript chunks.
- **Raw Presentation Events Extracted**: Exactly **526 events** from 137 presentation slides.
- **Total Combined Raw Events**: Exactly **1,118 events**.
- **Failed / No-Event Presentation Records**: Exactly **186 slides**.
- **Failed Transcript Records**: Exactly **1 chunk** (`ADANIPORTS_FY24_Q4_EC_P003_C0010`).
- **Event Extraction Model**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature=0.1`, `max_output_tokens=2048`, `response_mime_type="application/json"`).
- **Evaluated Cross-Modal Candidate Pairs**: Exactly **1,216 pairs** in `full_similarity_scores.jsonl`.
- **Accepted Cross-Modal Links at Threshold 0.70**: Exactly **111 links** in `relationships_threshold_070.jsonl`.
- **Linking Embedding Model**: `BAAI/bge-large-en-v1.5` (Dense dimension = 1,024, max token sequence length = 512).

---

## 3. Knowledge Graph & Hypergraph Facts (Verified)
- **Knowledge Graph Nodes**: Exactly **2,510 nodes** in `kg_nodes.jsonl` (1,118 Event, 761 Entity, 565 Metric, 66 Time).
- **Knowledge Graph Edges**: Exactly **4,019 edges** in `kg_edges.jsonl` (1,901 INVOLVES, 1,476 MEASURES, 531 OCCURRED_IN, 111 SAME_FINANCIAL_FACT).
- **Financial Hyperedges**: Exactly **1,029 hyperedges** in `Financial_Hyperedges.jsonl`.
  - Matched Cross-Modal Hyperedges: **33 hyperedges**
  - Transcript-Only Hyperedges: **539 hyperedges**
  - PPT-Only Hyperedges: **457 hyperedges**
- **FAISS Hypergraph Index**: Exactly **1,029 vectors** in `financial_hypergraph.index` (IndexFlatIP, dimension = 1,024).

---

## 4. Benchmark Facts (Verified)
- **Final Validated Benchmark Size**: Exactly **115 questions** in `ADANIPORTS_Final_Benchmark.jsonl` and `benchmark_metadata.jsonl`.
- **Multi-Modal Requirement**: Exactly **115 out of 115 questions (100.0%)** require evidence from both transcripts and presentations.
- **Multi-Evidence Requirement**: Exactly **115 out of 115 questions (100.0%)** require >1 evidence object.
- **Single-Evidence Questions**: Exactly **0 out of 115 questions (0.0%)**.
- **Average Evidence per Question**: **4.70 transcript chunks** + **8.57 presentation slides** = **13.28 total evidence items per question**.
- **Benchmark Generator Models**: `gemini-2.5-pro` (Synthesis) and `gemini-2.5-flash` (Verification).
