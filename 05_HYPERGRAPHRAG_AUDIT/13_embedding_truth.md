# 13. Hyperedge Embedding Truth — APSEZ FY24

## 1. Embedding Text Template

The text fed into `BAAI/bge-large-en-v1.5` explicitly encodes:
- Canonical Event Name
- Unique Member Event Descriptions
- Business Entities
- Financial Metrics
- Reporting Timeframe
- Numerical Facts & Dimensions
- Source Chunk Pointers

---

## 2. Model & Index Specifications
- **Model**: `BAAI/bge-large-en-v1.5` (1024 dimensions).
- **Normalization**: Unit L2 normalization (`normalize_embeddings=True`).
- **FAISS Metric**: Inner Product (`IndexFlatIP`), equivalent to Cosine Similarity.
