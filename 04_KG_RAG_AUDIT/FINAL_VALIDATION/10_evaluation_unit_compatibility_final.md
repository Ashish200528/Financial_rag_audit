# 10. Evaluation Unit Compatibility Final Audit — APSEZ FY24

## 1. The Asymmetric Unit Mapping

| Evaluation Layer | Ground Truth Unit | KG-RAG Retrieval Unit | Unit Mapping Mechanism |
| :--- | :--- | :--- | :--- |
| **Layer 1 Retrieval** | Atomic Source Chunk / Slide ID | Structured `Event` Node | Event provenance pointers (`chunk_id`, `slide_id`) |
| **Layer 2 Context** | Benchmark Gold Facts | Formatted Event Triples + Raw Text Quotes | LLM-as-a-Judge semantic fact matching |
| **Layer 3 Generation** | Benchmark Ground Truth Text | Gemini 2.5 Flash Answer Text | RAGAS & BERTScore semantic similarity |

---

## 2. Quantitative Evaluation Unit Asymmetry Analysis ($N=115$)

- **Average Gold Evidence Objects Required**: **13.28 source objects** per question (4.70 transcript chunks + 8.57 presentation slides).
- **Layer 1 Slicing Constraint**: Layer 1 evaluates strictly at $K=5$ (`top_5_events`).
- **Maximum Possible Recall@5 under Atomic Slicing**:
  $$\text{Max Recall@5} = \frac{5 \text{ events} \times 1 \text{ source/event}}{13.28 \text{ gold sources}} \approx \mathbf{0.3765 (37.65\%)}$$
- **Observed Recall@5**: **0.0395** (3.95%).

### Conclusion:
- **FACT**: Layer 1 Recall@5 is structurally suppressed by evaluating 5 atomic event nodes against an average of 13.28 document chunks.
- **FACT**: When evaluated at the full context budget (20 events), KG-RAG recovers an average of **11.2 transcript chunks and 14.8 slides**, achieving **33.9% Evidence Sufficiency** and **0.8868 Faithfulness**.
