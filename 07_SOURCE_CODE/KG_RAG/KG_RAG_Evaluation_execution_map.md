# KG_RAG_Evaluation — Execution Map

## Notebook Role & Overview
- **File**: `KG_RAG_Evaluation.ipynb`
- **Architecture**: Deterministic KG-RAG (Graph Subgraph Baseline)
- **Role**: Performs deterministic 1-hop BFS subgraph extraction over `financial_kg.graphml` (2,510 nodes, 3,941 edges), formats minimalist triples, and queries Gemini 2.5 Flash.

## Cell-by-Cell Execution Flow
- **Cells 1–3**: Imports `networkx`, `json`, `gemini-2.5-flash`.
- **Cells 4–6**: Loads NetworkX directed graph from `financial_kg.graphml`.
- **Cells 7–9**: Performs seed entity matching on benchmark questions using exact and fuzzy keyword matching.
- **Cells 10–12**: Traverses 1-hop outgoing edges from seed nodes to gather up to 20 candidate financial event triples.
- **Cells 13–15**: Formats minimal triple context (Mean prompt tokens = **626.0**).
- **Cells 16–18**: Executes generation loop and records `system_outputs_kgrag.jsonl` (Standardized latency = **0.1842s**).
