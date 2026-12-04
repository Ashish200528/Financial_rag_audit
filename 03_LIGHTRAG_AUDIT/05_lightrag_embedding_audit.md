# 05. LightRAG Embedding Space Audit — APSEZ FY24

## 1. Embedding Model Specifications

- **Embedding Model Identifier**: Google Cloud Vertex AI `text-embedding-004`
- **Embedding Dimension**: Exactly **768 dimensions** ($\mathbb{R}^{768}$).
- **Vector Storage Backend**: `NanoVectorDB` (in-memory JSON vector storage with Cosine Similarity).

---

## 2. Partitioned Vector Spaces in LightRAG

LightRAG maintains **three separate vector databases**:

| Vector Database File | Indexed Objects | Record Count | Dimension | Description |
| :--- | :--- | :--- | :--- | :--- |
| `vdb_chunks.json` | 1,200-token raw text chunks | **174** | 768 | Encodes raw text content for passage retrieval |
| `vdb_entities.json` | Extracted entity names & descriptions | **3,468** | 768 | Encodes entity names and summarized definitions |
| `vdb_relationships.json` | Extracted relationship triples & descriptions | **6,146** | 768 | Encodes relation triples and interaction text |

---

## 3. Cross-Baseline Embedding Model Asymmetry

- **VectorRAG & Financial HyperGraphRAG**: `BAAI/bge-large-en-v1.5` (1,024 dimensions, HuggingFace PyTorch).
- **LightRAG**: Google Cloud Vertex AI `text-embedding-004` (768 dimensions).
- **Consequence**: Retrieval vector spaces across baselines are fundamentally different in dimensionality, semantic geometry, and pre-training representations.
