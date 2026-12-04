# 15. Final Assessment: APSEZ FY24 LightRAG Implementation

## A. What LightRAG Actually Does
LightRAG ingests 8 raw APSEZ FY24 reporting files, segments them into 174 large 1,200-token chunks, extracts an open-ended graph (3,468 entity nodes, 6,146 relationship edges) using `gemini-2.5-flash`, and indexes chunks, entities, and relations into 3 separate `NanoVectorDB` instances using `text-embedding-004` (768 dimensions). At query time (`mix` mode), it decomposes the query into high/low keywords, searches all 3 vector spaces, expands matched entities by 1-hop graph traversal, and bundles up to 15 chunks (averaging **14,210.6 context tokens**) into a large context window for `gemini-2.5-flash` generation.

---

## B. What is Confirmed Correct
- Correct persistence of NetworkX GraphML multigraph (3,468 nodes, 6,146 edges).
- Correct NanoVectorDB vector indexing across chunks, entities, and relations using `text-embedding-004`.
- High answer generation quality and factuality (`Faithfulness = 0.8579`, `Answer Correctness = 0.5263`).

---

## C. What is Questionable
- Evaluating LightRAG against VectorRAG when LightRAG receives **22.9x more prompt tokens** (15,038.5 vs. 656.9 tokens).
- Unconstrained 1-hop graph expansion around generic hub nodes (`Growth`, `Volumes`), which injects an average of **7.03 irrelevant noise chunks per query**.

---

## D. What is Likely Wrong
- Comparing Layer 1 Precision@5 and Recall@5 directly against VectorRAG, because LightRAG's 1,200-token chunks are structurally incompatible with the benchmark's fine-grained gold chunk IDs.

---

## E. What is Unknown
- Exact cumulative indexing cost and latency for offline graph extraction.

---

## F. Top 5 LightRAG Bottlenecks
1. **Excessive Graph Expansion Noise**: Generic hub nodes cause 1-hop traversal to retrieve 7.03 irrelevant chunks per query.
2. **Coarse Chunk Granularity**: 1,200-token chunks blend multiple speaker turns and presentation slides.
3. **Severe Context Window Bloat**: Delivering 15,000 prompt tokens increases generation latency and LLM cost.
4. **Entity Duplication & Aliasing**: Lack of entity normalization creates disconnected duplicate nodes (`APSEZ` vs. `Adani Ports`).
5. **Embedding Model Asymmetry**: Uses 768-dim Vertex embeddings rather than 1,024-dim BGE-Large.

---

## G. Top 5 Experimental Confounders
1. Context token disparity (15,038.5 vs. 656.9 tokens).
2. Chunking unit disparity (174 chunks of 1,200 tokens vs. 974 atomic semantic chunks).
3. Embedding model disparity (`text-embedding-004` vs. `BAAI/bge-large-en-v1.5`).
4. Retrieved item count disparity (15 chunks + subgraph vs. 5 chunks).
5. Substring overlap matching required for Layer 1 evaluation.

---

## H. Why LightRAG Produces Richer Context
LightRAG delivers an average of **14,210.6 context tokens** and 12.96 raw chunks per query, providing Gemini 2.5 Flash with comprehensive coverage across multiple reporting documents.

---

## I. Why LightRAG Produces Irrelevant / Noisy Context
1-hop graph expansion traverses through generic, high-degree hub nodes (`Growth`, `Volumes`, `Portfolio`), retrieving unrelated presentation slides and transcript discussions from other quarters.

---

## J. Methodological Comparability to VectorRAG
LightRAG is **not directly comparable to VectorRAG under equal retrieval conditions**, because it operates with a 22.9x larger context budget, a different chunking structure, and a different embedding model.

---

## K. Exact Data Package for Next-Stage Claude Analysis
- Complete 115-question trace: [`LIGHTRAG_AUDIT/RUNTIME_DATA/lightrag_115_question_trace.jsonl`](file:///d:/Internship/Paper%201/LIGHTRAG_AUDIT/RUNTIME_DATA/lightrag_115_question_trace.jsonl)
- Multi-architecture token distribution: [`LIGHTRAG_AUDIT/RUNTIME_DATA/lightrag_context_statistics.json`](file:///d:/Internship/Paper%201/LIGHTRAG_AUDIT/RUNTIME_DATA/lightrag_context_statistics.json)
- GraphML storage: [`RAG/LightRAG/examples/corpus/rag_storage/graph_chunk_entity_relation.graphml`](file:///d:/Internship/Paper%201/RAG/LightRAG/examples/corpus/rag_storage/graph_chunk_entity_relation.graphml)
