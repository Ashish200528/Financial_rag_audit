# 06. Graph Coverage vs. Traversal Horizon vs. Query Matching — APSEZ FY24

## Executive Summary
This document reports the empirical breakdown of retrieval success and failure modes across all 115 benchmark questions using the newly compiled [`kg_graph_coverage_statistics.json`](file:///d:/Internship/Paper%201/KG_AUDIT/FINAL_VALIDATION/RUNTIME_DATA/kg_graph_coverage_statistics.json).

---

## 1. Empirical Retrieval Funnel Across 115 Benchmark Questions

```
Total Benchmark Questions: 115
  │
  ├── Questions with Gold Events Present in Graph : 111 / 115 (96.52%)
  │     │
  │     ├── Reachable within 1-Hop Traversal Horizon  :  33 / 115 (28.70%) ──► [RETRIEVAL SUCCESS]
  │     │     └── Selected in Final Top-20 Context    :  33 / 33  (100.0%)
  │     │
  │     └── Outside 1-Hop Traversal Horizon           :  78 / 115 (67.83%) ──► [TRAVERSAL HORIZON FAILURE]
  │
  ├── Questions with Gold Events Missing from Graph:   4 / 115  (3.48%) ──► [GRAPH COVERAGE FAILURE]
  │
  └── Questions with Phase A Seed Matching Failure:  13 / 115 (11.30%) ──► [QUERY MATCHING FAILURE]
```

---

## 2. Quantitative Bottleneck Breakdown Table

| Stage / Potential Failure Mode | Affected Questions | Percentage ($N=115$) | Empirical Impact Classification |
| :--- | :--- | :--- | :--- |
| **Traversal Horizon Limitation (1-Hop)** | **78 questions** | **67.83%** | **DOMINANT RETRIEVAL BOTTLENECK**: Gold events exist in graph but lie 2+ hops away from seed nodes. |
| **Phase A Seed Matching Failure** | **13 questions** | **11.30%** | **SECONDARY BOTTLENECK**: Free-form query terms failed to match canonical node names. |
| **Graph Coverage Deficit (Missing Events)** | **4 questions** | **3.48%** | **NEGLIGIBLE**: 96.5% of questions have events representing gold sources in the graph. |
| **Candidate Ranking / Selection Failure** | **0 questions** | **0.00%** | **ZERO FAILURE**: When a gold event was in candidate set, it was selected 100% of the time. |
| **Evaluation Unit Mismatch** | **109 questions** | **94.78%** | **STRUCTURAL METRIC CONFOUNDER**: Scoring 5 events against 13.28 chunks caps Recall@5. |

---

## 3. Verdict on the "Dominant Risk"
- **FACT**: Graph coverage is **NOT** the dominant bottleneck (96.52% of questions have gold events in the graph).
- **FACT**: Ranking is **NOT** the bottleneck (0.0% ranking failures).
- **FACT**: **Traversal Horizon (67.83%)** is the primary operational bottleneck, caused by restricting deterministic traversal to a single hop from matched entity/metric seeds across multi-quarter queries.
