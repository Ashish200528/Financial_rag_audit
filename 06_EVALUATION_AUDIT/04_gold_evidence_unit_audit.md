# 04. Gold Evidence Representation & Unit Asymmetry Audit — APSEZ FY24

## 1. Gold Evidence Statistics ($N=115$)

| Gold Evidence Metric | Value |
| :--- | :---: |
| **Mean Gold Items per Question** | **13.28 items** |
| **Median Gold Items per Question** | **11.00 items** |
| **Minimum Gold Items per Question** | **4.00 items** |
| **Maximum Gold Items per Question** | **26.00 items** |
| **P95 Gold Items per Question** | **23.00 items** |

---

## 2. The Granularity Asymmetry Problem

The gold benchmark annotates evidence at the **atomic document chunk and presentation slide level** (e.g. `ADANIPORTS_Q1_CHUNK_0011`, `ADANIPORTS-ppt_Q1-Page_26`).

| Architecture | Retrieval Unit | Gold Unit | Granularity Relationship |
| :--- | :--- | :--- | :--- |
| **VectorRAG** | Atomic Document Chunk | Atomic Document Chunk | **1-to-1 Homogeneous** |
| **LightRAG** | Raw Document Chunk + Entities | Atomic Document Chunk | **1-to-1 Homogeneous + Graph Enrichment** |
| **Deterministic KG-RAG** | Triplet Event Node | Atomic Document Chunk | **Heterogeneous Mismatch (1 event points to 1 chunk + 1 slide)** |
| **Financial HyperGraphRAG** | Financial Hyperedge | Atomic Document Chunk | **Higher-Order Multi-Source Bundle (1 hyperedge points to 2–6 source items)** |

### Key Methodological Finding:
Because the benchmark requires an average of **13.28 atomic gold chunks per question**, any system evaluated at a fixed budget of $K=5$ atomic retrieval items (like VectorRAG) can achieve a mathematical maximum Recall@5 of only $\frac{5}{13.28} \approx \mathbf{0.3765}$.
