# 08. LightRAG Retrieval Logic & Budget Audit — APSEZ FY24

## 1. Multi-Stage Retrieval Engine (`mix` Mode)

LightRAG executes a 4-step hybrid retrieval process:

1. **LLM Query Decomposition**:
   - Decomposes the user query into high-level themes (`high_level_keywords`) and specific keywords (`low_level_keywords`).
2. **Vector Space Search (NanoVectorDB)**:
   - Encodes query and keywords with `text-embedding-004`.
   - Executes dense cosine similarity search over `vdb_entities.json`, `vdb_relationships.json`, and `vdb_chunks.json`.
3. **Graph Neighborhood Expansion (NetworkX)**:
   - Gathers the matched entity nodes from the top vector hits.
   - Traverses 1-hop outgoing and incoming edges to retrieve all first-order neighbor entities and relation descriptions.
4. **Context Deduplication & Assembly**:
   - Collects up to **15 raw text chunks** (mean **12.96 chunks** per query).
   - Bundles entity summaries, relationship descriptions, and full chunk texts into the final context block.

---

## 2. Mathematical Retrieval Limits & Budgets

- **Raw Chunk Budget**: Up to **15 chunks** ($\approx 15 \times 1,177 \approx 17,650$ tokens maximum).
- **Entity Budget**: Top matching entities + 1-hop neighbor subgraph.
- **Relationship Budget**: All active edges connecting the retrieved entity set.
- **Max Context Token Window**: Default LightRAG context window is configured up to **16,384 tokens**.
