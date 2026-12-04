# Robust HyperGraphRAG — Design Proposal (NO IMPLEMENTATION YET)

**Purpose.** A separate variant able to *express and retrieve* the higher-order financial structures the research hypothesis actually proposes — built so that the higher-order representation is the **only** manipulated variable, and everything else is held identical to the frozen baseline. This document is a design only. Nothing here is implemented. It ends with an explicit approval request and a list of items I need from you before writing any code.

**Frozen baseline is untouched.** All new work will live under `HYPERGRAPH_ROBUST/`. The baseline (`07_SOURCE_CODE/HYPERGRAPHRAG/...`, `08_DATA/Financial_Hyperedges.jsonl`, etc.) will not be modified or overwritten.

---

## 0. What I verified in the baseline code (grounding, not from audit summaries)

`run_stage6a_pipeline.py` builds hyperedges as follows:
1. Build an adjacency graph **only** from the 111 Stage‑4 cross‑modal links (`transcript_event_id ↔ ppt_event_id`).
2. Emit one "matched" hyperedge per connected component of that graph → **33 edges (122 events)**.
3. Emit **every remaining event as its own singleton** hyperedge (`transcript_only` / `ppt_only`) → **996 singletons**.

There is **no within-modality binding, no metric-keyed grouping, and no multi-quarter linking anywhere**. The higher-order structure is therefore entirely hostage to a sparse (111-link) cross-modal graph. This — not the hyperedge idea — is the mechanical cause of the 96.8% singleton rate (audit H2/H3/H12).

**Enrichment data available in each annotated event (verified):** reliable top-level `quarter` (Q1–Q4) and `year`; `semantic_annotation.financial_metrics` (free-text; 382/592 transcript, 408/526 ppt); `semantic_annotation.numerical_facts` = list of `{metric, value, unit}` (271/592, 394/526; ~18.4% have `unit:null`); `business_entities`; `canonical_event_name`; `chunk_id` / `slide_id` / `linked_slide_ids` / `source_lineage`. **Conclusion: multi-quarter trajectory and improved composite edges are constructible from existing data — no source file is missing for the representation change.**

---

## 1. Design principle (scientific integrity first)

The audit's core lesson was that confounds prevented attributing anything to the representation. The robust variant is therefore designed as a **clean A/B on representation**:

- **Manipulated variable:** Stage‑6A hyperedge *construction* only.
- **Held identical between baseline and robust:** embedding model (BGE‑large‑en‑v1.5), index type (FAISS IndexFlatIP), the frozen per-question query representations, retrieval K, context budget, generator, generation prompt, and the **Phase‑1 common fair evaluator**.
- **Both arms scored by the same fixed harness**, so bug/robustness fixes are *controls applied to both*, never a differentiator.
- **Additive, lossless representation:** higher-order edges are *added*; atomic events are *retained*, so recall cannot be structurally destroyed and over-merge cannot silently delete evidence.
- **No optimizing toward a desired result.** Success criterion is declared in advance (Section 4) and the baseline is re-run through the identical harness for the comparison.

---

## 2. The ten design questions

