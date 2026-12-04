# AUDIT_FINAL — Independent Technical & Methodological Audit
## APSEZ FY24 Financial RAG System (VectorRAG · LightRAG · Deterministic KG-RAG · Financial HyperGraphRAG)

**Auditor role:** Independent senior research engineer / ML systems auditor / methodological reviewer
**Scope:** First-pass, read-only forensic audit. **No repository file was modified.** All new material lives under `AUDIT_FINAL/`.
**Evidence base:** executed code, persisted artifacts consumed by code, raw runtime traces, raw results, configs/prompts, evaluation code — then the prior audit reports as navigation only. Where sources disagreed, the code + persisted artifact + raw per-question data were treated as authoritative over any summary document.

---

## How to read this package

| File | Phase(s) | Contents |
| :-- | :-- | :-- |
| `01_complete_system_map.md` | 1–3 | End-to-end dependency graph; per-stage IO/schema/model/params/provenance/failure modes; the four architectures reconstructed from source. |
| `02_confirmed_bugs.md` | 9 | Implementation defects verified in code, each FILE/BEHAVIOR/WHY/IMPACT/CONFIDENCE. |
| `03_design_weaknesses.md` | 3,8 | Architectural weaknesses that are choices, not bugs. |
| `04_methodological_issues.md` | 3–5 | Methodological limitations in how the study was run. |
| `05_evaluation_issues.md` | 5 | Metric-by-metric evaluation forensics. |
| `06_cross_architecture_fairness.md` | 6 | The control table; VALID / CONDITIONAL / NOT-VALID verdict per comparison. |
| `07_hypergraph_root_cause_analysis.md` | 7,8 | Root-cause chain for HyperGraphRAG; H1–H13 verdicts. |
| `08_authoritative_results.md` | 11 | One authoritative recomputed table, every number sourced. |
| `09_statistical_validity.md` | 10 | What is and isn't statistically defensible. |
| `10_prioritized_fix_plan.md` | 12 | P0–P4 ranked fixes with minimum fix + validation. |
| `11_controlled_experiment_plan.md` | 13 | Minimum experiments to disentangle the confounds. |
| `12_publication_readiness.md` | 14 | Critical publication assessment. |
| `13_final_research_diagnosis.md` | Final | The single answer to the final question. |

Every finding is tagged: **FACT · BUG · DESIGN WEAKNESS · METHODOLOGICAL LIMITATION · EXPERIMENTAL CONFOUNDER · HYPOTHESIS · UNKNOWN**.

---

## Executive summary (the five things that matter)

**1. The single most important finding — the retrieval metrics are not measured on a common unit, and this alone explains HyperGraphRAG's headline result.** [EXPERIMENTAL CONFOUNDER / BUG]
The four systems' `Precision@5 / Recall@5 / Hit_Rate@5` are computed with **different retrieved-set sizes**. VectorRAG, LightRAG and KG-RAG apply a true top‑5 truncation (precision denominator ≈ 5). HyperGraphRAG applies **none** — it retrieves **10** hyperedges (the code says `k=10 frozen depth`, not the `top_k=5` in the config), unpacks every member chunk/slide, and computes precision over the whole ~**14‑unit** expanded set. Verified per-question denominators: VectorRAG 4.95, LightRAG 5.00, KG‑RAG 4.85, **HyperGraphRAG 14.19** (range 3–28). Because recall rises and precision falls mechanically with set size, HyperGraphRAG's "highest Recall@5" and "highest Hit_Rate@5" are **artifacts of retrieving ~3× more units at a larger K**, not evidence that higher-order representation retrieves better. This is the true cause of the observed pattern.

**2. The label "@5" is false for HyperGraphRAG; its `Hit_Rate@5` = 0.6957 is really a Top‑10 number.** [FACT]
The project's own rank-distribution artifact shows a gold hyperedge is inside the *true* Top‑5 for only **56.5 %** of questions and inside Top‑10 for **66.96 %**. The reported "Hit_Rate@5" (0.6957) tracks the Top‑10 figure. Under an honest, equal Top‑5, HyperGraphRAG's hit rate is ≈0.565 — **below VectorRAG's 0.687**, reversing the headline.

**3. "Higher-order representation" is largely absent in the persisted hypergraph.** [FACT]
Directly from `Financial_Hyperedges.jsonl`: **996 of 1,029 hyperedges (96.8 %) contain exactly one member event.** Only 33 are multimodal, only 18 bind ≥3 events. The prior audit's "79.69 % bind ≥3 nodes" counts *semantic attributes of a single event* (entities+metrics+dimensions), not multi-fact binding — a very different claim. The hypergraph is, in practice, a near-flat event store with attribute annotations plus 33 genuine composite edges.

**4. Generation metrics are not computed the same way for all four systems.** [METHODOLOGICAL LIMITATION]
VectorRAG, LightRAG and HyperGraphRAG use RAGAS (faithfulness/relevancy/correctness); **KG‑RAG (`evaluation_version v2.0`) uses a single LLM‑as‑judge** returning holistic scores. Signature: KG‑RAG has 34 distinct answer-correctness values vs 115 for the RAGAS systems. HyperGraphRAG's RAGAS even uses a different embedding model (`bge-small`) for Answer Relevancy than the others. The prior audit's claim that "RAGAS configurations are comparable: YES" is not supported by the code.

**5. Two large, uncontrolled confounders sit on top of everything:** context budget (VectorRAG 657 vs LightRAG 15,038 prompt tokens — a **23×** spread) and a benchmark where **100 % of questions require multi-quarter, cross-modal evidence** (mean 13.28 gold units, zero single-fact questions). The benchmark is structurally biased toward high-recall multi-unit retrievers and against atomic vector retrieval. [EXPERIMENTAL CONFOUNDER]

**Net verdict.** The system is well-engineered and the *aggregate arithmetic is reproducible* (every official macro-average recomputes exactly from raw per-question data). But the **central comparative claim — "Financial HyperGraphRAG is the winner / higher-order representation retrieves better" — is not supported by the current evidence**, because the retrieval metric is confounded by unequal K and unequal retrieval-unit granularity. The correct current conclusion is narrower and still interesting: *a hyperedge store that returns denser, cleaner multi-source context earns higher recall-per-query and zero context noise, at the cost of precision and at a larger retrieval budget.* Turning "winner" into a defensible claim requires equalizing K and retrieval-unit granularity and re-running — see `11` and `13`.

Full "what's supported / what must be withdrawn" list is in `13_final_research_diagnosis.md`.
