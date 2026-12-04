# 02. Reconstructed Actual Data Lineage — APSEZ FY24

## Pipeline Architecture Overview
The actual pipeline that generated the APSEZ FY24 financial RAG research dataset consists of two parallel and interrelated sub-pipelines:
1. **The Corpus & Knowledge Representation Pipeline** (Raw Text -> Structured Corpus -> Raw Events -> Resolved Links -> Semantic Annotation -> Knowledge Graph -> Financial Hyperedges & Vector Indices).
2. **The Benchmark Generation Pipeline** (Raw Corpus -> Entity Discovery -> Multi-Quarter Finding Synthesis -> Question/Answer Generation & Validation -> Gold Metadata Compilation).

```mermaid
flowchart TD
    subgraph Raw Sources
        T_PDF["Raw Transcript PDFs (Q1-Q4)"] --> T_TXT["Raw Transcript TXTs (Q1-Q4)"]
        P_PDF["Raw PPT PDFs (Q1-Q4)"] --> P_TXT["Extracted Slide TXTs (Q1-Q4)"]
    end

    subgraph Corpus Construction
        T_TXT -->|chunker.py + map_sentences.py| MAPPED["Mapped Sentences (1,719 items)"]
        MAPPED -->|2. Transcript Chunker.ipynb| SEM_CHUNKS["Semantic Chunks (679 chunks)"]
        SEM_CHUNKS & P_TXT -->|Transcript_PPT_Merger.ipynb| OLD_MC["Master Corpus (869 chunks: 679 EC + 190 Orphan PPT)"]
        OLD_MC -->|Master_data_preprocess.ipynb| EC_ONLY["ADANIPORTS_FY24_Transcript_Only.jsonl (679 chunks)"]
        P_TXT -->|Master_data_preprocess.ipynb| PPT_ONLY["ADANIPORTS_FY24_PPT_Only.jsonl (295 slides)"]
    end

    subgraph Event Extraction & Linking
        EC_ONLY -->|Gemini 2.5 Flash Batch| T_EVENTS["Transcript Raw Events (592 events)"]
        PPT_ONLY -->|Gemini 2.5 Flash Batch| P_EVENTS["PPT Raw Events (526 events)"]
        T_EVENTS & P_EVENTS -->|BGE-Large Cosine Sim >= 0.70| LINKS["Cross-Modal Links (111 links)"]
    end

    subgraph Semantic Annotation & KG
        T_EVENTS & P_EVENTS -->|Gemini 2.5 Flash Annotation| ANNOTATED["Annotated Events (1,118 events)"]
        ANNOTATED & LINKS -->|Stage5B NetworkX| KG["Knowledge Graph (2,510 Nodes, 4,019 Edges)"]
        ANNOTATED & LINKS -->|Stage6A Construction| HYPER["Financial Hyperedges (1,029 Hyperedges)"]
        HYPER -->|Stage6B BGE-Large + FAISS| FAISS_IDX["FAISS FlatIP Index (1024-dim, 1029 vectors)"]
    end

    subgraph Benchmark Construction
        EC_ONLY & P_TXT -->|Regex + Gemini Flash| ENTITIES["Smart Discovered Entities (ADANIPORTS_Smart_Entities.txt)"]
        ENTITIES & EC_ONLY & P_TXT -->|Gemini 2.5 Pro| FINDINGS["Stage 1 Findings Pool (130 multi-quarter findings)"]
        FINDINGS -->|Gemini 2.5 Pro QA + Flash Filter| FINAL_BENCH["Final Benchmark (115 QA Pairs)"]
        FINAL_BENCH -->|Metadata Compiler| BENCH_META["Benchmark Metadata (115 questions with gold IDs)"]
    end
```

---

## Detailed Stage-by-Stage Forensic Trace

### Stage 1: Transcript Preprocessing & Semantic Chunking
- **Input Files**: `Data/ADANIPORTS/tran_Q[1-4].txt`
- **Output Files**: `Data/ADANIPORTS/Chunked_Transcripts/tran_Q[1-4]_semantic_chunks.json` (679 items: Q1=150, Q2=174, Q3=141, Q4=214).
- **Executed Code**: `2. Transcript Chunker.ipynb`, `chunker.py`, `map_sentences.py`.
- **Model**: Deterministic regex and rule-based parser.
- **Transformation**: Transcripts are parsed for page markers, speaker tags, and line-level sentence boundaries. Sentence mapping attaches lineage tags (`ADANIPORTS-tran_Q1-p3-s1`). Semantic chunking merges consecutive sentences by speaker and topic boundary.

### Stage 2: Presentation Slide Extraction & Structuring
- **Input Files**: `Data/ADANIPORTS/ppt_Q[1-4]_extracted.txt`
- **Output Files**: `RAG/ADANIPORTS/ADANIPORTS_FY24_PPT_Only.jsonl` (295 slide records: Q1=56, Q2=76, Q3=78, Q4=85).
- **Executed Code**: `Master_data_preprocess.ipynb` (Cell 2).
- **Model**: Deterministic regex splitting on `--- Slide (\d+) ---`.
- **Transformation**: Raw extracted text files are split by slide headers, assigned global chunk IDs (`ADANIPORTS_FY24_Q{q}_PPT_S{s:03d}_C0000`), and structured with standard metadata dictionaries.

