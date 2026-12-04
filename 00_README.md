# APSEZ FY24 Financial RAG Research Handoff Package for Claude Code

## Overview
This handoff package provides the complete, independently verified source code, datasets, graphs, hyperedges, FAISS indices, embeddings, benchmark files, runtime traces, results, configurations, and forensic audit reports for the **APSEZ FY24 Financial RAG Research Project**.

---

## Directory Structure

```
FINANCIAL_RAG_CLAUDE_HANDOFF/
├── 00_README.md                         # Master Handoff Documentation (This File)
│
├── 01_DATA_AUDIT/                       # Upstream Data Pipeline Forensic Audit (16 Reports)
├── 02_VECTORRAG_AUDIT/                  # VectorRAG Architecture Forensic Audit (17 Reports)
├── 03_LIGHTRAG_AUDIT/                   # LightRAG Architecture Forensic Audit (15 Reports)
├── 04_KG_RAG_AUDIT/                     # Deterministic KG-RAG Forensic Audit & Final Validation (29 Reports)
├── 05_HYPERGRAPHRAG_AUDIT/              # Financial HyperGraphRAG Forensic Audit & Truth Audit (46 Reports)
├── 06_EVALUATION_AUDIT/                 # Universal 4-Architecture Evaluation Forensic Audit (17 Reports)
│
├── 07_SOURCE_CODE/                      # Verified Source Code & Notebooks
│   ├── VECTORRAG/                       # VectorRAG Pipelines & Companion Execution Map
│   ├── LIGHTRAG/                        # LightRAG Core Library, Pipeline & Companion Execution Map
│   ├── KG_RAG/                          # KG-RAG Execution Notebook & Companion Execution Map
│   ├── HYPERGRAPHRAG/                   # Stage 6A, 6B, 6C, and Stage 7 Pipelines & Companion Execution Map
│   ├── SHARED/                          # Universal Embedder, Evaluator, and Judge Specifications
│   ├── FILE_HASH_MANIFEST.json          # SHA-256 Hashes for All Source Code Files
│   ├── MASTER_DEPENDENCY_MAP.md         # End-to-End System Architecture Flowchart
│   ├── MISSING_AND_AMBIGUOUS.md         # Missing / Ambiguous Artifact Assessment (0 Missing, 0 Ambiguous)
│   └── HANDOFF_SOURCE_CODE_REPORT.md    # Source Code Inventory & Execution Entry Points Report
│
├── 08_DATA/                             # Active Financial Datasets, Graphs, Indices & Embeddings
│   ├── Transcript_Annotated_Financial_Events.jsonl # 592 Transcript Events
│   ├── PPT_Annotated_Financial_Events.jsonl        # 526 Presentation Events
│   ├── relationships_threshold_070.jsonl          # 111 Cross-Modal Equivalence Links
│   ├── Financial_Hyperedges.jsonl                 # 1,029 Compiled Hyperedges
│   ├── Indexed_Financial_Hyperedges.jsonl         # 1,029 Serialized Retrieval Text Blocks
│   ├── hyperedge_metadata_mapping.json            # 1,029 FAISS Row-to-Hyperedge Metadata Lookups
│   ├── financial_hypergraph.index                 # 4.21 MB FAISS IndexFlatIP Dense Vector Index
│   ├── hyperedge_embeddings.npy                   # 1,029 x 1024 float32 BGE Vectors (4.21 MB)
│   ├── financial_kg.graphml                       # Deterministic KG (2,510 nodes, 3,941 edges)
│   └── DATA_HASH_MANIFEST.json                    # SHA-256 Hashes for All Data Files
│
├── 09_BENCHMARK/                        # APSEZ FY24 115-Question Financial Reasoning Benchmark
│   ├── benchmark_metadata.jsonl                   # Master 115 Questions, Categories & Gold Evidence
│   ├── ADANIPORTS_Final_Benchmark.txt             # Human-Readable Benchmark Reference
│   └── benchmark_manifest.json                    # Benchmark Manifest & Verification
│
├── 10_RUNTIME_TRACES/                   # Machine-Readable Per-Question Execution Traces
│   ├── VECTORRAG/                       # 115-Question Generation Inputs & Traces
│   ├── LIGHTRAG/                        # 115-Question Execution Traces
│   ├── KG_RAG/                          # 115-Question Traces & Candidate-Level Candidate Pools
│   ├── HYPERGRAPHRAG/                   # 115-Question Traces & Retrieval Truth Records
│   └── EVALUATION/                      # 4-Architecture Retrieval Comparison & Question Matrix
│
├── 11_RESULTS/                          # Final Standardized Results & Recomputed Statistics
│   ├── official_four_architecture_metrics.json    # Authoritative Metrics JSON
│   ├── official_four_architecture_metrics.csv     # Authoritative Metrics CSV
│   ├── evaluation_results_*.jsonl                 # Master 115 Multi-Layer Evaluation Records
│   ├── system_outputs_*.jsonl                     # 115 Generated System Answers
│   ├── 12_recomputed_results.json                 # Recomputed Stats, Paired t-tests & Wilcoxon Tests
│   └── result_version_manifest.json               # Result File Manifest
│
└── 12_CONFIGS_AND_PROMPTS/              # System Hyperparameters, Prompts & Configurations
    ├── system_configurations.json                 # Model, Hyperparameters & System Prompt Registry
    └── config_manifest.json                       # Configuration Manifest
```
