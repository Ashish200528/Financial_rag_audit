# 09. Cross-Modal Links vs. Dual-Source Retrieval Validation — APSEZ FY24

## 1. Reconciling "111 Links" vs. "85.22% Dual-Source"

This document resolves the definitions of the two distinct cross-modal metrics:

### A. Graph Topology Metric: 111 `SAME_FINANCIAL_FACT` Edges
- **Definition**: Exactly **111 cross-modal directed edges** exist in `financial_knowledge_graph.gpickle`, linking verbal transcript events to presentation slide events with BGE cosine similarity $\ge 0.65$.

### B. Retrieval Outcome Metric: 85.22% Source Recovery Rate
- **Definition**: The percentage of benchmark questions where KG-RAG successfully retrieved presentation slide evidence alongside or in addition to transcript evidence:
  $$\text{Slide Evidence Recovery Rate} = \frac{85 \text{ (Both)} + 13 \text{ (Slide Only)}}{115 \text{ (Total Questions)}} = \frac{98}{115} = \mathbf{85.217\% \approx 85.22\%}$$

---

## 2. Empirical Source Modality Breakdown ($N=115$)

| Modality Combination | Question Count | Percentage |
| :--- | :--- | :--- |
| **Dual-Source (Both Transcripts & Slides)** | **85 questions** | **73.91%** |
| **Slide Only** | **13 questions** | **11.30%** |
| **Transcript Only** | **4 questions** | **3.48%** |
| **Neither (Seed Failure / Disconnected)** | **13 questions** | **11.30%** |
| **Total** | **115 questions** | **100.0%** |

### Verified Statement:
- **FACT**: 111 explicit `SAME_FINANCIAL_FACT` edges connect transcript events to slide events in the graph.
- **FACT**: In 85.22% of questions (98/115), KG-RAG retrieved presentation slide evidence (with 73.91% retrieving both transcripts and slides simultaneously).
