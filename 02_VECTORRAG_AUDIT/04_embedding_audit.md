# 04. Embedding Model & Vector Space Audit — APSEZ FY24

## 1. Embedding Model Specifications

- **Model Identifier**: `BAAI/bge-large-en-v1.5`
- **Architecture**: BERT-large dense bi-encoder (24 layers, 16 attention heads, 335M parameters).
- **Vector Dimension**: Exactly **1,024 dimensions** ($\mathbb{R}^{1024}$).
- **Maximum Token Sequence Length**: 512 tokens (tokens beyond 512 are truncated by HuggingFace tokenizer).
- **Normalization**: Unit Euclidean length ($\|\mathbf{v}\|_2 = 1.0$), ensuring $\mathbf{u} \cdot \mathbf{v} = \cos(\mathbf{u}, \mathbf{v})$.

---

## 2. Query vs. Document Embedding Asymmetry Audit

A critical implementation detail in `BAAI/bge-large-en-v1.5` is the asymmetric query instruction requirement:

### A. Document Embedding (Passage Encoding):
- **Code**: `model.encode(texts, normalize_embeddings=True)`
- **Prefix**: **NONE**. Passages are encoded directly without instructional prefix.

### B. Query Embedding (Question Encoding):
- **Code**: `model.encode("Represent this sentence for searching relevant passages: " + query, normalize_embeddings=True)`
- **Prefix**: **`"Represent this sentence for searching relevant passages: "`**

### Audit Finding:
The codebase strictly and correctly adheres to the official BGE specification. The query prefix was applied across 100% of the 115 benchmark queries, and omitted across 100% of document embeddings.

---

## 3. Embedding File Integrity & Verification

| File Name | Record Count | Vector Dimension | Null Values | File Size |
| :--- | :--- | :--- | :--- | :--- |
| `ADANIPORTS_FY24_Transcript_Embeddings_Cleaned.jsonl` | **679** | **1,024** | **0** | 15,713,527 bytes |
| `ADANIPORTS_FY24_PPT_Embeddings.jsonl` | **295** | **1,024** | **0** | 6,797,766 bytes |
| `ADANIPORTS_FY24_Embeddings_Cleaned.jsonl` | **974** | **1,024** | **0** | 22,511,293 bytes |

- **Verification Result**: 100% of vectors have exactly 1,024 dimensions, zero NaN/null values, and zero corrupted floats.
