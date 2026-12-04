# 10 — Prioritized Fix Plan (Phase 12)

Ranked by impact on interpretation, not by effort. No rewrite is proposed; every P0 is a re-measurement, not a re-architecture.

## P0 — invalidates interpretation (must fix before any claim)

**P0‑1 — Unify the retrieval metric across all four systems.**
- *Problem:* HyperGraphRAG scores Precision/Recall/Hit/MRR over an untruncated ~14-unit set at K=10; others truncate to 5 (BUG‑1/2).
- *Evidence:* denominators 5/5/5/14.19; `run_stage7a` vs KG `calculate_universal_ir_metrics`.
- *Consequence:* the entire retrieval ranking (incl. "highest Recall@5") is not attributable.
- *Minimum fix:* run **one** IR function for all systems: canonicalize every retrieved and gold ID to a single chunk/slide namespace, dedup in rank order, truncate to a fixed K, score. Report at matched K.
- *Validation:* re-derive all four systems' P/R/HR/MRR at K∈{5,10,20}; confirm HyperGraphRAG's advantage shrinks/reverses as predicted (true Top‑5 hit ≈0.565).

**P0‑2 — Fix the K contradiction and label metrics honestly.**
- *Minimum fix:* pick one K, run every system at it, and label the column with the true K. Stop reporting HyperGraphRAG K=10 numbers as "@5."
- *Validation:* config == code == report for K.

**P0‑3 — Withdraw or replace RAGAS Answer Relevancy.**
- *Evidence:* 33–56% zero-scores from faithful abstention (M‑5, prior doc 08).
- *Minimum fix:* drop it from comparative tables; if a relevancy signal is needed, use a direct LLM "does this answer address the question?" judged separately from abstention.
- *Validation:* zero-inflation disappears; scores correlate with human judgment on a 20-question spot check.

**P0‑4 — Put KG‑RAG on the same generation-metric instrument as the others.**
- *Evidence:* KG uses LLM-judge (34 distinct correctness values) vs RAGAS ×3 (M‑3).
- *Minimum fix:* re-score KG‑RAG answers with the same RAGAS pipeline (same embeddings) used for the others; or re-score ALL four with the LLM-judge — but one instrument for all four.
- *Validation:* value-distribution granularity matches across systems.

## P1 — materially damages the experiment

**P1‑1 — Control the context budget** (or report it as a covariate). LightRAG 15k vs VectorRAG 657 tokens contaminates all generation metrics. *Fix:* cap/standardize context tokens across systems (e.g. equal token budget), or include budget as a regressor when comparing generation quality.

**P1‑2 — Standardize the generation prompt & output format.** One shared prompt, one output format, one `maxOutputTokens` (BUG‑5/6, DW‑5). Removes HyperGraphRAG's JSON/regex artifact and prompt-wording confound.

**P1‑3 — Standardize retrieval embedding where applicable.** VectorRAG/Hyper use BGE-large; LightRAG uses a 768‑d model; RAGAS uses bge-small for Hyper. Align embeddings for like-for-like retrieval and for RAGAS.

**P1‑4 — Add multiple-comparison correction + bootstrap CIs**, and test *all* reported metrics (`09`).

## P2 — significant implementation weakness

**P2‑1 — De-duplicate slide namespaces in hyperedge source_ids** (BUG‑4): collapse `S0dd_C0000` and `Page_dd` to one canonical slide key at recovery time.
**P2‑2 — Rebuild the cross-arch comparison artifact** with real ID normalization and recomputed metrics (BUG‑3), or delete it.
**P2‑3 — Ship the missing transforms/corpora** so the pipeline is reproducible end-to-end (M‑9); correct `MISSING_AND_AMBIGUOUS.md`.

## P3 — engineering improvement

**P3‑1 — Improve cross-modal linking recall** (only 111 links, 44 borderline) to reduce hyperedge fragmentation — this is the lever that would make the representation genuinely higher-order (DW‑1, H2/H3/H12).
**P3‑2 — Leaner query representation** for HyperGraphRAG (drop boilerplate section headers before embedding; DW‑6/H6).
**P3‑3 — Add trajectory/multi-quarter hyperedges** to address the 40% fragmentation failure mode.

## P4 — cosmetic

**P4‑1 — Reconcile documentation** (temp 0.0 vs 0.1; the two conflicting "authoritative" tables; the "79.69% higher-order" framing vs 96.8% singletons; LightRAG embedding-model disagreement between two audit docs).
