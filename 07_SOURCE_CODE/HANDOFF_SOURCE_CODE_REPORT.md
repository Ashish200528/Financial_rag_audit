# Handoff Source Code & Artifact Report — APSEZ FY24

## Executive Summary
This report confirms the complete assembly of the **APSEZ FY24 Financial RAG Handoff Package** for Claude Code.

---

## 1. Architecture Entry Points Summary

| Architecture | Entry Point File | Primary Dependencies | Storage / Index Artifacts |
| :--- | :--- | :--- | :--- |
| **VectorRAG** | `07_SOURCE_CODE/VECTORRAG/original_path/RAG/ADANIPORTS/Vector Rag Pipeline (Gemini).ipynb` | `ADANIPORTS_Master_Corpus.jsonl` | `document_embeddings.npy` |
| **LightRAG** | `07_SOURCE_CODE/LIGHTRAG/original_path/RAG/LightRAG/examples/corpus/LightRAG Evaluation (Layer 1).ipynb` | `lightrag/` library modules | `graph_chunk_entity_relation.graphml`, vector databases |
| **Deterministic KG-RAG** | `07_SOURCE_CODE/KG_RAG/original_path/RAG/Hypergraph/KG_RAG/KG_RAG_Evaluation.ipynb` | `networkx` graph traversal | `financial_kg.graphml` (2,510 nodes, 3,941 edges) |
| **Financial HyperGraphRAG**| `07_SOURCE_CODE/HYPERGRAPHRAG/original_path/RAG/Hypergraph/Hypergraph/Stage6C_Full_Benchmark/run_stage6c_full_benchmark.py` | `run_stage6a_pipeline.py`, `run_stage6b_pipeline.py` | `Financial_Hyperedges.jsonl`, `financial_hypergraph.index` (1,029 vectors) |
| **Universal Evaluation** | `07_SOURCE_CODE/HYPERGRAPHRAG/original_path/RAG/Hypergraph/Hypergraph/Stage7_Layer1_Evaluation/run_stage7a_layer1.py` | Layer 1–4 Evaluation Scripts | `benchmark_metadata.jsonl` ($N=115$) |

---

## 2. Handoff Completeness Metrics
- **Total Copied Source Files**: 17 scripts and notebooks across 4 architectures.
- **Total Copied Data Artifacts**: 8 master data, graph, and index files.
- **Total Benchmark Artifacts**: 2 master benchmark files ($N=115$).
- **Total Runtime Traces**: 7 per-question runtime traces across all 4 systems.
- **Total Result Files**: 11 evaluation result and official metric files.
- **Missing Artifacts**: **0**
- **Ambiguous Artifacts**: **0**
- **Original Files Modified**: **0 (Strictly Read-Only)**
