# Semantic Discovery — Design (Phase A)

**Scope of this document:** design + controls for moving from the deterministic candidate analysis to a Gemini‑assisted, deterministically‑guarded, validated higher‑order relation set, feeding **HG‑1** construction. **No Gemini calls are made in Phase A.** Engineering specifics (exact prompt, schema, interfaces, file plan) are in `IMPLEMENTATION_PLAN.md`. The frozen baseline (HG‑0) and all original artifacts remain untouched; everything lives under `HYPERGRAPH_ROBUST/`.

## 1. Pipeline (unchanged from your architecture)
```
deterministic candidate generation (DONE: candidate_analysis/)
        ↓
Gemini semantic validation      (Mode 1 direct for pilot, Mode 2 batch for full)
        ↓
deterministic structural post‑validation
        ↓
FINAL = ACCEPT iff (Gemini ACCEPT) AND (deterministic PASS); else REJECT
   UNCERTAIN → uncertain_candidates.jsonl (never auto‑accepted)
        ↓
additive hyperedge construction (HG‑1)
```
Gemini **judges semantic compatibility only**; it never mutates the graph, invents entities/metrics/values/units, maps generic entities to APSEZ, or sees the benchmark/gold/eval.

## 2. Experimental framing (controls preserved)
- **HG‑0** frozen baseline. **HG‑1 = HG‑0 atomic events + baseline structures + validated H2 temporal‑trajectory hyperedges (additive).** **HG‑2 (later) = HG‑1 + validated H1 cross‑modal composites.** HG‑1 and HG‑2 are **not** combined initially.
- **First scientific question: HG‑0 vs HG‑1 — does genuine multi‑quarter higher‑order representation improve retrieval?** Therefore the first semantic‑discovery workload is **H2 only**. H1 (→HG‑2) and the stricter H3 are prepared with the same interface but run/used afterward.
- HG‑1 will be evaluated with the **identical Phase‑1 fair common‑K evaluator**, same BGE embedding, same FAISS, same K, same frozen query representations, same generation harness — representation is the only manipulated variable. Nothing in this design alters those controls.

## 3. Candidate populations (from existing artifacts, no re‑discovery)
| Type | Candidates for semantic validation | Feeds |
| :-- | :--: | :-- |
| H2 TEMPORAL_TRAJECTORY | **191** (deterministically accepted ≥2‑quarter groups) | **HG‑1** |
| H3 ENTITY_DIMENSION_TRAJECTORY | 272 | QA / stricter variant |
| H1 SAME_FINANCIAL_FACT | 115 (17 det‑accepted + 98 det‑rejected‑for‑metric/entity; Gemini adjudicates the semantic‑variant ones) | HG‑2 (later) |

Member cardinality: H2/H3 mean 2.76, median 2, max 9; H1 exactly 2. Each **candidate group = one Gemini request** (the group is judged as a whole).

## 4. Two design decisions I need you to confirm (they change relation membership → I stop and ask, per your rules 1 & 9)

**D‑1 — HG‑1 build unit: H2 (metric+entity) vs H3 (metric+entity+dimension).**
H3 *splits* an H2 trajectory by business dimension → **more** fragmentation, the opposite of the de‑fragmentation goal. Recommendation: **HG‑1 uses H2 trajectories** (dimension retained as metadata); H3 kept for QA/ablation. Confirm, or tell me to build HG‑1 from H3.

**D‑2 — candidate breadth: conservative‑only vs Tier‑2‑broadened.**
H2 candidates were generated on the **conservative** canonical metric (Tier‑0+Tier‑1, no semantic merges). So Gemini can only *prune* the 191 existing candidates — it cannot *recover* trajectories the conservative rule missed (e.g., `cargo throughput`↔`dry cargo volume` never grouped, so no candidate exists to validate). Options:
- **(a) Conservative (recommended for the first experiment):** validate the 191 as‑is; Gemini prunes false merges. Under‑claims rather than over‑merges. No alias‑table change.
- **(b) Tier‑2‑broadened:** additionally generate looser candidates from the `PROPOSED_tier2_semantic_groups` in `metric_alias_table.json`, then let Gemini confirm. Captures more real trajectories but **requires your approval of the Tier‑2 groups** and a new, versioned candidate‑generation pass.
Recommendation: **(a) now**, **(b) as a documented follow‑up** if you approve Tier‑2. This is the normalization‑ambiguity checkpoint from the candidate stage — resolved conservatively unless you direct otherwise.

