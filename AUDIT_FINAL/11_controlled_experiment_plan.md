# 11 — Controlled Experiment Plan (Phase 13)

The minimum set of experiments to disentangle the five confounds the audit surfaced. Each is a re-measurement on existing artifacts where possible (cheap), not a re-architecture.

---

## EXP‑1 — Common-unit, common-K retrieval re-evaluation → data issue vs architecture issue
- **Hypothesis:** HyperGraphRAG's recall/hit-rate advantage is a metric artifact of unequal K/unit, not better retrieval.
- **Independent variable:** the IR metric (unified vs current per-arch).
- **Controls:** same gold, same canonical ID namespace, same K, same top-k truncation for all four.
- **Method:** one IR function; report P/R/HR/MRR at K∈{5,10,20}.
- **Expected if true (artifact):** at equal K on a common unit, HyperGraphRAG's recall/hit-rate advantage shrinks or reverses (predicted true-Top‑5 hit ≈0.565 < VectorRAG 0.687).
- **Expected if false (real):** HyperGraphRAG retains an advantage at equal K/unit.
- **Metric:** P/R/HR/MRR deltas vs current. **Interpretation:** the sign of the change decides "metric artifact" vs "real retrieval gain."

## EXP‑2 — Fragmentation ablation → representation issue vs retrieval issue
- **Hypothesis:** the residual limitation is representation fragmentation (H2/H3), not ranking.
- **Independent variable:** hyperedge granularity — current (996 singletons) vs an enriched build with multi-quarter/trajectory hyperedges and higher-recall cross-modal linking (lower threshold or better candidate generation).
- **Controls:** same retriever, K, generator, metric.
- **Expected if true:** recall on the 46 multi-quarter questions rises materially; overall correctness rises.
- **Expected if false:** no change → the problem is ranking/query, not fragmentation.
- **Metric:** recall & correctness on the multi-quarter subset (n=46) vs single-quarter (n=69).

## EXP‑3 — Ranking vs query-representation → retrieval issue vs ranking issue
- **Hypothesis:** dense misses (33% absent/>10) stem from query-representation dilution (H6/DW‑6), not the index.
- **Independent variable:** query representation — full serialized frame vs lean (question + extracted metrics/entities only) vs raw question.
- **Controls:** same index, K, generator.
- **Expected if true:** lean query lifts Top‑5/Top‑10 gold-hyperedge reachability above the current 56.5%/67%.
- **Metric:** rank-of-first-relevant distribution; recall@K.

## EXP‑4 — Context-budget control → retrieval issue vs context issue
- **Hypothesis:** generation-quality differences track context budget, not retrieval architecture.
- **Independent variable:** context token budget — cap all systems to an equal budget (e.g. 2,000 tokens) vs native budgets.
- **Controls:** same generator, prompt, metric.
- **Expected if true:** LightRAG's correctness/relevancy advantage collapses toward the others under an equal budget; HyperGraphRAG's faithfulness/BERTScore lead persists (it already uses a modest budget).
- **Metric:** faithfulness, correctness, BERTScore per system at equal budget.

## EXP‑5 — Metric-engine & prompt control → representation issue vs evaluation mismatch
- **Hypothesis:** cross-system generation rankings are an evaluation-mismatch artifact (mixed RAGAS/LLM-judge, mixed embeddings, abstention-punishing relevancy).
- **Independent variable:** the evaluation instrument — current mixed vs one unified instrument (single judge model *different from the generator*, single embedding, abstention-aware relevancy) applied to all four.
- **Controls:** same answers, same gold.
- **Expected if true:** KG‑RAG's "highest faithfulness" and the relevancy ordering change materially; correctness ties persist.
- **Metric:** re-scored faithfulness/relevancy/correctness; agreement with a 20–30 question human gold on a spot-check.

## EXP‑6 (supporting) — Benchmark-stratification sensitivity → benchmark bias
- **Hypothesis:** results depend on the 100%-multi-hop benchmark design (M‑6).
- **Method:** add/curate a single-fact subset and re-run; compare rankings on single-fact vs multi-hop strata (the matrix already has `reasoning_categories`/`primary_category`).
- **Expected if true:** VectorRAG's precision advantage grows and HyperGraphRAG's recall advantage shrinks on single-fact questions.

### Execution order & dependency
EXP‑1 and EXP‑5 are prerequisites (they fix measurement) → then EXP‑4 (budget) → then EXP‑2/EXP‑3 (representation vs query) → EXP‑6 for external validity. EXP‑1, ‑4, ‑5, ‑6 reuse existing answers/traces (days of work). EXP‑2, ‑3 require re-running retrieval/build (more).
