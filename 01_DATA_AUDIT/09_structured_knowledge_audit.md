# 09. Structured Knowledge Representation Audit — APSEZ FY24

## 1. Knowledge Graph (KG) Representation (Stage 5B)
- **Construction Script**: `Stage5B_Financial_Knowledge_Graph_Construction.ipynb` / NetworkX engine.
- **Node Breakdown (2,510 Total Nodes)**:
  - **`Event` Nodes**: 1,118 nodes (592 Transcript + 526 PPT events).
  - **`Entity` Nodes**: 761 distinct business entities (e.g. `Mundra Port`, `Adani Logistics`, `Karan Adani`).
  - **`Metric` Nodes**: 565 financial and operational metrics (e.g. `EBITDA Margin`, `Cargo Volume`, `Net Debt`).
  - **`Time` Nodes**: 66 temporal anchors (`FY24`, `Q1 FY24`, `H1 FY24`, `FY25 Guidance`).

- **Edge Breakdown (4,019 Total Edges)**:
  - **`INVOLVES`**: 1,901 edges (Event $\to$ Entity).
  - **`MEASURES`**: 1,476 edges (Event $\to$ Metric).
  - **`OCCURRED_IN`**: 531 edges (Event $\to$ Time).
  - **`SAME_FINANCIAL_FACT`**: 111 edges (Transcript Event $\leftrightarrow$ PPT Event at $\tau \ge 0.70$).

---

## 2. Financial Hyperedge Representation (Stage 6A & 6B)
- **Construction Engine**: `Stage6A_Financial_Hyperedge_Construction.ipynb` & `run_stage6a_pipeline.py`.
- **Indexing Engine**: `Stage6B_Financial_Hyperedge_Indexing.ipynb` & `run_stage6b_pipeline.py`.
- **Total Financial Hyperedges**: **1,029 hyperedges**.
- **Hyperedge Composition**:
  - **Matched Cross-Modal Hyperedges**: **33 hyperedges** (combining linked transcript and presentation events).
  - **Transcript-Only Hyperedges**: **539 hyperedges** (unlinked singleton transcript events).
  - **PPT-Only Hyperedges**: **457 hyperedges** (unlinked singleton presentation events).

- **Hyperedge Indexing & FAISS Vector Store**:
  - Embedding Engine: `BAAI/bge-large-en-v1.5` (1,024 dimensions, normalized).
  - Vector Index: `financial_hypergraph.index` using FAISS `IndexFlatIP`.
  - Vectors Indexed: Exactly **1,029 vectors**.
  - Serialization Format: Structured Markdown sections containing `Canonical Event`, `Description`, `Business Entities`, `Financial Metrics`, `Statement Type`, `Time Periods`, `Source Grounding`.

---

## 3. Structural Integrity Assessment
1. **Provenance Preservation**: Every hyperedge explicitly retains `chunk_ids`, `slide_ids`, and `source_lineage`.
2. **Graph Connectedness**: The 111 `SAME_FINANCIAL_FACT` cross-modal edges bridge transcript and presentation subgraphs, enabling multi-hop path traversal.
3. **Hyperedge Density**: Matched hyperedges reduce downstream retrieval fragmentation by bundling multi-modal evidence into atomic retrieval targets.
