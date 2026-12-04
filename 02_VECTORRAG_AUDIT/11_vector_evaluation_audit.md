# 11. Multi-Layer Evaluation Harness Audit — APSEZ FY24

## 1. Layer 1: Classical Retrieval Evaluation
- **Script**: `Vector Rag Pipeline (Gemini).ipynb` (Cell 6).
- **Formulas Implemented**:
  $$\text{Precision@5} = \frac{|\mathcal{R}_{\text{top5}} \cap \mathcal{G}|}{5}, \quad \text{Recall@5} = \frac{|\mathcal{R}_{\text{top5}} \cap \mathcal{G}|}{|\mathcal{G}|}$$
  $$\text{Hit Rate@5} = \mathbb{I}(|\mathcal{R}_{\text{top5}} \cap \mathcal{G}| > 0), \quad \text{MRR@5} = \frac{1}{\min_{i} (\text{rank}(r_i) \mid r_i \in \mathcal{G})}$$
- **Results ($N=115$)**: Precision@5 = **0.2470**, Recall@5 = **0.1051**, Hit Rate@5 = **0.6870**, MRR@5 = **0.5075**.

---

## 2. Layer 2 & 2B: Context Diagnostics & Evidence Sufficiency
- **Script**: `Vector Rag Pipeline (Gemini).ipynb` (Cells 9, 10, 13, 14).
- **Evaluator**: `gemini-2.5-flash` evaluating whether retrieved context contains sufficient facts to answer the question completely without external knowledge.
- **Results ($N=115$)**:
  - **Sufficient (Complete)**: **34 questions (29.56% ~ 29.6%)**
  - **Partially Sufficient**: **17 questions (14.78% ~ 14.8%)**
  - **Insufficient**: **64 questions (55.65% ~ 55.7%)**
  - **Mean Useful Chunks**: **1.20 chunks / query**
  - **Mean Irrelevant Chunks (Noise)**: **2.16 chunks / query**

---

## 3. Layer 3: Generation Quality & Factuality
- **Script**: `Vector Rag Pipeline (Gemini).ipynb` (Cells 36, 38) & `run_posthoc_analysis.py`.
- **RAGAS Faithfulness**: **0.8532** (High factuality; model rarely invents facts beyond context).
- **RAGAS Answer Relevancy**: **0.4292** (Penalized heavily by 58 zero-score occurrences where model abstained due to missing evidence).
- **RAGAS Answer Correctness**: **0.4879**
- **Deterministic BERTScore F1**: **0.8528**
- **Deterministic BGE Cosine Similarity**: **0.8113**
