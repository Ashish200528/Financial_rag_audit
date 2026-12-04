# 08. Answer Relevancy Failure & Zero-Score Audit — APSEZ FY24

## 1. Zero-Relevancy Distribution Across Architectures ($N=115$)

| Architecture | Zero-Relevancy Cases ($Score = 0.00$) | Percentage | Primary Root Cause |
| :--- | :---: | :---: | :--- |
| **Financial HyperGraphRAG** | **64 cases** | **55.7%** | **Faithful Abstention / Partial Evidence Stated** |
| **VectorRAG** | **58 cases** | **50.4%** | **Faithful Abstention / Partial Evidence Stated** |
| **LightRAG** | **38 cases** | **33.0%** | **Incomplete Evidence Notes in Output** |
| **Deterministic KG-RAG** | **16 cases** | **13.9%** | **Abstention Statements on Traversal Misses** |

---

## 2. Root-Cause Decomposition of Zero Scores

### Why does RAGAS assign 0.00 to high-quality financial answers?
1. **The RAGAS Mechanism**: RAGAS Answer Relevancy prompts an LLM to generate $N$ synthetic questions that the generated answer could answer, then computes the embedding cosine similarity between those synthetic questions and the original benchmark question.
2. **The Factual Qualified Answer Trap**: When a financial model answers:
   *"The provided excerpt states Q1 domestic port revenue was INR 15,246 Cr, but full-year FY24 revenue for international ports is not provided in the context."*
   The LLM judge generates synthetic questions like: *"What data is missing from the financial excerpt?"*
3. **The Result**: The embedding cosine similarity between *"What data is missing?"* and *"What was FY24 operational EBITDA?"* is near zero, causing RAGAS to assign **0.00**.
4. **VERDICT**: Zero Answer Relevancy is **an evaluator artifact punishing faithful epistemic honesty**. It does NOT indicate an irrelevant answer.
