# Stage6_Financial_Hypergraph — Execution Map

## Pipeline Scripts & Notebooks
- **Notebooks**: `Stage6A_Financial_Hyperedge_Construction.ipynb`, `Stage6B_Financial_Hyperedge_Indexing.ipynb`
- **Execution Script**: `run_stage6c_full_benchmark.py`
- **Architecture**: Financial HyperGraphRAG (Higher-Order Relational Architecture)

## Execution Flow Across Stages
- **Stage 6A (`run_stage6a_pipeline.py`)**: Ingests 592 transcript events, 526 presentation events, and 111 Stage 4 cross-modal links. Extracts connected components to assemble **1,029 financial hyperedges** (33 matched multimodal, 539 transcript, 457 PPT).
- **Stage 6B (`run_stage6b_pipeline.py`)**: Serializes rich structured text blocks and encodes 1,029 unit-normalized 1024-dim vectors via `BAAI/bge-large-en-v1.5`. Builds FAISS `financial_hypergraph.index` (`IndexFlatIP`).
- **Stage 6C (`run_stage6c_full_benchmark.py`)**:
  - *Pass 1*: Queries Gemini 2.5 Flash for structured financial query understanding.
  - *Retrieval*: FAISS dense search retrieves Top-5 hyperedges (0.4573s latency).
  - *Context Fusion*: Unpacks member events and joins raw source prose (3,842.1 context tokens / 4,989.8 prompt tokens, 0.00 noise chunks).
  - *Pass 2*: Queries Gemini 2.5 Flash (`temperature = 0.0`, `thinkingBudget: 512`) to generate answers in `system_outputs_hypergraphrag.jsonl`.
- **Stage 7 (`run_stage7a_layer1.py` to `run_stage7d_layer4.py`)**: Universal 5-layer multi-metric evaluation harness.
