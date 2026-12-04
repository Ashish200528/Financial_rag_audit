# 06. Retrieval Unit Normalization & Granularity Distortion — APSEZ FY24

## 1. Source Objects Unpacked per Retrieval Unit

| Architecture | Nominal Retrieval Unit | Mean Source Objects Unpacked per Item ($K=1$) | Total Source Objects in Top-5 ($K=5$) |
| :--- | :--- | :---: | :---: |
| **VectorRAG** | Raw Document Chunk | **1.00** | **5.00** |
| **Deterministic KG-RAG** | Graph Event Triplet | **1.45** | **7.25** |
| **Financial HyperGraphRAG** | Financial Hyperedge | **1.86** | **9.30** |
| **LightRAG** | Document Chunk + Subgraph | **3.80** | **19.00** |

---

## 2. Asymmetry Analysis
- **VectorRAG** retrieves exactly 5 source objects under $K=5$, maximizing Precision@5 on atomic chunk evaluation (0.2470).
- **Financial HyperGraphRAG** retrieves 5 hyperedges that unpack into an average of 9.30 source objects, expanding coverage to achieve the highest Recall@5 (0.1536).
- **LightRAG** retrieves broad multi-chunk subgraphs (19.00 source items), resulting in lower precision (0.1148) due to large context expansion.
