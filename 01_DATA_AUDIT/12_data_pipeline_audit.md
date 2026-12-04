# 12. End-to-End Data Pipeline Assessment — APSEZ FY24

## 1. Architectural Strengths
1. **End-to-End Lineage Preservation**:
   - Every single event, node, hyperedge, and benchmark question tracks back to persistent source IDs (`ADANIPORTS-tran_Q1-p3-s9`, `ADANIPORTS_FY24_Q1_PPT_S005_C0000`).
2. **Robust Multi-Stage Checkpointing**:
   - Vertex AI batch prediction scripts and local embedding pipelines feature crash-resilient JSON state persistence (`checkpoint_transcript.json`, `checkpoint_ppt.json`).
3. **Structured Hyperedge Synthesis**:
   - Stage 6A and 6B convert fragmented graph nodes into self-contained, semantically rich retrieval blocks with 1024-dimensional BGE-Large embeddings.

---

## 2. Architectural Bottlenecks & Failure Modes

```mermaid
graph TD
    A[Raw Tabular Presentation Slides] -->|Flattened Text Extraction| B[Unstructured Continuous Text]
    B -->|Gemini Event Extraction| C[Omission of Complex Tables / 63% Slide Drop]
    
    D[Stage 3 BM25 + Gemini Slide Linker] -->|Omission of 105 Slides from Master Corpus| E[Historical Corpus Inconsistency]
    D -->|Strict Candidate Gate| F[Pruned Candidate Pool in Stage 4 Event Linking]
    
    G[130 Multi-Quarter Synthetic Findings] -->|Gemini Pro QA Synthesis| H[115 Extreme Multi-Hop Benchmark Questions]
    H -->|Avg 13.3 Evidence Items Required| I[Vector RAG Context Truncation Failure]
```

---

## 3. Reproducibility & Determinism Audit
- **Deterministic Modules**:
  - Sentence mapping (`map_sentences.py`): 100% reproducible.
  - Presentation slide splitting (`Master_data_preprocess.ipynb`): 100% reproducible.
  - Cross-modal cosine similarity (`resolve_financial_events.py`): 100% reproducible (BGE-Large-en-v1.5).
  - FAISS index construction (`Stage6B_Financial_Hyperedge_Indexing.ipynb`): 100% reproducible.
- **Stochastic / LLM Modules**:
  - Event extraction (Gemini 2.5 Flash at temperature=0.1): High determinism, minor token variations across runs.
  - Semantic annotation (Gemini 2.5 Flash at temperature=0.1): High determinism.
  - Benchmark finding and question generation (Gemini 2.5 Pro): Moderate stochasticity; requires saved JSONL artifacts for exact benchmark replication.
