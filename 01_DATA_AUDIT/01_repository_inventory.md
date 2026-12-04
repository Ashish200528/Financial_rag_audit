# 01. Repository Inventory — APSEZ FY24 Scope

## Executive Summary
This document provides a comprehensive, forensic inventory of all data files, scripts, notebooks, intermediate artifacts, and reports relevant to **Adani Ports and Special Economic Zone Limited (APSEZ / Adani Ports)** for the reporting period **FY24** (Q1 FY24 to Q4 FY24). Non-APSEZ artifacts from the 9 other companies present in the parent repository (`HDFCBANK`, `HINDUNILVR`, `INDIGO`, `LT`, `POWERGRID`, `RELIANCE`, `SUNPHARMA`, `TATAMOTORS`, `TCS`) have been strictly excluded from this scope.

---

## 1. Company-Scoped File Inventory Table

| Path | Filename | Extension | Role / Purpose | Stage | Upstream Dependency | Downstream Consumer | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Data/ADANIPORTS/` | `tran_Q1.pdf` - `tran_Q4.pdf` | `.pdf` | Raw earnings call transcripts | Source | Investor Relations / BSE Filings | `tran_Q1.txt` - `tran_Q4.txt`, PDF Parsers | FINAL |
| `Data/ADANIPORTS/` | `tran_Q1.txt` - `tran_Q4.txt` | `.txt` | Plaintext transcripts with page delimiters | Source | `tran_Q1.pdf` - `tran_Q4.pdf` | `2. Transcript Chunker.ipynb`, `chunker.py` | FINAL |
| `Data/ADANIPORTS/` | `ppt_Q1.pdf` - `ppt_Q4.pdf` | `.pdf` | Raw investor presentation slide decks | Source | Investor Relations / BSE Filings | `ppt_Q1_extracted.txt` - `ppt_Q4_extracted.txt` | FINAL |
| `Data/ADANIPORTS/` | `ppt_Q1_extracted.txt` - `ppt_Q4_extracted.txt` | `.txt` | Extracted slide text with `--- Slide X ---` markers | Source | `ppt_Q1.pdf` - `ppt_Q4.pdf` | `Master_data_preprocess.ipynb`, `Transcript_PPT_Merger.ipynb` | FINAL |
| `Data/ADANIPORTS/Chunked_Transcripts/` | `tran_Q[1-4]_chunked.json` | `.json` | Raw sentence/speaker segmented transcript chunks | Intermediate | `tran_Q[1-4].txt`, `chunker.py` | `map_sentences.py` | INTERMEDIATE |
| `Data/ADANIPORTS/Chunked_Transcripts/` | `tran_Q[1-4]_mapped_sentences.json` | `.json` | Lineage-tagged mapped sentences | Intermediate | `tran_Q[1-4]_chunked.json`, `map_sentences.py` | `2. Transcript Chunker.ipynb` | INTERMEDIATE |
| `Data/ADANIPORTS/Chunked_Transcripts/` | `tran_Q[1-4]_semantic_chunks.json` | `.json` | 679 semantic chunks across 4 quarters | Intermediate | Mapped sentences, `2. Transcript Chunker.ipynb` | `Transcript_PPT_Merger.ipynb` | FINAL |
| `Data/ADANIPORTS/` | `ADANIPORTS_FY24_Master_Corpus.jsonl` | `.jsonl` | Original 869 master corpus records (679 transcript + 190 orphan PPT) | Intermediate | Semantic chunks + PPT slide memory | `Master_data_preprocess.ipynb` | OBSOLETE |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_Master_Corpus_Structured.jsonl` | `.jsonl` | 869 structured corpus records with `doc_id` / metadata dicts | Intermediate | `ADANIPORTS_FY24_Master_Corpus.jsonl` | `Master_data_preprocess.ipynb` | INTERMEDIATE |
| `RAG/ADANIPORTS/` & `RAG/Hypergraph/` | `ADANIPORTS_FY24_Transcript_Only.jsonl` | `.jsonl` | 679 pure Earnings Call (`_EC_`) transcript chunks | Final Data | `Master_data_preprocess.ipynb` | `Financial_Event_Extraction_Batch_Pipeline.ipynb`, Vector RAG | FINAL |
| `RAG/ADANIPORTS/` & `RAG/Hypergraph/` | `ADANIPORTS_FY24_PPT_Only.jsonl` | `.jsonl` | 295 pure Presentation (`_PPT_`) slide chunks | Final Data | `extracted_ppt/`, `Master_data_preprocess.ipynb` | `Financial_Event_Extraction_Batch_Pipeline.ipynb`, Vector RAG | FINAL |
| `RAG/ADANIPORTS/` | `ADANIPORTS_FY24_Embeddings.jsonl` | `.jsonl` | Precomputed embeddings for master corpus | Intermediate | `Embedding_generation.ipynb` | Vector RAG Pipeline | FINAL |
| `RAG/Hypergraph/` | `Transcript_Raw_Financial_Events.jsonl` | `.jsonl` | 592 raw extracted events from transcript corpus | Intermediate | `ADANIPORTS_FY24_Transcript_Only.jsonl`, Gemini 2.5 Flash | `resolve_financial_events.py`, Stage 5A Annotation | FINAL |
| `RAG/Hypergraph/` | `PPT_Raw_Financial_Events.jsonl` | `.jsonl` | 526 raw extracted events from presentation corpus | Intermediate | `ADANIPORTS_FY24_PPT_Only.jsonl`, Gemini 2.5 Flash | `resolve_financial_events.py`, Stage 5A Annotation | FINAL |
| `RAG/Hypergraph/` | `All_Combined_Financial_Events.jsonl` | `.jsonl` | 1,118 merged raw financial events | Intermediate | Raw Transcript + Raw PPT events | Knowledge Graph Construction | FINAL |
| `RAG/Hypergraph/` | `Failed_PPT_Records.jsonl` | `.jsonl` | 186 PPT records resulting in NO_EVENT / errors | Log/Artifact | Vertex AI Batch Predictions | Event Extraction Audit | FINAL |
| `RAG/Hypergraph/` | `Failed_Transcript_Records.jsonl` | `.jsonl` | 1 failed transcript record | Log/Artifact | Vertex AI Batch Predictions | Event Extraction Audit | FINAL |
| `RAG/Hypergraph/` | `full_similarity_scores.jsonl` | `.jsonl` | 1,216 candidate event pairs evaluated with BGE-Large cosine sim | Intermediate | Stage 4 Resolution Script (`resolve_financial_events.py`) | Threshold Filter Files | FINAL |
| `RAG/Hypergraph/` | `relationships_threshold_070.jsonl` | `.jsonl` | 111 accepted cross-modal links (threshold >= 0.70) | Final Data | `full_similarity_scores.jsonl` | Stage 5B KG Construction, Stage 6A Hyperedges | FINAL |
| `RAG/Hypergraph/` | `Transcript_Annotated_Financial_Events.jsonl` | `.jsonl` | 592 semantically annotated transcript events | Final Data | Stage 5A Batch Annotation (Gemini 2.5 Flash) | Stage 5B KG Construction, Stage 6A Hyperedges | FINAL |
| `RAG/Hypergraph/` | `PPT_Annotated_Financial_Events.jsonl` | `.jsonl` | 526 semantically annotated presentation events | Final Data | Stage 5A Batch Annotation (Gemini 2.5 Flash) | Stage 5B KG Construction, Stage 6A Hyperedges | FINAL |
| `RAG/Hypergraph/knowledge_graph/` | `kg_nodes.jsonl` | `.jsonl` | 2,510 KG nodes (Event, Entity, Metric, Time) | Final Data | Stage 5B KG Construction Script | KG-RAG Retrieval, Visualization | FINAL |
| `RAG/Hypergraph/knowledge_graph/` | `kg_edges.jsonl` | `.jsonl` | 4,019 KG edges (INVOLVES, MEASURES, OCCURRED_IN, SAME_FINANCIAL_FACT) | Final Data | Stage 5B KG Construction Script | KG-RAG Retrieval, Visualization | FINAL |
| `RAG/Hypergraph/knowledge_graph/` | `financial_knowledge_graph.graphml` | `.graphml` | GraphML serialization of the 2,510-node knowledge graph | Final Data | NetworkX exporter in Stage 5B | Gephi, NetworkX, KG-RAG | FINAL |
| `RAG/Hypergraph/Hypergraph/` | `Financial_Hyperedges.jsonl` | `.jsonl` | 1,029 constructed financial hyperedges (33 matched, 539 transcript, 457 PPT) | Final Data | Stage 6A Hyperedge Construction Script | Stage 6B Hyperedge Indexing | FINAL |
| `RAG/Hypergraph/Hypergraph/` | `Indexed_Financial_Hyperedges.jsonl` | `.jsonl` | 1,029 indexed hyperedges with serialized retrieval text | Final Data | Stage 6B Hyperedge Indexing Script | HyperGraphRAG Retrieval Pipeline | FINAL |
| `RAG/Hypergraph/Hypergraph/` | `financial_hypergraph.index` | `.index` | FAISS IndexFlatIP vector index (1024-dim, 1029 vectors) | Final Data | BAAI/bge-large-en-v1.5 embedding engine | HyperGraphRAG Retrieval Engine | FINAL |
| `Data/ADANIPORTS/` | `Stage1_Findings_Pool.jsonl` | `.jsonl` | 130 complex multi-quarter synthetic findings | Intermediate | `Synthetic QA Generator7.ipynb`, Gemini 2.5 Pro | `ADANIPORTS_Final_Benchmark.jsonl` | FINAL |
| `Data/ADANIPORTS/` & `RAG/ADANIPORTS/` | `ADANIPORTS_Final_Benchmark.jsonl` | `.jsonl` | 115 gold benchmark questions with answers, provenance, target entities | Final Benchmark | `Synthetic QA Generator7.ipynb` (Gemini 2.5 Pro + Flash) | Evaluation Pipelines (Vector, LightRAG, KG-RAG, HyperGraphRAG) | FINAL |
| `Final results/ADANIPORTS/` | `benchmark_metadata.jsonl` | `.jsonl` | 115 benchmark questions with full structured gold chunks, slides, categories | Final Benchmark | Metadata compiler scripts | Evaluation analysis & reporting | FINAL |

---

## 2. Multi-Company vs. APSEZ-Isolated Status
- **Root Directory Scripts**: Scripts such as `preprocess_helper.py`, `map_sentences.py`, and `resume_helper.py` in the workspace root are generic utility libraries used across multiple company pipelines.
- **Data Subdirectories**: `Data/ADANIPORTS/` contains exclusively APSEZ data. The remaining 9 company folders (`HDFCBANK`, `HINDUNILVR`, `INDIGO`, `LT`, `POWERGRID`, `RELIANCE`, `SUNPHARMA`, `TATAMOTORS`, `TCS`) contain independent datasets and were strictly excluded from this audit.
- **RAG Subdirectories**: `RAG/ADANIPORTS/`, `RAG/Hypergraph/`, and `Final results/ADANIPORTS/` are strictly dedicated to APSEZ FY24.
