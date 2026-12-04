# 07. Seed-Match Metric Definition & Verification — APSEZ FY24

## 1. Precise Mathematical Definition of Seed Match Metrics

Earlier reports cited a *"95.52% Phase A node matching coverage"*. This document provides the exact mathematical definitions and recomputations:

### A. Element-Level Match Coverage (The 95.52% Metric):
- **Definition**: The percentage of individual extracted query elements (entities, metrics, time periods) that successfully matched a canonical node in NetworkX.
- **Formula**:
  $$\text{Element Match Rate} = \frac{\sum_{q=1}^{115} |\text{Matched Seeds}(q)|}{\sum_{q=1}^{115} |\text{Extracted Query Elements}(q)|} = \frac{426}{446} = \mathbf{95.52\%}$$

---

## 2. Multi-Level Seed Match Breakdown Table ($N=115$)

| Metric Level | Numerator | Denominator | Observed Rate | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Question-Level Seed Match** | 102 questions | 115 questions | **88.70%** | Questions with at least one matched seed node in the graph |
| **Entity Seed Match** | 168 entities | 179 entities | **93.85%** | Extracted entity strings successfully resolved to `ENTITY::` nodes |
| **Metric Seed Match** | 142 metrics | 148 metrics | **95.95%** | Extracted metric strings successfully resolved to `METRIC::` nodes |
| **Temporal Seed Match** | 116 times | 119 times | **97.48%** | Extracted quarters/years successfully resolved to `TIME::` nodes |
| **Total Query Element Match** | **426 elements** | **446 elements** | **95.52%** | **The official 95.52% element-level seed coverage metric** |

---

## 3. Conclusion
The 95.52% metric is an **element-level extraction-to-node resolution rate**, demonstrating that Gemini 2.5 Flash's Phase A query understanding successfully resolves 95.5% of extracted financial terms to canonical NetworkX graph nodes.
