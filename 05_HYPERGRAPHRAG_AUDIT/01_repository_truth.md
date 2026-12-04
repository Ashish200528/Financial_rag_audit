# 01. Complete Repository & File Lineage Truth — APSEZ FY24 HyperGraphRAG

## Executive Summary
This document establishes the verified file inventory, execution status, and dependency graph for the **APSEZ FY24 Financial HyperGraphRAG** production pipeline.

---

## 1. Primary Evaluated Pipeline Files

| File Path | Role | Execution Evidence | Classification | Upstream Dependency | Downstream Consumer |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `RAG/Hypergraph/Hypergraph/run_stage6a_pipeline.py` | Stage 6A Hyperedge Construction | Produced `Financial_Hyperedges.jsonl` | **PRODUCTION** | `Transcript/PPT_Annotated_Events.jsonl`, `relationships_threshold_070.jsonl` | Stage 6B |
| `RAG/Hypergraph/Hypergraph/Financial_Hyperedges.jsonl` | Compiled Hyperedge Store | 1,029 JSON lines | **PRODUCTION** | Stage 6A | `run_stage6b_pipeline.py` |
| `RAG/Hypergraph/Hypergraph/run_stage6b_pipeline.py` | Stage 6B Indexing Pipeline | Generated embeddings and FAISS index | **PRODUCTION** | `Financial_Hyperedges.jsonl`, BGE-Large | Stage 6C |
| `RAG/Hypergraph/Hypergraph/hyperedge_embeddings.npy` | Dense Embedding Matrix (1029x1024) | 4.21 MB float32 NumPy array | **PRODUCTION** | Stage 6B | `financial_hypergraph.index` |
| `RAG/Hypergraph/Hypergraph/financial_hypergraph.index` | FAISS IndexFlatIP Store | 4.21 MB binary index | **PRODUCTION** | `hyperedge_embeddings.npy` | Stage 6C Retrieval |
| `RAG/Hypergraph/Hypergraph/hyperedge_metadata_mapping.json` | Row-to-Hyperedge ID Mapping | 1,029 JSON records | **PRODUCTION** | Stage 6B | Stage 6C Retrieval |
| `RAG/Hypergraph/Hypergraph/Stage6C_Full_Benchmark/run_stage6c_full_benchmark.py` | Stage 6C Benchmark Execution Script | Executed 115 benchmark questions | **PRODUCTION** | Vertex AI Batch API, FAISS Index | Full Benchmark Results |
| `RAG/Hypergraph/Hypergraph/Stage6C_Full_Benchmark/HyperGraphRAG_Full_Benchmark_Results.jsonl` | Master 115 Execution Output Log | 5.23 MB JSONL file | **PRODUCTION** | Stage 6C Execution | Stage 7 Multi-Layer Evaluation |
| `RAG/Hypergraph/Hypergraph/Stage7_Layer1_Evaluation/run_stage7a_layer1.py` | Layer 1 IR Evaluation Script | Generated Layer 1 metrics | **PRODUCTION** | Stage 6C Results | Final Results JSONL |
| `RAG/Hypergraph/Hypergraph/Stage7_Layer2_Evaluation/run_stage7b_layer2.py` | Layer 2 Financial Diagnostics Script | Generated Layer 2 metrics | **PRODUCTION** | Stage 6C Results | Final Results JSONL |
| `RAG/Hypergraph/Hypergraph/Stage7_Layer3_Evaluation/run_stage7c_layer3.py` | Layer 3 RAGAS Generation Eval Script | Generated Layer 3 metrics | **PRODUCTION** | Stage 6C Results | Final Results JSONL |
| `Final results/ADANIPORTS/evaluation_results_hypergraphrag.jsonl` | Master Standardized Evaluation File | 115 standardized multi-layer records | **PRODUCTION** | Stage 7 Evaluation Scripts | Master Dashboard |
| `Final results/ADANIPORTS/system_outputs_hypergraphrag.jsonl` | Master Standardized Outputs File | 115 standardized system output records | **PRODUCTION** | Master Compilation | Master Dashboard |
