# 07. Graph Construction & Retrieval Determinism Audit — APSEZ FY24

## 1. Audit of the "Deterministic" Claim

A central claim of this architecture is that **graph construction and graph traversal are 100% deterministic**.

### A. Graph Compilation (Offline):
- **Rule-Based Canonicalization**: Entity, metric, and time normalization rules follow deterministic string transformations (e.g. `strip()`, `lower()`, dictionary alias lookups).
- **Edge Compilation**: Connecting events to their extracted entities, metrics, and quarters requires zero probabilistic inference or neural models.
- **Cross-Modal Edge Inclusion**: Stage 4 cross-modal edges are added deterministically if their precomputed cosine similarity exceeds the fixed 0.65 threshold.
- **Verdict**: Graph construction is **100% deterministic and mathematically reproducible**.

### B. Graph Traversal & Retrieval (Online Phase B):
- **Traversal Logic**: Pure NetworkX graph operations (`G.neighbors()`, `G.in_edges()`, `G.out_edges()`).
- **Scoring Function**: Deterministic weighted formula based on exact set intersections:
  $$\text{Score}(e) = w_E \cdot |E(e) \cap \mathcal{Q}_E| + w_M \cdot |M(e) \cap \mathcal{Q}_M| + w_T \cdot |T(e) \cap \mathcal{Q}_T|$$
- **Tie Breaking**: Deterministic stable sorting by event ID.
- **Verdict**: Graph traversal and candidate ranking are **100% deterministic**.

### C. Where Probabilistic LLMs Are Used:
- **Phase A (Query Understanding)**: LLM (`gemini-2.5-flash`) extracts structured entities, metrics, and quarters from the raw user question.
- **Phase D (Answer Generation)**: LLM (`gemini-2.5-flash`) synthesizes the retrieved structured triples and source text into a final answer.
