# 05 — Evaluation Forensics (Phase 5)

Metric-by-metric: formula actually implemented, gold unit, retrieved unit, aggregation, evaluator, reproducibility, and comparability verdict. All aggregates below were independently recomputed from the raw per-question `evaluation_results_*.jsonl` and reproduce the official values **exactly** unless noted.

| Metric | Implemented formula | Gold unit | Retrieved unit (denominator) | Evaluator | Reproducible? | Cross-arch comparable? |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| **Precision@5** | `|R∩G|/|R|` | chunk+slide ids | Vec 5 · Light 5 · KG 5 · **Hyper ~14 (K=10, untruncated)** | none | YES (exact) | **NO** (BUG‑1/2; unequal denominator) |
| **Recall@5** | `|R∩G|/|G|` | chunk+slide ids | same as above | none | YES | **NO** (rises with retrieved-set size) |
| **Hit_Rate@5** | `1[|R∩G|≥1]` | chunk+slide ids | same | none | YES | **NO** (Hyper is Top‑10 hit; true Top‑5 ≈0.565 vs reported 0.696) |
| **MRR@5** | Vec/Light/KG: 1/rank of first gold *unit*; **Hyper: 1/rank of first gold-bearing *hyperedge* (of 10)** | chunk+slide / hyperedge | different rank spaces | none | YES | **NO** (different rank objects) |
| **Faithfulness** | RAGAS (Vec/Light/Hyper) / LLM‑judge (KG) | gold answer | context | Gemini 2.5 Flash | YES | **CONDITIONAL** (KG different engine; context budgets differ) |
| **Answer Relevancy** | RAGAS regen-question cosine (Vec/Light/Hyper) / LLM‑judge (KG) | question | answer | Gemini + embeddings (bge-small for Hyper) | YES | **NO** (0.00 on abstention; engine + embedding differ) |
| **Answer Correctness** | RAGAS (Vec/Light/Hyper) / LLM‑judge (KG) | gold answer | answer | Gemini | YES | **CONDITIONAL** (KG different engine) |
| **BERTScore F1** | DeBERTa-v3-large token F1 | gold answer | answer | deterministic | YES | **CONDITIONAL** (number-insensitive) |
| **BGE Cosine** | sentence cosine, bge-large | gold answer | answer | deterministic | YES | **CONDITIONAL** (number-insensitive) |
| **Retrieval latency** | wall-clock retrieval only | — | — | — | YES | YES |
| **Prompt tokens** | tokenizer count | — | — | — | YES | YES (but reflects budget disparity) |

## Key evaluation findings

**E‑1 [FACT].** Aggregation is faithful. All 4 systems × 11 metrics: official macro-averages == mean of raw per-question values (verified programmatically). The numbers are *real*; the problem is what they *mean*.

**E‑2 [BUG].** The IR metrics are the same *formula* over a **different `|R|`** per system (5/5/5/~14). See `02` BUG‑1/2. This is the master evaluation flaw.

**E‑3 [FACT].** "Hit_Rate@5" for HyperGraphRAG (0.6957) is a Top‑10 quantity. The project's own rank artifact: gold hyperedge inside true Top‑5 = **56.52 %**, inside Top‑10 = 66.96 %. Under an honest Top‑5, HyperGraphRAG hit rate ≈0.565 < VectorRAG 0.687. The headline "highest Hit_Rate@5" reverses.

**E‑4 [METHODOLOGICAL LIMITATION].** MRR is not comparable: HyperGraphRAG's rank is over 10 *hyperedges*; the others' rank is over *units*. A hyperedge at rank 1 that unpacks 6 units is not the same event as a unit at rank 1.

**E‑5 [METHODOLOGICAL LIMITATION].** Generation-metric engine split (RAGAS ×3, LLM‑judge ×1 for KG). KG's coarse value distribution (34 distinct correctness vs 115) confirms a different instrument. Do not rank faithfulness/correctness across the KG boundary.

**E‑6 [FACT, concurs with prior audit].** RAGAS Answer Relevancy = 0.00 in 33–56 % of cases, driven by faithful abstention, not irrelevance. This metric must be withdrawn or replaced. The prior audit's finding here is correct and well-evidenced.

**E‑7 [METHODOLOGICAL LIMITATION].** Semantic metrics (BERTScore/BGE) are number-insensitive: `15,864` vs `14,864` score >0.92 similar. For a numerical-financial task these are weak proxies; Answer Correctness (numeric-aware) is the metric that matters, and it shows **no significant differences** among Hyper/Vector/Light (see `09`).

**E‑8 [BUG].** The audit's `four_architecture_retrieval_comparison.jsonl` cannot serve as the "normalized" comparison (empty HyperGraphRAG units, non-joining IDs, copied metrics). See `02` BUG‑3.

**E‑9 [FACT].** Leakage: no gold-answer contamination of generation contexts or retrieval indexes (I concur with the prior leakage audit). The one un-audited leakage channel is **generator↔judge model identity** (M‑4).
