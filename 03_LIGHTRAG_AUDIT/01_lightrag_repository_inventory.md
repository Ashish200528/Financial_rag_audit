# 01. LightRAG Repository Inventory — APSEZ FY24

## Executive Overview
This document catalogs all codebase scripts, notebooks, persisted graph/vector stores, benchmark execution traces, and multi-layer evaluation outputs associated with the **APSEZ FY24 LightRAG** baseline implementation.

---

## 1. LightRAG Component Inventory Table

| File Path | Filename | Format | Role / Purpose | Stage | Dependencies | Consumers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RAG/LightRAG/examples/corpus/` | `LightRAG Evaluation (Layer 1).ipynb` | `.ipynb` | Primary evaluation notebook calculating Layer 1 (Precision, Recall, Hit Rate, MRR), preparing Layer 2 diagnostics, and executing Layer 3 RAGAS evaluation | Active Code | `LightRAG_Benchmark_Results.jsonl`, Vertex AI Gemini 2.5 Flash SDK | `evaluation_output/` | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/` | `LightRAG_Benchmark_Results.jsonl` | `.jsonl` | Raw LightRAG framework execution output for all 115 benchmark questions (queries, keywords, retrieved chunks, entities, relations, latency, answers) | Execution Trace | LightRAG `mix` query mode | `LightRAG Evaluation (Layer 1).ipynb` | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `graph_chunk_entity_relation.graphml` | `.graphml` | NetworkX knowledge graph containing 3,468 entity nodes and 6,146 relationship edges extracted from APSEZ FY24 corpus | Graph Store | LightRAG entity extraction (`gemini-2.5-flash`) | LightRAG query engine | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_full_docs.json` | `.json` | Key-value store containing the 8 raw ingested document files (4 EC transcripts + 4 PPT texts) | Doc KV Store | Ingestion pipeline | LightRAG chunker | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_doc_status.json` | `.json` | Metadata tracking processing status, timestamps, character counts, and chunk IDs for all ingested documents | Doc Status | Ingestion pipeline | LightRAG engine | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_text_chunks.json` | `.json` | 174 native LightRAG text chunks (1,200-token sliding window, 100 overlap) | Text Chunks | Ingestion chunker | NanoVectorDB / Context assembler | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_full_entities.json` | `.json` | Document-to-entity mapping store tracking extracted entity instances and descriptions | Entity KV Store | Entity extraction | Graph builder | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_full_relations.json` | `.json` | Document-to-relation mapping store tracking extracted relationship instances and descriptions | Relation KV Store | Relation extraction | Graph builder | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `kv_store_llm_response_cache.json` | `.json` | 13.3 MB cache of LLM entity/relation extraction calls and query decomposition responses | LLM Cache | Vertex AI Gemini API | LightRAG engine | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `vdb_chunks.json` | `.json` | NanoVectorDB containing 174 chunk embeddings (768-dim `text-embedding-004`) | Vector Store | Vertex AI Embedding API | Vector retrieval | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `vdb_entities.json` | `.json` | NanoVectorDB containing 3,468 entity embeddings (768-dim `text-embedding-004`) | Vector Store | Vertex AI Embedding API | Entity retrieval | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/rag_storage/` | `vdb_relationships.json` | `.json` | NanoVectorDB containing 6,146 relationship embeddings (768-dim `text-embedding-004`) | Vector Store | Vertex AI Embedding API | Relation retrieval | **ACTIVE / PERSISTED** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer1_Results.jsonl` | `.jsonl` | 115 records with Layer 1 retrieval metrics (Recall@5, Precision@5, Hit Rate@5, MRR@5) | Layer 1 Output | `LightRAG Evaluation (Layer 1).ipynb` | Final compilation | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer2_Input.jsonl` | `.jsonl` | 115 formatted records for LLM context quality diagnostics | Layer 2 Intermediate | `LightRAG Evaluation (Layer 1).ipynb` | LLM Judge | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer2_LLM_Diagnostics.jsonl` | `.jsonl` | 115 records with Layer 2 context relevance, noise, redundancy, and quality metrics | Layer 2 Output | Gemini 2.5 Flash Judge | Consolidated Report | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer2B_Sufficiency.jsonl` | `.jsonl` | 115 records with binary/categorical evidence sufficiency ratings | Layer 2B Output | Gemini 2.5 Flash Judge | Consolidated Report | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer3_Evaluation_Results.jsonl` | `.jsonl` | 115 records with RAGAS metrics (Faithfulness, Answer Relevancy, Answer Correctness) | Layer 3 Output | RAGAS evaluation harness | Consolidated Report | **ACTIVE / PRODUCTION** |
| `RAG/LightRAG/examples/corpus/evaluation_output/` | `LightRAG_Layer4_Engineering.json` / `.csv` | `.json` / `.csv` | Engineering telemetry logs (latency distributions, token distributions) | Layer 4 Output | Telemetry extraction | Engineering report | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `system_outputs_lightrag.jsonl` | `.jsonl` | Standardized 115 system output records with full context text, retrieved chunks, entities, and latency | Standardized Output | Final results compilation script | Master visualization | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `evaluation_results_lightrag.jsonl` | `.jsonl` | Standardized 115 multi-layer evaluation records | Standardized Evaluation | Final results compilation script | Master visualization | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `lightrag_implementation_details.md` | `.md` | Architectural specification document summarizing LightRAG pipeline design | Architecture Doc | Project documentation | Technical reporting | **ACTIVE / PRODUCTION** |

---

## 2. Execution Configuration & Models
- **Embedding Model**: Google Cloud Vertex AI `text-embedding-004` (768 embedding dimensions, `NanoVectorDB` backend).
- **LLM Extraction & Query Decomposition**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.1`).
- **Generation Model**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.1`, max token limit 2048).
- **Graph Engine**: `NetworkXStorage` (3,468 nodes, 6,146 edges).
- **Retrieval Mode**: `mix` mode (Dual vector search + 1-hop graph neighbor expansion).
