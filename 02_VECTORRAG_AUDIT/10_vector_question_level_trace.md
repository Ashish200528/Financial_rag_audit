# 10. Question-Level Trace & Stratified Analysis — APSEZ FY24

## 1. Aggregate Question-Level Categorization ($N=115$)

- **Total Benchmark Questions**: 115
- **Category 1 (Partial Retrieval Success, $0 < \text{Recall} < 1.0$)**: **79 questions (68.7%)**
- **Category 2 (Complete Retrieval Failure, $\text{Recall} = 0.0$)**: **36 questions (31.3%)**
- **Category 3 (Complete Retrieval Success, $\text{Recall} = 1.0$)**: **0 questions (0.0%)**

---

## 2. Representative Question Trace Case Studies

### Case Study 1: High Relevance Dense Retrieval (`Q001`)
- **Question**: *"What were the primary drivers of the underlying operational EBITDA growth in fiscal year 2024, excluding forex impacts, across major business segments?"*
- **Gold Evidence Count**: 11 items (6 chunks + 5 slides across Q1–Q4).
- **Retrieved Chunks (Top-5)**:
  1. `ADANIPORTS_FY24_Q4_PPT_S051_C0000` (Score: 0.7095) [HIT]
  2. `ADANIPORTS_FY24_Q3_PPT_S026_C0000` (Score: 0.7065) [HIT]
  3. `ADANIPORTS_FY24_Q2_PPT_S024_C0000` (Score: 0.7020) [NON-HIT]
  4. `ADANIPORTS_FY24_Q1_PPT_S037_C0000` (Score: 0.7020) [NON-HIT]
  5. `ADANIPORTS_FY24_Q1_PPT_S024_C0000` (Score: 0.7018) [NON-HIT]
- **Metrics**: Precision@5 = 0.4000, Recall@5 = 0.0952, Hit Rate = 1.0, MRR = 1.0.
- **Layer 3**: Faithfulness = 0.90, Answer Relevancy = 0.8992, BERTScore F1 = 0.8665.
- **Diagnostic Finding**: VectorRAG retrieved Q4 and Q3 summary slides containing full-year operational EBITDA tables, enabling the LLM to generate an accurate answer despite Recall@5 being only 9.5%.

### Case Study 2: Multi-Quarter Temporal Dispersion Failure (`Q042`)
- **Question**: *"Trace the quarterly progression of Dhamra port LNG and LPG terminal operationalization milestones throughout FY24."*
- **Gold Evidence Count**: 18 items (8 transcript chunks + 10 slides across Q1, Q2, Q3, Q4).
- **Retrieved Chunks (Top-5)**: 5 chunks focused exclusively on Q4 LNG volume.
- **Metrics**: Precision@5 = 0.2000, Recall@5 = 0.0556, Hit Rate = 1.0.
- **Layer 2B Sufficiency**: `Insufficient`.
- **Diagnostic Finding**: Dense embedding matched only the most semantically intense quarter (Q4), completely missing Q1 and Q2 milestones, producing a temporally truncated answer.
