# 12. Root-Cause Analysis of VectorRAG Results — APSEZ FY24

## 1. The 10.51% Recall@5 & 29.6% Sufficiency Bottleneck
- **Root Cause**: The benchmark inherently demands multi-quarter trajectory synthesis (mean 13.28 evidence objects across Q1–Q4). Top-5 vector search retrieves at most 5 chunks. Because embeddings match dense keyword clusters in 1 or 2 quarters, the remaining 2 quarters are omitted, capping Recall at 10.51% and Evidence Sufficiency at 29.6%.

---

## 2. The 0.4292 Answer Relevancy Score & The 58 Zero-Score Phenomenon
- **Observation**: 58 out of 115 questions (50.4%) received an `Answer Relevancy = 0.0` score from RAGAS.
- **Forensic Diagnosis (`ADANIPORTS_Layer3_Audit_Zeros_Analysis.jsonl`)**:
  - When retrieved evidence is incomplete, Gemini 2.5 Flash strictly follows Rule 4/5 of its system prompt: *"explicitly state that the provided evidence does not contain the answer"*.
  - Standard RAGAS Answer Relevancy measures cosine similarity between generated reverse-questions and the original query. When the model outputs an abstention/partial statement (e.g. *"The provided context does not contain Capex figures for Q2"*), RAGAS generates generic questions that have low embedding similarity with the query, assigning a score of `0.0`.
  - **Audit Verdict**: The 0.0 relevancy score is an artifact of the evaluation metric penalizing conservative, unhallucinated abstentions.

---

## 3. High Faithfulness (0.8532) and High BERTScore (0.8528)
- **Explanation**: When evidence is available, Gemini 2.5 Flash preserves exact numbers, quotes segment names accurately, and maintains high semantic fidelity to the ground truth, explaining why BERTScore F1 remains high (0.8528) despite low retrieval coverage.
