# 11. Consolidated Data Quality Findings — APSEZ FY24

## Executive Overview
This document compiles and categorizes all forensic data quality findings identified across the APSEZ FY24 financial RAG data generation pipeline. Each finding is classified by pipeline stage, severity, and potential downstream impact.

---

## 1. Quality Findings by Pipeline Stage

### Stage 1: Transcript Processing & Chunking
- **Finding 1.1 (Conversational & Procedural Noise Retained)**:
  - *Description*: 242 chunks (35.6% of transcripts) are under 100 characters. Chunks containing greetings, handovers ("Over to you, Karan"), and operator notices were not filtered during chunking.
  - *Severity*: **MEDIUM**.
  - *Impact*: Ingests low-entropy chunks into the vector store and event extraction pipeline.
- **Finding 1.2 (Isolated Single-Word Affirmations)**:
  - *Description*: Management answers such as "Yes." (`ADANIPORTS_FY24_Q3_EC_P007_C0012`) lack the preceding analyst context because chunking was split strictly by speaker turn.
  - *Severity*: **MEDIUM**.
  - *Impact*: Creates contextually orphaned chunks that cannot be properly evaluated in isolation.

### Stage 2: Presentation Processing & Structuring
- **Finding 2.1 (Unsegmented Massive Tabular Slides)**:
  - *Description*: 15 presentation slides exceed 3,000 characters (max 13,602 chars). Columnar layouts in ESG and port performance appendices were flattened into continuous text strings.
  - *Severity*: **HIGH**.
  - *Impact*: Tabular number-to-header relationships are corrupted, leading to potential LLM hallucination during retrieval.
- **Finding 2.2 (High Slide Rejection Rate during Event Extraction)**:
  - *Description*: 186 out of 295 slides (63.1%) produced `NO_EVENT`. While many are legitimate disclaimers, visual diagrams and charts without OCR descriptions were entirely lost.
  - *Severity*: **MEDIUM**.
  - *Impact*: Visual financial insights (e.g. bar charts of port throughput) were omitted from downstream structured knowledge.

### Stage 3: Master Corpus Construction
- **Finding 3.1 (Historical Omission of Linked Slides from Master Corpus)**:
  - *Description*: `ADANIPORTS_FY24_Master_Corpus.jsonl` (869 records) omitted 105 slides that were linked to transcripts, recovering only 190 orphan slides.
  - *Severity*: **HIGH (Historical) / RESOLVED in Active Corpus**.
  - *Impact*: Resolved by creating `ADANIPORTS_FY24_PPT_Only.jsonl` (295 slides) in `Master_data_preprocess.ipynb`.

### Stage 4: Financial Event Extraction
- **Finding 4.1 (Under-Extraction of Financial Attributes)**:
  - *Description*: In 84 transcript events (14.2%) and 31 PPT events (5.9%), numerical values present in the text description were not captured in the `financial_attributes` field.
  - *Severity*: **HIGH**.
  - *Impact*: Graph edges of type `MEASURES` are missing for these numerical facts, weakening KG-RAG traversal on quantitative queries.
- **Finding 4.2 (Schema Inconsistency across Extraction Passes)**:
  - *Description*: `financial_attributes` exists as an array in production JSONLs but was handled inconsistently in early evaluation scripts.
  - *Severity*: **LOW**.
  - *Impact*: Required defensive type checking in downstream scripts.

### Stage 5: Cross-Modal Event Linking
- **Finding 5.1 (Candidate Space Over-Pruning)**:
  - *Description*: Candidate generation was restricted strictly to `linked_slide_ids` from Stage 3 Gemini alignment. Any cross-document semantic match missed in Stage 3 was permanently excluded from event linking.
  - *Severity*: **MEDIUM**.
  - *Impact*: True cross-modal events were capped at 111 links; estimated 15-20 valid cross-modal connections were omitted.
- **Finding 5.2 (Threshold Sensitivity at 0.70 Boundary)**:
  - *Description*: 44 of the 111 accepted links have cosine similarities between 0.70 and 0.73, representing topical overlap rather than strict fact equivalence.
  - *Severity*: **MEDIUM**.
  - *Impact*: Merging borderline events into hyperedges introduces mild semantic noise into hyperedge summaries.

### Stage 6: Semantic Annotation & Normalization
- **Finding 6.1 (Unit Dropping in Numerical Facts)**:
  - *Description*: 18.4% of annotated numerical facts have `unit: null`.
  - *Severity*: **MEDIUM**.
  - *Impact*: Downstream reasoning engines must infer units (e.g. Cr vs. MMT) from context.

### Stage 7: Benchmark Construction
- **Finding 7.1 (Extreme Multi-Hop & Cross-Modal Skew)**:
  - *Description*: 100% of benchmark questions require both transcript and presentation evidence, and average 13.28 evidence items per question. Zero single-fact questions exist.
  - *Severity*: **CRITICAL (Evaluation Bias)**.
  - *Impact*: Traditional chunk-based vector RAG is fundamentally penalized by design, creating an artificially extreme performance gap compared to hypergraph-based methods.
