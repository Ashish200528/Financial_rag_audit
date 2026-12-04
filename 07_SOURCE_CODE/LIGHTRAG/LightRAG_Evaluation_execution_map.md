# LightRAG Evaluation (Layer 1) — Execution Map

## Notebook Role & Overview
- **File**: `LightRAG Evaluation (Layer 1).ipynb`
- **Architecture**: LightRAG (Dual-Level Graph RAG)
- **Role**: Executes 115 benchmark questions in `mix` mode over entity and relationship graph subgraphs, queries Gemini 2.5 Flash, and outputs retrieved context and answers.

## Cell-by-Cell Execution Flow
- **Cells 1–4**: Initializes LightRAG working directory `d:\Internship\Paper 1\RAG\LightRAG\dickens\ADANIPORTS`.
- **Cells 5–8**: Loads prebuilt graph storage `graph_chunk_entity_relation.graphml` and vector databases `vdb_entities.json`, `vdb_relationships.json`, `vdb_chunks.json`.
- **Cells 9–11**: Implements `mix` retrieval combining low-level entity graphs with high-level relationship summaries.
- **Cells 12–14**: Formats broad subgraph context (Mean prompt tokens = **15,038.5**).
- **Cells 15–17**: Generates answers via `gemini-2.5-flash` and logs `system_outputs_lightrag.jsonl`.
