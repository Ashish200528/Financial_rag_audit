# Relation Discovery / Candidate Analysis — APSEZ FY24 (deterministic, no LLM, no benchmark)

**Status: candidate analysis complete. STOPPING for your review of the normalization tables before anything is built.** No embeddings, no FAISS, no retrieval, no hypergraph modification. The frozen baseline is untouched. Benchmark questions/answers were never read. The Stage‑4 similarity threshold was never lowered (the only additional H1 rule is an *independent* exact metric+value+unit+quarter match).

All numbers below are reproducible from `candidate_analysis.py` over the three input files (SHA‑256s recorded in `relation_statistics.json`).

---

## Required report items (1–17)

**1. Atomic events analyzed:** 1,118 (592 transcript + 526 presentation). Observations generated: 1,880 (1,217 value‑bearing numerical facts + 663 metric‑only).

**2. Candidate count by relation type:**
| Type | Candidates | Notes |
| :-- | :-- | :-- |
| H1 SAME_FINANCIAL_FACT | 115 | 111 existing Stage‑4 links + 4 independent exact‑match |
| H2 TEMPORAL_TRAJECTORY | 240 groups ≥2 quarters (1,277 single‑quarter groups are not candidates) | |
| H3 ENTITY_DIMENSION_TRAJECTORY | 338 groups ≥2 quarters (2,319 single‑quarter groups) | |

**3. Accepted count:** H1 **16** (+1 exact‑match = 17), H2 **191**, H3 **272**.

**4. Rejected count:** H1 **98**, H2 **49** (≥2q groups failing a gate) + 1,277 single‑quarter, H3 **66** + 2,319 single‑quarter.

**5. Rejection reasons:**
- H1: `NO_SHARED_CANON_METRIC` 79, `NO_COMPATIBLE_ENTITY` 19. **(See the ambiguity section — most are semantic‑variant metric wording, not proven non‑facts.)**
- H2: `UNIT_CONFLICT` 28, `SAME_QUARTER_VALUE_CONTRADICTION` 21 (+ `INSUFFICIENT_QUARTER_SPAN` 1,277).
- H3: `UNIT_CONFLICT` 36, `SAME_QUARTER_VALUE_CONTRADICTION` 30 (+ `INSUFFICIENT_QUARTER_SPAN` 2,319).

**6. Candidate groups by metric (top, H2 accepted):** ebitda 11, ebitda margin 11, revenue 10, land bank 8, volume 8, cargo volume share 6, total volume 6, pat 5, coal volume 4, dry cargo volume 4, mmlp count 4, capex 3 … (full list in `relation_statistics.json`).

**7. Candidate groups by entity (top, H2 accepted):** apsez 35, `<none>` 27, the company 11, karaikal port 11, mundra port 9, gangavaram port 7, dhamra port 6, krishnapatnam port 5, company 5 … Generic/empty entity keys (`<none>`, "the company", "company") are a normalization concern — see below.

**8. Candidate groups by quarter span:** H2 → 2q:143, 3q:40, 4q:8. H3 → 2q:196, 3q:65, 4q:11.

**9. 2‑/3‑/4‑quarter trajectories (accepted):** H2 = 143 / 40 / 8; H3 = 196 / 65 / 11. **Full‑year (4‑quarter) trajectories objectively exist** (8 in H2, 11 in H3), which is the structure the fragmentation hypothesis needs.

**10. Cross‑modal candidates:** 111 Stage‑4 links + 4 independent exact‑match = 115.

**11. Accepted cross‑modal candidates:** 16 of the 111 Stage‑4 links + 1 of 4 exact‑match = **17**.

**12. False‑merge risk:** H2 mean false‑merge risk = **0.411** — 41% of trajectory members come from **multi‑entity events** where the metric→entity binding is ambiguous (a slide listing 7 entities and a value does not say which entity the value belongs to). 99/191 accepted H2 trajectories contain ≥1 such member. This is the single largest structural risk and is **normalization/attribution‑dependent**.

**13. Duplicate‑event risk:** 98 events appear in ≥2 H2 trajectories. This is *by design and safe* (an event asserting several metrics/entities legitimately participates in several trajectories; full provenance is retained per member), but it must be handled at build time so an event is not double‑counted as evidence.

**14. Missing‑data impact:** 453/1,118 events have **no numerical facts**; 220 have **no metric at all**; 223 have **no entity**; 143 value‑bearing observations have **null units**. So a large share of events cannot anchor a value‑bearing trajectory, and many trajectories are partly qualitative (e.g., the 4‑quarter `capex` example is entity‑less and mostly value‑less).