## 5. Gemini decision semantics (the 9 sub‑judgments → one decision)
For each candidate Gemini returns booleans/enums for: (1) same underlying financial concept, (2) same entity, (3) semantically equivalent metric, (4) differences merely linguistic, (5) numerical values compatible, (6) unit compatibility, (7) temporal coherence, (8) unsupported‑relationship risk, and (9) overall **ACCEPT / REJECT / UNCERTAIN** + confidence + reasoning + optional `flagged_non_member_event_ids` (advisory only). Exact schema in `IMPLEMENTATION_PLAN.md §4`.

## 6. Deterministic post‑validation (an ACCEPT is not sufficient)
After a Gemini ACCEPT, re‑run deterministic checks: same fiscal year (all FY24); valid quarters (≥2 distinct for trajectories; same quarter for H1 cross‑modal); compatible entity/dimension; compatible metric key; compatible units (no conflicting known units); no contradictory same‑quarter identity; no duplicate member; valid provenance; relation‑specific structural constraints. **Any failure → FINAL=REJECT.** Gemini decision and deterministic decision are stored **separately**. For the first, conservative experiment, a group with any `flagged_non_member_event_ids` is **rejected whole** (pruning is a documented v2 option, not used now).

## 7. Uncertainty policy
UNCERTAIN is never auto‑accepted → `uncertain_candidates.jsonl`. HG‑1 uses **only** (Gemini ACCEPT ∧ deterministic PASS).

## 8. Provenance (recorded per candidate and per resulting hyperedge)
hyperedge_id · relation_type · member_event_ids · source chunk_ids · source slide_ids · modality · fiscal_year · quarters · metric (raw+canonical) · entity (raw+canonical) · dimension · numerical_facts · gemini_decision · gemini_confidence · gemini_batch_id (if batch) · prompt_hash · candidate_generation_version · normalization_version · construction_version · input_data_sha256. Every hyperedge traces to source evidence.

## 9. Versioning & hashing
`NORMALIZATION_VERSION = v1_conservative_tier0_tier1`; `CANDIDATE_GEN_VERSION = v1` (SHA of `candidate_analysis.py`); `PROMPT_HASH` = SHA‑256 of the frozen prompt template; `SCHEMA_HASH` = SHA‑256 of the response schema; `INPUT_DATA_SHA256` = {transcript, ppt, links} hashes already recorded in `candidate_analysis/relation_statistics.json`; `CONSTRUCTION_VERSION = HG1_v1`. All recorded in `semantic_discovery/config.json` and stamped on every output row.

## 10. Deduplication
Candidates are unique by (relation_type, canonical key). An event may legitimately belong to multiple trajectories (different metrics/entities); provenance keeps this explicit and construction counts each source unit once per hyperedge. Identical resulting hyperedges (same member set + relation) are de‑duplicated at construction with a logged count.

## 11. Batching strategy (Mode 2)
One JSONL request per candidate (`custom_id = {relation_type}:{key_hash}`). Full H2 population = 191 requests → a single batch job. H3 (272) and H1 (115) are separate batch jobs when their turn comes. Batch input uploaded to `gs://financial-rag-gemini-2026/...`; outputs parsed by the shared parser. Pilot uses **direct** mode (25 requests).

## 12. Workload & cost estimate (computed from candidate artifacts)
| Population | Requests | Est input tok | Est output tok | Illustrative cost† |
| :-- | :--: | :--: | :--: | :--: |
| **H2 (HG‑1)** | **191** | ~168K | ~67K | ~$0.11 (batch) – $0.22 (direct) |
| H3 | 272 | ~240K | ~95K | ~$0.15 – $0.30 |
| H1 | 115 | ~80K | ~40K | ~$0.05 – $0.10 |
| **All three** | ~578 | ~490K | ~200K | **~$0.27 (batch) – $0.55 (direct)** |
Pilot (25, direct): ~25K input / ~9K output ≈ **<$0.02**.
† Illustrative only, using assumed Gemini‑2.5‑Flash rates ($0.15/$1.25 per 1M tok batch; $0.30/$2.50 direct). **These rates are assumptions to confirm against current Vertex pricing — the token counts are the reliable figures.** Scale is trivially small; this does **not** trigger your "materially larger than expected" stop condition.

## 13. Research controls (hard rules, enforced in code)
Benchmark questions, gold answers, and evaluation results are **never** loaded by any semantic‑discovery script (asserted: these paths are not importable in the module). Prompts are frozen before any run and hashed; no prompt is tuned against benchmark performance. The representation is built and frozen **before** the benchmark is used.

## 14. What Phase A does NOT do
No Gemini calls; no GCS upload; no batch submission; no embeddings; no FAISS; no retrieval; no hyperedge construction; no modification of HG‑0 or any original artifact. Those begin only after you approve this design and D‑1/D‑2.
