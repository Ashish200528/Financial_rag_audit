# 05. Retrieval Metric Formulation & Equivalence Audit — APSEZ FY24

## 1. Exact Mathematical Formulas Implemented

For a question $q$ with gold source evidence set $\mathcal{G}_q$ and retrieved source evidence set $\mathcal{R}_{q, K}$ ($K=5$):

$$\text{Precision@}K(q) = \frac{|\mathcal{R}_{q, K} \cap \mathcal{G}_q|}{|\mathcal{R}_{q, K}|}$$

$$\text{Recall@}K(q) = \frac{|\mathcal{R}_{q, K} \cap \mathcal{G}_q|}{|\mathcal{G}_q|}$$

$$\text{Hit Rate@}K(q) = \mathbb{I}\left(|\mathcal{R}_{q, K} \cap \mathcal{G}_q| \ge 1\right)$$

$$\text{MRR@}K(q) = \max_{r \in \mathcal{R}_{q, K} \cap \mathcal{G}_q} \frac{1}{\text{rank}(r)}$$

---

## 2. Recomputed Cross-Architecture Retrieval Summary ($N=115$)

| Architecture | Precision@5 | Recall@5 | Hit Rate@5 | MRR@5 |
| :--- | :---: | :---: | :---: | :---: |
| **Financial HyperGraphRAG** | 0.1243 | **0.1536** ($p=0.0032^*$) | **0.6957** | 0.4002 |
| **VectorRAG** | **0.2470** | 0.1051 | 0.6870 | **0.5075** |
| **Deterministic KG-RAG** | 0.1322 | 0.0395 | 0.3391 | 0.1530 |
| **LightRAG** | 0.1148 | 0.0583 | 0.4870 | 0.2743 |

### Methodological Finding:
- **VectorRAG** scores high on Precision@5 (0.2470) and MRR@5 (0.5075) because it retrieves atomic paragraphs matching the gold chunk definition.
- **Financial HyperGraphRAG** achieves the highest Recall@5 (0.1536) and Hit Rate@5 (0.6957) because each retrieved hyperedge unpacks multiple underlying source chunks and slides simultaneously.