**15. Unit‑conflict count:** H2 = 28, H3 = 36 groups rejected for conflicting known units on the same metric+entity.

**16. 20 accepted examples:** in `50_accepted_examples.jsonl` (first 50). Representative: H1 `cargo volume @ apsez` (transcript↔ppt, same quarter, shared canon metric+entity); H2 4‑quarter `revenue @ apsez`; H3 `ebitda margin @ apsez / Financials` across Q1–Q4. Each carries member event IDs, canonical metric, entity/dimension, quarters, values, units, provenance, and the exact accept rule.

**17. 20 rejected examples:** in `50_rejected_examples.jsonl`. Representative H1 rejections (all high‑cosine Stage‑4 links): `cargo throughput` ↔ `dry cargo volume` (0.71); `cargo volume` ↔ `container/liquid cargo volume` (0.73–0.76); `bulk cargo transported` ↔ `bulk volume` (0.74); `monthly volume` ↔ `cargo volume` (0.72). Each carries candidate members, rejection reason, and the exact rule that rejected it.

---

## ⚠️ NORMALIZATION AMBIGUITY — I am stopping here for your review (as instructed)

The instruction was to stop if any normalization ambiguity is large enough to change the resulting relation structure. **Three are.** All three are recorded in the two review tables (`metric_alias_table.json`, `entity_normalization_table.json`).

1. **Metric semantic variants (drives H1, and H2/H3 granularity).** Under the conservative normalization actually applied (lowercase/trim/collapse/punct + conservative singularization + the single safe typo `ebidta→ebitda`; **no semantic merges**), only **16/111** Stage‑4 "same_financial_fact" links share a canonical metric+entity. The other 79 metric‑mismatches are things like `cargo throughput` vs `dry cargo volume` and `bulk cargo transported` vs `bulk volume` — plausibly the same underlying fact, but merging them is a **semantic judgment I will not make silently or with an LLM**. `metric_alias_table.json` lists every canonical metric, its raw variants and frequencies, and a `PROPOSED_tier2_semantic_groups_FOR_REVIEW_NOT_APPLIED` block. Approving/editing that block would move H1 from 16 toward ~100+ and would coarsen H2/H3 metric keys. **This is the dominant lever and needs your decision.**

2. **Entity attribution in multi‑entity events (drives H2/H3 false‑merge risk 0.41).** A slide often lists many entities and several values without binding value→entity. My conservative rule attributes an observation to *every* listed canonical entity and flags the resulting members. You need to choose the binding policy: (a) keep as‑is with the risk flag; (b) restrict trajectory membership to single‑entity events only (lowers risk, lowers coverage); (c) restrict to a company‑level entity (apsez) when present. `entity_normalization_table.json` lists every canonical entity, its raw variants and frequencies, and the company alias map.

3. **Generic/empty entity keys.** `<none>` (223 entity‑less events), "the company"/"company" form trajectories that are entity‑underspecified. Decide whether to drop, merge into `apsez`, or keep separate.

**None of this is optimized toward the benchmark** — the benchmark was never read. These are purely data‑supported structures and the choices above are about how conservatively to normalize, not about performance.

---

## What the data objectively supports (my read, for your decision)
- **H2/H3 multi‑quarter trajectories are real and buildable from existing data** — 191/272 accepted, including full‑year series — *independently* of the weak cross‑modal linking. This is the strongest evidence for the robust variant's core direction (fixing fragmentation).
- **H1 cross‑modal same‑fact is weakly grounded** as currently linked: only 16/111 links are objectively same‑metric+entity under conservative normalization; the rest are topical/semantic‑variant. This corroborates the audit's "upstream linking limits composites" finding and means H1 quality hinges on the approved metric alias table.
- **Attribution and missing‑value gaps** (41% multi‑entity members, 40% events value‑less) cap how clean the trajectories can be and must be handled explicitly at build time.

## My question before any next step
Please review `metric_alias_table.json` (esp. `PROPOSED_tier2_semantic_groups_FOR_REVIEW_NOT_APPLIED`) and `entity_normalization_table.json`, and tell me:
1. Which Tier‑2 metric semantic merges (if any) to approve — or keep conservative (no merges)?
2. Entity‑attribution policy for multi‑entity events (a/b/c above)?
3. Treatment of generic/empty entities (`<none>`, "the company")?

I will not build embeddings, FAISS, or any hypergraph, and will not re‑run discovery with changed rules, until you decide on the tables.
