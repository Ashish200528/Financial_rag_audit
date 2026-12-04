# 10. Benchmark Generation Audit — APSEZ FY24

## 1. Benchmark Construction Methodology
- **Generation Script**: `Data/ADANIPORTS/Synthetic QA Generator7.ipynb`.
- **Core Architecture**:
  1. **Smart Discovery**: Regex extraction + `gemini-2.5-flash` filtering identified 48 high-value business entities (`ADANIPORTS_Smart_Entities.txt`).
  2. **Stage 1 Multi-Quarter Findings**: `gemini-2.5-pro` clustered transcript and slide evidence by entity across all 4 quarters of FY24, synthesizing 130 multi-modal findings (`Stage1_Findings_Pool.jsonl`).
  3. **Unforced QA Synthesis & Validation**: `gemini-2.5-pro` synthesized complex questions and grounded answers. `gemini-2.5-flash` performed automated verification against the source context to ensure strict factual fidelity, filtering the pool down to **115 benchmark questions** (`ADANIPORTS_Final_Benchmark.jsonl` / `benchmark_metadata.jsonl`).

---

## 2. Empirical Benchmark Metrics (All 115 Questions)

| Benchmark Dimension | Count | Percentage |
| :--- | :--- | :--- |
| **Total Validated Questions** | **115** | **100.0%** |
| **Cross-Document Evidence Required (Transcript + PPT)** | **115** | **100.0%** |
| **Multi-Evidence Required (>1 Chunk / Slide)** | **115** | **100.0%** |
| **Single Evidence Questions (1 Chunk Only)** | **0** | **0.0%** |
| **Average Transcript Chunks per Question** | **4.70 chunks** | — |
| **Average Presentation Slides per Question** | **8.57 slides** | — |
| **Average Total Evidence Items per Question** | **13.28 items** | — |

---

## 3. Reasoning Categories & Answer Schemas Breakdown

### A. Reasoning Categories Distribution (Multi-label):
- **`Temporal Trend Analysis`**: 73 questions (63.5%)
- **`Evidence Aggregation`**: 65 questions (56.5%)
- **`Information Extraction`**: 43 questions (37.4%)
- **`Causal/Operational Reasoning`**: 25 questions (21.7%)
- **`Cross-Document Reasoning`**: 24 questions (20.9%)
- **`Arithmetic Calculation`**: 22 questions (19.1%)
- **`Cross-Entity Comparison`**: 17 questions (14.8%)
- **`Explicit Abstention`**: 1 question (0.9%)

### B. Answer Schema Distribution:
- **`Temporal Trend`**: 47 questions (40.9%)
- **`Multi-factor Explanation`**: 38 questions (33.0%)
- **`Single Fact`**: 17 questions (14.8%)
- **`Comparative`**: 11 questions (9.6%)
- **`Numerical Calculation`**: 1 question (0.9%)
- **`Abstention`**: 1 question (0.9%)

---

## 4. Benchmark Alignment & Compatibility with RAG Architectures

1. **Compatibility with Pure Vector RAG (Chunk-based)**:
   - **Poor to Moderate**. Because 100% of questions require aggregating an average of 13.28 distinct evidence items across 4 quarters and 2 modalities, top-$k$ chunk retrieval ($k \le 10$) experiences severe evidence truncation.
2. **Compatibility with Event-Centric Knowledge Graph RAG (KG-RAG)**:
   - **High**. Questions are organized around entities (`Mundra`, `Karaikal`, `Dhamra`) and temporal sequences, which map directly to Entity $\to$ Event $\to$ Metric subgraphs.
3. **Compatibility with HyperGraphRAG (Higher-Order Hyperedges)**:
   - **Extremely High**. Higher-order hyperedges naturally bundle multi-quarter and cross-modal evidence into coherent retrieval units, directly aligning with the benchmark's multi-evidence structure.
