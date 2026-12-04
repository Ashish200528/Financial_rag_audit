# 09 — Statistical Validity (Phase 10)

Basis: `12_recomputed_results.json` (paired t-test + Wilcoxon signed-rank + Cohen's d, N=115) plus my own reading of the per-question data.

## What was done well [FACT]
- **Paired design, N=115.** Correct: the same 115 questions run through every system, so paired tests are the right choice (not independent-samples).
- **Both parametric (paired t) and non-parametric (Wilcoxon)** reported, plus **Cohen's d** effect sizes. This is above the norm for this kind of project.
- Tests cover Precision@5, Recall@5, Faithfulness, Answer Correctness for all 6 pairwise comparisons.

## What is missing or wrong [METHODOLOGICAL LIMITATION]

**S‑1 — No multiple-comparison correction.** 6 pairs × 4 metrics = 24 tests reported, more if extended. No Bonferroni/Holm/FDR. Several p-values sit near 0.01–0.05 (e.g. Recall Hyper-vs-Vector p=0.0032, d=0.28) and would weaken under correction. Report family-wise or FDR-adjusted p-values.

**S‑2 — Confidence intervals absent.** No CIs on any macro-average or on the paired differences. With std often ≈ the mean (e.g. VectorRAG precision mean 0.247, std 0.230), CIs are essential and would show wide, overlapping intervals for most generation metrics.

**S‑3 — Half the reported metrics have no significance test.** Hit_Rate@5, MRR@5, Answer Relevancy, BERTScore, BGE cosine, latency, tokens — all ranked in the final tables, none tested. "HyperGraphRAG highest Hit_Rate@5" carries no p-value.

**S‑4 — The one "significant" retrieval win is on a confounded metric.** Recall@5 Hyper > all (p<0.01, d up to 0.72 vs KG) is arithmetically valid but the metric itself is confounded (BUG‑1/2). A significant test on an invalid estimator does not yield a valid causal claim. This is the most important statistical caveat.

**S‑5 — Normality not checked for paired t.** Precision/recall per-question are heavily zero-inflated and bounded [0,1] (recall median 0.0 for LightRAG/KG). Paired t assumptions are shaky; the Wilcoxon (also reported) is the more trustworthy of the two here, and the two sometimes diverge (e.g. KG-vs-Light recall: t p=0.054 ns, Wilcoxon p=0.038 sig).

**S‑6 — Missing-value handling undocumented.** RAGAS returns None on some questions (seen in LightRAG code `"faithfulness": None`). How these enter the macro-average (dropped? zero-filled?) is not stated; zero-filling would bias means downward and inflate variance.

## What is statistically defensible right now
- **Latency** differences (KG‑RAG fastest) — clean, large, would survive testing.
- **Context-budget** differences — descriptive, not inferential.
- **Answer Correctness: no significant difference** among Hyper/Vector/Light (p all >0.05) — a *null* result that IS defensible and important: the generation-quality field is effectively tied.
- **Recall@5 ordering** as *arithmetic* — but not as a causal claim about representation.

## Verdict
The statistical *machinery* is sound (paired, dual tests, effect sizes); the statistical *inference* is over-claimed because (a) it decorates a confounded metric, (b) omits correction/CIs, and (c) tests only 4 of ~11 reported metrics. After fixing the metrics (`10`), re-run with Holm correction and bootstrap CIs on all reported metrics.
