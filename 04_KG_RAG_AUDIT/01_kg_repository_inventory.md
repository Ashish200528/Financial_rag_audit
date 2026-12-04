# 01. Deterministic KG-RAG Repository Inventory — APSEZ FY24

## Executive Overview
This document catalogs all scripts, notebooks, NetworkX graph stores, query processing components, execution logs, and multi-layer evaluation artifacts associated with the **APSEZ FY24 Deterministic Knowledge Graph RAG (KG-RAG)** baseline implementation.

---

## 1. KG-RAG Component Inventory Table

| File Path | Filename | Format | Role / Purpose | Stage | Dependencies | Consumers | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RAG/Hypergraph/knowledge_graph/` | `financial_knowledge_graph.graphml` | `.graphml` | Persisted NetworkX Directed Multigraph containing 2,510 nodes and 3,941 edges | Graph Store | Stage 4 Event Linking | KG Query Engine | **ACTIVE / PERSISTED** |
| `RAG/Hypergraph/knowledge_graph/` | `financial_knowledge_graph.gpickle` | `.gpickle` | Binary pickle representation of the NetworkX multigraph for fast in-memory loading | Binary Graph | Python NetworkX | KG Retrieval Engine | **ACTIVE / PERSISTED** |
| `RAG/Hypergraph/knowledge_graph/` | `kg_statistics.json` | `.json` | Metadata summary of graph node types, edge relations, density, and connected components | Graph Stats | Graph compilation | Audit / Reporting | **ACTIVE / PERSISTED** |
| `RAG/Hypergraph/KG_RAG/` | `KG_RAG_Answer_Generation_Batch.ipynb` | `.ipynb` | Primary batch generation notebook executing Phase A (Query Understanding), Phase B (Deterministic Graph Traversal), Phase C (Context Assembly), and Gemini 2.5 Flash answer synthesis | Generation Code | `gemini-2.5-flash`, `financial_knowledge_graph.gpickle` | `system_outputs_kgrag.jsonl` | **ACTIVE / PRODUCTION** |
| `RAG/Hypergraph/KG_RAG/` | `KG_RAG_Evaluation.ipynb` | `.ipynb` | Comprehensive 5-layer evaluation notebook evaluating Layer 0 (QU), Layer 1 (Precision/Recall/MRR), Layer 2 (Sufficiency), Layer 3 (RAGAS), Layer 4 (Topology) | Evaluation Code | Vertex AI Batch API, RAGAS harness | `evaluation_results_kgrag.jsonl` | **ACTIVE / PRODUCTION** |
| `RAG/Hypergraph/KG_RAG/` | `experiment_config.json` | `.json` | Configuration file specifying retrieval mode (`1-hop_weighted_diversified`), top-$K$ limits (`top_k_events=20`), temperature (0.0), thinking budget (512) | Config File | Pipeline parameters | Execution runtime | **ACTIVE / PRODUCTION** |
| `RAG/Hypergraph/KG_RAG/Stage7_Layer3_Evaluation/` | `run_stage7c_layer3.py` | `.py` | Standalone Python script executing Layer 3 RAGAS generation metrics (Faithfulness, Relevancy, Correctness) | Metric Script | LangChain Vertex AI | Evaluation results | **ACTIVE / PRODUCTION** |
| `RAG/Hypergraph/KG_RAG_Evaluation_Pipeline/` | `KG_RAG_Evaluation_Standalone.ipynb` | `.ipynb` | Standalone validation notebook replicating metric computations | Validation Code | Output logs | Checkpoint verification | **ACTIVE / VALIDATION** |
| `Final results/ADANIPORTS/` | `system_outputs_kgrag.jsonl` | `.jsonl` | Standardized system output records containing generated answers, retrieved chunks, entities, relations, latency, and tokens | Standardized Output | Final compilation script | Master visualization | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `evaluation_results_kgrag.jsonl` | `.jsonl` | Standardized 115 multi-layer evaluation records across all 5 evaluation layers | Standardized Evaluation | Final compilation script | Master visualization | **ACTIVE / PRODUCTION** |
| `Final results/ADANIPORTS/` | `kgrag_implementation_details.md` | `.md` | Architectural specification document detailing deterministic traversal, schema matching, and budget management | Architecture Doc | Project documentation | Technical reporting | **ACTIVE / PRODUCTION** |

---

## 2. Model & Execution Specifications
- **Graph Traversal Engine**: NetworkX `MultiDiGraph` (2,510 nodes, 3,941 directed edges, in-memory execution).
- **Query Understanding (Phase A)**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.0`, structured JSON output).
- **Retrieval Engine (Phase B)**: **100% Deterministic Schema-Matching & Multi-Hop Traversal** (Zero dense vector embeddings, zero ANN search).
- **Generation LLM (Phase D)**: Google Cloud Vertex AI `gemini-2.5-flash` (`temperature = 0.0`, `thinkingBudget: 512`, `max_output_tokens: 4096`).
