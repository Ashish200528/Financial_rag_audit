# 02. Line-by-Line Pipeline Execution Trace — APSEZ FY24 HyperGraphRAG

## Executive Summary
This document traces the exact executed code paths from raw event files to final multi-layer evaluation.

---

## 1. Stage 6A: Hyperedge Assembly (`run_stage6a_pipeline.py`)

- **Lines 16–22**: Loads 592 transcript events, 526 presentation events, and 111 cross-modal relationships.
- **Lines 31–36**: Builds bidirectional adjacency graph `adj[tid].add(pid)` and `adj[pid].add(tid)` on cross-modal links.
- **Lines 50–95**: Iterates through connected components. For components with $>1$ event, extracts member events from both modalities, reconciles canonical names, deduplicates semantic fields (280 fields pruned), deduplicates provenance references (280 references pruned), and outputs a composite hyperedge.
- **Lines 100–145**: For unlinked events, instantiates singleton hyperedges with exact provenance pointers.
- **Output**: Exactly **1,029 hyperedges** saved to `Financial_Hyperedges.jsonl`.

---

## 2. Stage 6B: Dense Vector Indexing (`run_stage6b_pipeline.py`)

- **Lines 38–75**: Defines `build_retrieval_text(hyperedge)` serializing canonical event name, member descriptions, business entities, financial metrics, timeframes, numerical facts, and source chunk provenance.
- **Lines 85–110**: Loads `BAAI/bge-large-en-v1.5` onto PyTorch, encodes all 1,029 text blocks in batches with unit L2 normalization (`normalize_embeddings=True`).
- **Lines 115–130**: Instantiates FAISS `IndexFlatIP(1024)`, adds the 1,029 normalized vectors, and serializes `financial_hypergraph.index` and `hyperedge_metadata_mapping.json`.

---

## 3. Stage 6C: Two-Pass Full Benchmark Execution (`run_stage6c_full_benchmark.py`)

- **Pass 1 (Lines 110–180)**: Generates Gemini 2.5 Flash batch requests extracting structured financial query entities, metrics, intent, and time anchors.
- **Retrieval (Lines 200–260)**: Encodes structured query representation with BGE-Large, performs FAISS `index.search(query_vec, k=5)`, and retrieves Top-5 hyperedges.
- **Context Reconstruction (Lines 270–340)**: Unpacks retrieved hyperedge member events, retrieves underlying source chunk and slide prose, and constructs structured Higher-Order Context cards (Mean context tokens = **3,842.1**).
- **Pass 2 Generation (Lines 350–420)**: Calls Gemini 2.5 Flash (`temperature = 0.0`, `thinkingBudget: 512`) to synthesize final evidence-grounded answers.