**Q1 — What should a hyperedge represent?**
A *higher-order financial assertion*: a set of atomic events that share a financial referent, bound along exactly one of a small, well-defined set of axes, with full provenance to every member. Three edge classes:
- **(a) Atomic event edge** — one event (retained; = today's singleton, but with fixed provenance/serialization). Guarantees no evidence loss.
- **(b) Cross-modal same-fact composite** — today's "matched" edge, with improved candidate generation (Section on Q6).
- **(c) Multi-quarter trajectory edge** — the new higher-order object: the same *canonical metric* for the same *entity/dimension* across ≥2 quarters (e.g. `CARGO_VOLUME @ APSEZ over {Q1,Q2,Q3,Q4}`), binding each quarter's event + value. This is the structure full-year / trend questions actually need (40% of the benchmark).

**Q2 — How should multi-quarter evidence be represented?**
As a trajectory edge keyed on `(canonical_metric, entity_or_dimension)` whose members are the per-quarter events, carrying an ordered `quarterly_values = [{quarter, value, unit, event_id, chunk_id/slide_id}]`. The edge's retrieval serialization names the metric, the entity, the full quarter span, and the ordered values, so a "full-year / trend" query embeds close to it. The atomic per-quarter events remain independently retrievable (class a).

**Q3 — How should transcript + presentation evidence be combined?**
Cross-modal binding stays *evidence-additive*: a composite (b) or trajectory (c) edge may contain both transcript chunks and presentation slides for the same referent, but every member keeps its own modality tag and provenance. No modality is collapsed into the other; combination happens at the edge level, and context reconstruction emits both modalities' raw text (as baseline does).

**Q4 — How should entities, metrics, values, units and time be preserved?**
- **Metric:** store both the raw metric string(s) and a **normalized canonical metric key** (controlled vocabulary + alias map + conservative fuzzy match; e.g. `cargo volume|cargo volumes|cargo throughput → CARGO_VOLUME`). Normalization is deterministic and auditable (no LLM), and drives trajectory keying and merge safety.
- **Value + unit:** preserved verbatim per member in `numerical_facts`; trajectory edges keep the per-quarter `{value, unit}`. `unit:null` is preserved as null (never guessed) and flagged.
- **Time:** use the reliable top-level `quarter`/`year` per event (not the sparse `time_periods`). Every member carries its quarter; trajectory edges carry the ordered quarter set.
- **Entity:** normalized entity key for keying, raw entities retained.

**Q5 — How should provenance be preserved?**
Every edge (all three classes) retains: `member_events`, per-member `chunk_id`/`slide_id`(canonical), `source_lineage`, per-member `{metric,value,unit,quarter}`. Expansion to the gold evidence namespace must be **lossless and 1:1** — asserted by a construction-time check that every member's evidence id canonicalizes (via the Phase‑1 canonicalizer) to a valid `(S/T,quarter,index)` key. This makes the robust store fully compatible with the validated Phase‑1 evaluator.

**Q6 — How should duplicate / false merges be prevented?**
A bind between events is allowed only if it passes **all** deterministic gates: (i) same normalized metric key; (ii) compatible entity/dimension; (iii) unit consistency (no binding of conflicting units for the same metric); (iv) for cross-modal composites, retain the ≥0.70 same-fact evidence but *also* require metric-key agreement (tightens the 44 borderline 0.70–0.73 links flagged in the audit); (v) a trajectory edge must span ≥2 *distinct* quarters. Every rejected/kept bind is logged with its reason. No LLM in the merge decision → deterministic, reproducible, no self-serving bias.

**Q7 — How should hyperedge cardinality be controlled?**
Explicit caps and floors: a trajectory edge binds at most one representative event per (metric, entity, quarter) — with a documented tie-break (highest numeric-fact completeness, then earliest source) — so cardinality ≤ number of quarters (≤4–8) rather than unbounded; composites capped at a max member count with overflow split; singletons always retained. Report the full cardinality distribution (member-event count, not attribute count) so the "higher-order %" claim is measured honestly this time (member events ≥2), unlike the baseline's attribute-count framing.

**Q8 — How should retrieval exploit higher-order structure?**
**Held identical to baseline in mechanism:** BGE‑large dense encode of the edge's `retrieval_text` → FAISS IndexFlatIP → top‑K. The *only* change is that the index now also contains trajectory/composite edges whose serialization makes one retrieved unit stand in for multi-quarter, multi-source evidence. (Optional, and explicitly **out of the minimum experiment**: a second hop that, on retrieving a trajectory edge, pulls its member atomic edges — deferred, because it would change the retrieval mechanism and confound the representation test.)

**Q9 — How should context be reconstructed?**
Same as baseline: expand retrieved edges → members → dedup to **canonical** chunk/slide ids (this also removes the baseline's double-namespace slide duplication, audit BUG‑4) → ordered evidence cards. Context token budget held to the baseline's regime so generation is not advantaged.

**Q10 — How should the generator receive the retrieved evidence?**
Through the **shared fixed harness** (identical for both arms): one shared generation prompt, `maxOutputTokens` set correctly (fixes BUG‑5), and robust structured-output parsing instead of the fragile regex (fixes BUG‑6). Because these are applied to *both* baseline and robust, they are controls, not the manipulation.

---

## 3. Change classification

**A. BUG FIX** (correctness; applied to the shared harness so both arms benefit equally)
- A1. `maxOutputTokens` 2048→4096 to match config (baseline BUG‑5).
- A2. Replace regex JSON answer extraction with a real JSON parser + fallback (baseline BUG‑6).
- A3. Canonical single-namespace slide ids in provenance / context dedup (baseline BUG‑4). *Note: the Phase‑1 evaluator already neutralizes this at scoring, so A3 is for context cleanliness, not for moving the metric.*

**B. ENGINEERING ROBUSTNESS FIX** (no semantic change; both arms)
- B1. Deterministic metric/entity normalization module (controlled vocab + alias table + conservative fuzzy), fully logged.
- B2. Construction-time assertions: lossless provenance, 1:1 canonicalization, no duplicate member across edges, cardinality caps respected.
- B3. Rerunnable, seeded, config-recorded construction with a full statistics/QA report.

**C. REPRESENTATION CHANGE** (the manipulated variable)
- C1. Retain atomic event edges (lossless base layer).
- C2. Add multi-quarter **trajectory edges** keyed on normalized `(metric, entity/dimension)`.
- C3. Tighten & extend **cross-modal composite** construction (metric-key-gated same-fact merge; improved candidate generation to lift the 111-link ceiling *only via deterministic metric/entity/quarter agreement*, not by lowering the similarity threshold blindly).
- C4. Honest higher-order cardinality by *member events* (not attributes).

**D. RETRIEVAL CHANGE**
- D0. **None in the minimum experiment** (same BGE + FAISS + K + frozen query frames). Listed explicitly so it is clear the retrieval mechanism is a control. (A member-expansion second hop is a *future, separate* variant, not part of this test.)

**E. EVALUATION CHANGE**
- E1. Use the **Phase‑1 common fair evaluator** for both arms (already built and validated). No new metric is invented for the robust arm.
- E2. Add pre-registered stratified reporting: multi-quarter (n=46) vs single-quarter (n=69) subsets, plus gold-evidence coverage and cardinality distribution. (This is reporting, not a metric change.)

---

## 4. Minimum change-set to test the higher-order hypothesis (isolating representation)

**Manipulate:** C1–C4 (Stage‑6A construction) + B1–B3 (deterministic support for C) only.
**Hold identical (controls):** BGE‑large embedding, FAISS IndexFlatIP, frozen per-question query representations (reuse the baseline's Gemini query frames — no re-run), retrieval K, context budget, generator, prompt, and the Phase‑1 evaluator. A1/A2/A3 are applied to the shared harness for *both* arms.

**Minimum viable first test = retrieval-only (no generation, no Vertex):**
1. Build robust hyperedges (C/B).
2. Embed robust edges with the **same** BGE‑large model; embed the **same** frozen query representations.
3. FAISS top‑K (same K as baseline) → expand → Phase‑1 fair evaluator.
4. Compare **robust vs baseline** (baseline re-run through the identical evaluator) on Recall@K, Hit_Rate@K, gold-evidence coverage, **stratified multi-quarter vs single-quarter**.

**Pre-registered success criterion (declared now, before building):** the higher-order representation is supported *iff* robust shows a **fair-metric** gain concentrated on the **multi-quarter stratum** (higher Recall@K / coverage at equal K) **without** degrading the single-quarter stratum — measured by the same evaluator that produced the Phase‑1 numbers. If the gain does not appear, that is a real (publishable) negative result and will be reported as such, not engineered away.

**Why retrieval-only first:** it tests the representation claim directly, needs only BGE embeddings (no Vertex/credentials), and avoids every generation-side confound. Generation quality (faithfulness/correctness under the unified evaluator) is a **separate, later** step requiring Vertex — proposed only after the retrieval test.

---

## 5. What is explicitly NOT changed (controls)
Embedding model & dimension; index type & similarity; query understanding / query representation (frozen, reused); retrieval K; context token budget; generator model & decoding params; generation prompt; the evaluator and its canonicalization; the benchmark and gold set. The baseline is re-scored through the identical evaluator for the comparison.

---

## 6. Dependencies & missing items I must flag before implementing
- **Embedding stack not present in this environment:** `sentence-transformers`, `faiss`, `torch` are **not installed** here and `BAAI/bge-large-en-v1.5` is **not cached**. Implementing the retrieval test requires installing them (pip) and downloading the model from HuggingFace (needs outbound network). **Decision needed:** (i) install + download in this cloud sandbox, or (ii) you run the embedding/retrieval step on your machine, or (iii) you provide the model weights. *No source-data file is missing — this is purely the runtime stack.*
- **Generation step (only if we proceed past retrieval-only):** requires Vertex/Gemini (or another judge/generator) credentials, which are **not available** here — same blocker flagged in Phase 3. Out of scope for the minimum test.
- Everything needed for **construction** (annotated events, cross-modal links, benchmark, Phase‑1 evaluator) is present and validated.

---

## 7. Risks and how the design avoids gaming the metric
- **Risk: trajectory edges trivially inflate recall by bundling more units.** Mitigation: the Phase‑1 evaluator truncates at equal K on a common unit and expands identically for both arms; a robust edge only helps if its *ranked* top‑K carries *more gold* than the baseline's — it cannot win merely by being bigger. Precision at equal K is reported alongside recall.
- **Risk: over-merge (false trajectories).** Mitigation: deterministic metric/entity/unit gates (Q6), ≥2-quarter floor, per-bind logging, and the single-quarter stratum acts as a guardrail (must not degrade).
- **Risk: metric normalization introduces bias.** Mitigation: the alias table is curated and shown to you for approval before use; fuzzy thresholds are conservative and logged; no LLM in construction.
- **Risk: representation change silently drags in a retrieval/generation change.** Mitigation: D0 (no retrieval change) and the shared fixed harness; a config-diff between arms will be produced to prove only construction differs.

---

## 8. Approval request — I will not write code until you answer

1. **Approve the overall design** (additive layered edges: atomic + composite + multi-quarter trajectory; deterministic construction; Phase‑1 evaluator; representation as the sole manipulated variable)?
2. **Approve the minimum retrieval-only first experiment** (Section 4), with the pre-registered success criterion, before any generation work?
3. **Embedding environment (Section 6):** install BGE stack + download the model in this sandbox, or run embedding on your machine, or supply weights?
4. **Metric normalization:** deterministic curated alias table + conservative fuzzy (my recommendation) — do you want to review/approve the alias table before it is used? (Alternative: pure exact-match, which under-binds; or LLM-assisted, which I recommend *against* for reproducibility.)
5. **Trajectory keying:** key on normalized `(metric, entity)` — or do you want `(metric, dimension)` or `(metric only, entity-agnostic)` as well/instead? (Affects how aggressively events bind.)
6. **Cardinality policy:** one representative event per (metric, entity, quarter) with the documented tie-break — approve, or prefer keeping all per-quarter duplicates as members?
7. **Scope confirmation:** retrieval-only now; generation comparison deferred to a separate, separately-approved step needing Vertex — agreed?

On your answers I will produce the detailed implementation plan (files, functions, configs, tests) for a final go/no-go, then implement strictly within `HYPERGRAPH_ROBUST/`.
