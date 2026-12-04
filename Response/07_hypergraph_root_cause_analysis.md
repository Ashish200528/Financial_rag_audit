# 07 — HyperGraphRAG Root-Cause Analysis (Phases 7–8)

## What was actually observed (verified official numbers, N=115)

HyperGraphRAG: Precision@5 **0.124**, Recall@5 **0.154** (highest), Hit_Rate@5 **0.696** (highest), MRR@5 **0.400**, Faithfulness **0.884**, Answer Relevancy **0.395** (lowest), Answer Correctness **0.492**, BERTScore **0.886** (highest), context noise **0.00**. So the two "weaknesses" people point at are **low precision** and **low answer relevancy**; the two "strengths" are **recall/hit-rate** and **faithfulness/BERTScore**.

## Root-cause chain (earliest causal stage first)

| Observed symptom | Earliest causal stage | Evidence | Competing explanation | Confidence | Severity |
| :-- | :-- | :-- | :-- | :-- | :-- |
| "Highest Recall@5 / Hit_Rate@5" | **EVALUATION** (metric, not retrieval) | BUG‑1/2: ~14-unit untruncated denominator at K=10; true Top‑5 hit ≈0.565 < VectorRAG 0.687 | genuinely better retrieval | **HIGH** | P0 |
| "Lowest precision" | **EVALUATION + RETRIEVAL granularity** | precision denom 14.19 vs 5; +double-namespace slide duplication (BUG‑4) | representation retrieves junk | **HIGH** | P0 |
| "Lowest Answer Relevancy" | **EVALUATION (metric) + GENERATION (prompt)** | RAGAS 0.00 on abstention (64/115); JSON/regex extraction (BUG‑6) | answers truly off-topic | **HIGH** (metric), MEDIUM (prompt) | P0/P1 |
| "Answer Correctness ties, not wins" | **REPRESENTATION (fragmentation)** | 96.8% singletons; 40% multi-quarter questions can't be assembled | generation weakness | **MEDIUM‑HIGH** | P1 |
| "33% of questions unreachable" | **DATA/REPRESENTATION** | rank artifact: 33% gold absent/>10; only 33 multimodal edges | query mismatch | **MEDIUM** | P1 |

**Interpretation.** The *measured* HyperGraphRAG "performance profile" is dominated by an **evaluation confounder** (unequal K/unit) at the top of the causal chain, sitting above a **real representation ceiling** (fragmentation) further down. Neither the "winner" narrative nor a "hypergraphs are bad" narrative is warranted. The earliest and largest cause of the *reported* numbers is the metric; the earliest cause of the *residual real* limitation (correctness ties, multi-quarter failures) is fragmentation of the representation.

---

## H1–H13 verdicts

**H1 — Higher-order representation is fundamentally inappropriate.** → **NOT SUPPORTED.** Nothing shows higher-order representation is wrong for financial QA; the current store barely instantiates it (DW‑1), so the hypothesis is untested, not refuted. The 33 genuine composite edges behave well (0% noisy drift, per prior audit doc 11).

**H2 — Representation valid but hyperedge construction flawed.** → **SUPPORTED.** 96.8% singletons; only 33/1,029 multimodal; construction depended on 111 Stage‑4 links (44 borderline). Construction under-binds. This is the strongest true representation finding.

**H3 — Hyperedges too fragmented.** → **STRONGLY SUPPORTED.** 996 singleton hyperedges; 40% of questions need ≥2 quarterly edges; multi-quarter facts are split across quarters. Fragmentation is the dominant *real* limitation.

**H4 — Hyperedges over-merged.** → **NOT SUPPORTED.** Only 33 composites; prior audit's coherence check finds 0% cross-topic collisions; the 0.70 threshold is conservative. Over-merging is not the problem (the opposite is).

**H5 — Hyperedge embeddings inadequate.** → **INSUFFICIENT EVIDENCE.** Embeddings are standard BGE-large of a serialized card; plausibly diluted by boilerplate (DW‑6), but not directly measured. Needs the ablation in `11`.

**H6 — Query representation does not align with hyperedges.** → **PARTIALLY SUPPORTED.** Prior audit's "dense semantic miss" on 29.6% (free-form phrasing vs specific asset names) + the boilerplate-heavy query string (DW‑6). Real but secondary; testable by query-representation ablation.

**H7 — Retrieval/ranking is the dominant bottleneck.** → **PARTIALLY SUPPORTED / CONFOUNDED.** 33% of gold is absent/rank>10 (a recall ceiling), but the *reported* ranking metrics are confounded (BUG‑1/2), so ranking quality is currently unmeasured on a fair basis.

**H8 — Top‑K too restrictive.** → **PARTIALLY SUPPORTED but MIS-STATED.** The system already runs K=10 (not 5). Going 5→10 recovers 12 questions (+10.4%). So budget helps, but the premise that it runs at 5 is false (BUG‑2); the honest statement is "K=10 already used; K=15–20 would recover a further tail."

**H9 — Context fusion incomplete.** → **NOT SUPPORTED.** Fusion delivers clean multi-source cards with 0.00 noise; fusion is a strength, not a bottleneck.

**H10 — Generation is the bottleneck.** → **NOT SUPPORTED (mostly).** Faithfulness 0.884 and BERTScore 0.886 are the highest; correctness ties the field. Minor generation-side artifacts (regex extraction, 2048-token cap) exist (BUG‑5/6) but do not make generation *the* bottleneck.

**H11 — Benchmark/evaluation mismatch creates apparent weakness.** → **STRONGLY SUPPORTED.** This is the leading cause of the *reported* profile: unequal-K/unit IR metrics (BUG‑1/2), RAGAS-relevancy abstention artifact (M‑5), and a 100%-multi-hop benchmark (M‑6). Most of HyperGraphRAG's apparent low-precision/low-relevancy is evaluation, not architecture.

**H12 — Upstream data quality limits the hypergraph.** → **SUPPORTED.** Only 111 cross-modal links (44 borderline) → 33 composites; 14.2% events drop numerics; 63.1% slides yield no events; flattened tables. The hypergraph could not be higher-order because the upstream linking gave it almost nothing to bind (feeds H2/H3).

**H13 — Experimental confounds prevent attribution to the representation.** → **STRONGLY SUPPORTED.** Unequal K, unequal retrieval unit, unequal context budget (23×), mixed metric engines, mixed embeddings. Attribution of any quality difference to "higher-order representation" is currently impossible.

### Synthesis
The verdict that best fits the evidence: **H11 + H13 explain the reported numbers; H2 + H3 + H12 explain the genuine residual limitation.** H1 (representation fundamentally wrong) and H4/H9/H10 (over-merge/fusion/generation) are not supported. The representation's real problem is that it is **under-built and fragmented**, and the study's real problem is that it **can't currently attribute anything to the representation**.
