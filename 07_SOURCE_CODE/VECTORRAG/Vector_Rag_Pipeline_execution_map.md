# Vector Rag Pipeline (Gemini) — Execution Map

## Notebook Role & Overview
- **File**: `Vector Rag Pipeline (Gemini).ipynb`
- **Architecture**: VectorRAG (Dense Retrieval Baseline)
- **Role**: Executes 115 benchmark questions using BGE-Large dense retrieval over master corpus chunks, queries Gemini 2.5 Flash, and generates system outputs.

## Cell-by-Cell Execution Flow
- **Cells 1–3**: Environment setup, API key initialization (`GOOGLE_API_KEY`), dependency imports (`google.generativeai`, `tiktoken`, `sklearn`).
- **Cells 4–6**: Loads `ADANIPORTS_Master_Corpus.jsonl` (974 chunks) and precomputed `document_embeddings.npy` (974 x 1024 float32).
- **Cells 7–9**: Loads benchmark questions from `benchmark_metadata.jsonl` ($N=115$).
- **Cells 10–12**: Defines `retrieve_top_k(query, k=5)` using cosine similarity over BGE-Large dense vectors.
- **Cells 13–15**: Constructs prompt with Top-5 retrieved chunks (Mean prompt tokens = **656.9**).
- **Cells 16–18**: Executes Vertex AI `gemini-2.5-flash` generation loop and saves `system_outputs_vectorrag.jsonl`.