### Stage 3: Master Corpus Resolution & Structured Split
- **Input Files**: `Data/ADANIPORTS/ADANIPORTS_FY24_Master_Corpus.jsonl` (869 records)
- **Output Files**: `RAG/ADANIPORTS/ADANIPORTS_FY24_Transcript_Only.jsonl` (679 records) and `RAG/ADANIPORTS/ADANIPORTS_FY24_PPT_Only.jsonl` (295 records).
- **Executed Code**: `Master_data_preprocess.ipynb` (Cells 1 & 2).
- **Finding / Forensic Fact**: The original master corpus file (`ADANIPORTS_FY24_Master_Corpus.jsonl`) created by `Transcript_PPT_Merger.ipynb` contained 679 transcript chunks and 190 "orphan" presentation slides appended as synthetic chunks. Because 105 slides were linked to transcript chunks during the alignment step, they were omitted from orphan recovery. `Master_data_preprocess.ipynb` correctly reconstructed the full 295 presentation slides into a standalone PPT corpus.

### Stage 4: Financial Event Extraction
- **Input Files**: `ADANIPORTS_FY24_Transcript_Only.jsonl` (679 records) and `ADANIPORTS_FY24_PPT_Only.jsonl` (295 records).
- **Output Files**: `Transcript_Raw_Financial_Events.jsonl` (592 events), `PPT_Raw_Financial_Events.jsonl` (526 events), `All_Combined_Financial_Events.jsonl` (1,118 events).
- **Executed Code**: `Financial_Event_Extraction_Batch_Pipeline.ipynb` & `combine_and_deduplicate_ppt_events.py`.
- **Model**: Vertex AI `gemini-2.5-flash` (`temperature=0.1`, JSON mode).
- **Transformation**: Asynchronous Vertex AI batch prediction extracts structured financial events with entities, financial attributes, temporal attributes, and event categories.

### Stage 5: Cross-Modal Event Linking / Resolution
- **Input Files**: `Transcript_Raw_Financial_Events.jsonl` and `PPT_Raw_Financial_Events.jsonl`.
- **Output Files**: `full_similarity_scores.jsonl` (1,216 pairs), `relationships_threshold_070.jsonl` (111 links).
- **Executed Code**: `resolve_financial_events.py` (Stage 4).
- **Model**: `BAAI/bge-large-en-v1.5` (Embedding dim=1024, max_seq_length=512, cosine similarity).
- **Transformation**: Candidate pairs are generated by restricting transcript events to slides present in `linked_slide_ids`. Embeddings of event representations (`event_type
event_title
description`) are computed and cosine similarities calculated. A threshold of 0.70 is applied to select `SAME_FINANCIAL_FACT` relations.

### Stage 6: Semantic Event Annotation & Normalization
- **Input Files**: `Transcript_Raw_Financial_Events.jsonl` (592 events) and `PPT_Raw_Financial_Events.jsonl` (526 events).
- **Output Files**: `Transcript_Annotated_Financial_Events.jsonl` (592 events) and `PPT_Annotated_Financial_Events.jsonl` (526 events).
- **Executed Code**: `Stage5A_Financial_Event_Semantic_Annotation_Batch.ipynb`.
- **Model**: Vertex AI `gemini-2.5-flash` (`temperature=0.1`, JSON mode).
- **Transformation**: Maps raw events into canonical event names, standardized financial dimensions, statement types, business entities, and numerical facts.

### Stage 7: Structured Knowledge Representation (KG & Hyperedges)
- **Input Files**: Annotated event files + `relationships_threshold_070.jsonl`.
- **Output Files**:
  - KG: `kg_nodes.jsonl` (2,510 nodes), `kg_edges.jsonl` (4,019 edges), `financial_knowledge_graph.graphml`.
  - Hypergraph: `Financial_Hyperedges.jsonl` (1,029 hyperedges), `Indexed_Financial_Hyperedges.jsonl` (1,029 hyperedges), `financial_hypergraph.index` (FAISS FlatIP index).
- **Executed Code**: `Stage5B_Financial_Knowledge_Graph_Construction.ipynb`, `run_stage6a_pipeline.py`, `run_stage6b_pipeline.py`.
- **Transformation**: Stage 5B builds a NetworkX Knowledge Graph. Stage 6A groups linked cross-modal events and singleton events into higher-order hyperedges. Stage 6B builds structured textual retrieval blocks and generates 1024-dim BGE-Large embeddings stored in FAISS.

### Stage 8: Benchmark Construction & Validation
- **Input Files**: Master Corpus (`ADANIPORTS_FY24_Master_Corpus.jsonl`), Slide bank (`ppt_Q[1-4]_extracted.txt`).
- **Output Files**: `Stage1_Findings_Pool.jsonl` (130 findings), `ADANIPORTS_Final_Benchmark.jsonl` (115 QA pairs), `benchmark_metadata.jsonl` (115 QA pairs with gold context).
- **Executed Code**: `Synthetic QA Generator7.ipynb`.
- **Models**: `gemini-2.5-pro` (Findings extraction & QA generation) and `gemini-2.5-flash` (Verification and filtering).
- **Transformation**: 130 complex multi-quarter findings were extracted from entity-clustered transcripts and linked slides. Unforced QA generation synthesized 115 benchmark questions passing strict multi-hop and factual verification checks.
