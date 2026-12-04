# 09. Semantic Metric Audit (BERTScore & BGE Cosine) — APSEZ FY24

## 1. Metric Implementations

- **BERTScore F1**: Computed using `microsoft/deberta-v3-large` token-level contextual embeddings with inverse document frequency (IDF) weighting.
- **BGE Cosine Similarity**: Sentence-level cosine similarity between generated answer and ground-truth answer embedded via `BAAI/bge-large-en-v1.5`.

---

## 2. Comparative Semantic Results ($N=115$)

| Architecture | BERTScore F1 | BGE Cosine Similarity |
| :--- | :---: | :---: |
| **Financial HyperGraphRAG** | **0.8862** | 0.8172 |
| **Deterministic KG-RAG** | 0.8816 | 0.8145 |
| **LightRAG** | 0.8614 | **0.8414** |
| **VectorRAG** | 0.8528 | 0.8113 |

---

## 3. Evaluation Limitations
- **Numerical Insensitivity**: BERTScore and BGE cosine measure semantic lexical alignment, meaning an answer stating `INR 15,864 Cr` and one stating `INR 14,864 Cr` receive near-identical semantic similarity scores (>0.92) despite a 1,000 Cr financial error.
- Layer 3 **Answer Correctness** (which explicitly evaluates numerical entity-fact tuples) remains the essential metric for financial accuracy.
