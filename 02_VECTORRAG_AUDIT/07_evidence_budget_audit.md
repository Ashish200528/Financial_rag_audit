# 07. Evidence Budget & Top-K Retrieval Capacity Audit — APSEZ FY24

## 1. Top-K Parameter & Evidence Capacity

- **Evaluated Top-$K$**: Exactly **$K = 5$** chunks.
- **Maximum Evidence Units Reaching Generator**: Exactly **5 chunks**.
- **Post-Retrieval Context Expansion**: **NONE**. VectorRAG does not fetch surrounding chunks, linked slides, or related entities.

---

## 2. Evidence Budget vs. Benchmark Requirement Mismatch

The benchmark dataset requires comprehensive multi-quarter, cross-modal evidence synthesis:
- **Mean Gold Evidence Count**: **13.28 items/question** (Min = 4, Max = 26).
- **Proportion of Questions where Gold Evidence $> 5$**: **100.0% (115/115 questions)**.
- **Theoretical Maximum Recall@5**:
  $$\text{Max Recall@5} = \frac{5}{13.28} \approx 37.65\%$$

---

## 3. Empirical Recovery Rates

| Metric | Empirical Value | Theoretical Upper Bound ($K=5$) |
| :--- | :--- | :--- |
| **Recall@5** | **0.1051 (10.51%)** | 37.65% |
| **Precision@5** | **0.2470 (24.70%)** | 100.00% |
| **Hit Rate@5** | **0.6870 (68.70%)** | 100.00% |
| **MRR@5** | **0.5075** | 1.0000 |
| **100% Gold Evidence Recovered** | **0 / 115 (0.0%)** | 0.0% |
| **Partial Gold Evidence Recovered** | **79 / 115 (68.7%)** | 100.0% |
| **Zero Gold Evidence Recovered** | **36 / 115 (31.3%)** | 0.0% |

### Key Takeaway:
At $K=5$, **it is mathematically impossible for VectorRAG to achieve full evidence recovery on any question in the benchmark**, because every question requires at least 4 (and up to 26) evidence items across 4 quarters.
