# 06. Retrieval Logic & Dual-Search Audit — APSEZ FY24

## 1. Dual-Search Candidate Generation Algorithm

VectorRAG executes a **Dual-Candidate Retrieval with Global Sort** strategy:

```python
# 1. Query Encoding
query_prefix = "Represent this sentence for searching relevant passages: "
query_vector = embedding_model.encode(query_prefix + question, normalize_embeddings=True, convert_to_numpy=True)

# 2. Independent Search over Transcripts (Top-5)
t_similarities = np.dot(t_matrix, query_vector)
t_top_indices = np.argsort(t_similarities)[::-1][:top_k]

# 3. Independent Search over Presentations (Top-5)
p_similarities = np.dot(p_matrix, query_vector)
p_top_indices = np.argsort(p_similarities)[::-1][:top_k]

# 4. Candidate Pooling (10 Candidates Total)
scored_candidates = []
for idx in t_top_indices:
    scored_candidates.append({"score": float(t_similarities[idx]), "chunk_id": t_ids[idx]})
for idx in p_top_indices:
    scored_candidates.append({"score": float(p_similarities[idx]), "chunk_id": p_ids[idx]})

# 5. Global Sort & Final Top-K Selection
scored_candidates.sort(key=lambda x: x["score"], reverse=True)
retrieved_chunks = scored_candidates[:top_k] # Exactly 5 chunks
```

---

## 2. Empirical Modality Distribution in Top-5

Across the 115 benchmark questions:
- **Mixed Retrieval (Both Transcripts & Presentations in Top-5)**: **73 questions (63.5%)**
- **Presentation-Only Retrieval (5 PPT Slides)**: **23 questions (20.0%)**
- **Transcript-Only Retrieval (5 Transcript Chunks)**: **19 questions (16.5%)**

---

## 3. Analysis of Dual-Search Properties

1. **Guaranteed Modality Candidate Generation**: By selecting Top-5 from transcripts and Top-5 from slides before global sorting, neither modality is prematurely starved by density differences in embedding space.
2. **Global Cosine Competition**: Because dense cosine scores from `BAAI/bge-large-en-v1.5` are directly comparable across passages, the global sort ensures that the highest-scoring evidence blocks win top context slots.
3. **No Dynamic Reranking**: VectorRAG applies pure dense cosine ranking without cross-encoder reranking (e.g. `bge-reranker-large`), BM25 hybrid fusion, or query expansion.
