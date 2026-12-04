# Phase 1 — Canonicalization & Mapping Decisions

Every mapping decision below is **deterministic** and was **verified against pipeline-authoritative data** (not assumed). The canonicalizer produced **0 unmatched IDs** across all gold and retrieved evidence for the three evaluated systems.

## The common source-evidence namespace

Every gold and retrieved evidence ID is reduced to a tuple:

```
(modality, quarter, index)      modality ∈ {'S' slide, 'T' transcript chunk}
```

This is the single namespace in which Precision/Recall/HitRate/MRR are computed identically for all systems.

## Slide mapping  → `('S', quarter, page)`

| Source format (who uses it) | Regex | → |
| :-- | :-- | :-- |
| Gold: `ADANIPORTS-ppt_Q2-Page_45` | `ppt[_-]Q(\d)-Page_0*(\d+)` | `('S', 2, 45)` |
| VectorRAG/KG/Hyper (Page form): `ADANIPORTS-ppt_Q4-Page_23` | same | `('S', 4, 23)` |
| VectorRAG/KG/Hyper (S form): `ADANIPORTS_FY24_Q4_PPT_S051_C0000` | `_Q(\d)_PPT_S0*(\d+)_C\d+` | `('S', 4, 51)` |

**Decision — `S<nnn>` page-number equals `Page_<n>`:** verified via VectorRAG's own trace, which stores both `chunk_id` (`..._Q4_PPT_S051_C0000`) and `original_id` (`ADANIPORTS-ppt_Q4-Page_51`) for the same retrieved unit, flagged `is_gold_hit: true` against gold `Page_51`. So `S051 ≡ Page_51`. This also collapses the **double-namespace slide duplication** (a hyperedge listing both `S050_C0000` and `Page_50` — audit BUG‑4) into a single key, which is the correct behavior.

## Transcript-chunk mapping → `('T', quarter, chunk_number)`

| Source format | Regex | → |
| :-- | :-- | :-- |
| Gold: `ADANIPORTS_Q2_CHUNK_0007` | `ADANIPORTS_Q(\d)_CHUNK_0*(\d+)` | `('T', 2, 7)` |
| Retrieved: `ADANIPORTS_FY24_Q2_EC_P002_C0007` | `_Q(\d)_EC_P\d+_C0*(\d+)` | `('T', 2, 7)` |

**Decision — the gold `CHUNK_<n>` equals the `C<n>` component of the EC id (NOT the `P<n>` component).** This was the one genuinely ambiguous mapping (gold `CHUNK` vs retrieved `P###`/`C####`). It was resolved *authoritatively, not by guessing*: VectorRAG's trace exposes `chunk_id → original_id` pairs for the transcript chunks it retrieved (e.g. `..._Q3_EC_P003_C0021 → ADANIPORTS_Q3_CHUNK_0021`). Across **124** such pairs, the **C‑number matched the gold CHUNK‑number in 123** and the P‑number in 1 (a coincidental case). Rule = C‑number. Confidence: HIGH.

## Gold set — single source of truth

Gold is loaded **once** from `ADANIPORTS_Final_Benchmark.txt` (`provenance.source_chunks` + `linked_slides`) and canonicalized, then used identically for every system. This removes any per-trace gold drift. Assertion in code: exactly 115 questions, none with empty canonical gold.

## Per-system retrieved-evidence sources & rank order

| System | File | Field used | Rank order | Notes |
| :-- | :-- | :-- | :-- | :-- |
| VectorRAG | `vectorrag_115_question_trace.jsonl` | `retrieved_chunks_detailed[].original_id` | stored top‑5 order | already in gold namespace; **only 5 units stored** → @10/@20 == @5 (see limitation) |
| KG‑RAG | `system_outputs_kgrag.jsonl` | `retrieved_chunk_ids` + `mapped_retrieved_slide_ids` | event rank, chunks-then-slides | **best-effort** — KG's per-event chunk/slide *interleaving* is not recoverable; reproduces official recall@5 in 78/115 (residual = interleaving, not canonicalization). KG's official @5 was already a genuine top‑5. |
| LightRAG | `system_outputs_lightrag.jsonl` | `mapped_retrieved_slide_ids` + `mapped_retrieved_chunk_ids` | chunk retrieval rank (slides grouped under producing chunk) | **pipeline-authoritative** sentence-mapping crosswalk (see below); reproduces official P@5/R@5 in 107/115 |
| HyperGraphRAG | `hypergraph_115_retrieval_truth.jsonl` | `retrieved_hyperedges[].source_ids` | hyperedge rank, then within-edge | expanded in rank order, de-duplicated → the genuine ranked unit stream |

### LightRAG crosswalk (resolved with pipeline-authoritative data, A1 — no fabrication)
LightRAG retrieves opaque `doc-<hash>-chunk-NNN` 1,200-token chunks with no page-level ID. The LightRAG **pipeline itself** maps each retrieved chunk's sentences to benchmark slide/chunk IDs (`sentence_mapping_statistics`, with per-slide `matched_sentence_count` / `coverage_ratio`) and persists the union as `mapped_retrieved_slide_ids` (+ `mapped_retrieved_chunk_ids`), in retrieval-rank order. This is the same crosswalk LightRAG used to compute its **own** official precision@5/recall@5 — we reuse it verbatim. Verified: our reconstruction reproduces LightRAG's official precision@5 **and** recall@5 in **107/115** questions at a genuine top‑5 (only 33/115 untruncated), confirming LightRAG already used a real top‑5. Residual 8/115 = minor ordering/coverage-filter differences inside the pipeline's mapper. Consequence for interpretation: LightRAG's fair @5 ≈ its reported @5 (it was **not** affected by the untruncated-metric bug that inflated HyperGraphRAG).

## Metric definition (identical for all systems)

For rank-ordered, de-duplicated canonical retrieved list `R`, gold set `G`, depth `K`:
`top = R[:K]`; `hits = |{r∈top : r∈G}|`; `Precision = hits/|top|`; `Recall = hits/|G|`; `HitRate = 1[hits>0]`; `MRR = 1/rank_of_first_hit`. Denominator `|top| = min(K, |R|)` (a system returning fewer than K units is not charged for empty slots — matches the KG pipeline's own `calculate_universal_ir_metrics`).

## Validation (proves the joins are real)
- **VectorRAG**: our canonical hits@5 == VectorRAG's stored `hits_in_top5` count for **115/115** questions.
- **HyperGraphRAG**: our **untruncated** recall == its reported `recall_at_5` for **115/115**; our untruncated hit_rate == its reported `hit_rate_at_5` for **115/115**. This proves the reported "@5" was the untruncated expansion.
- **KG‑RAG**: our recall@5 == its official recall@5 for 78/115 (residual = unrecoverable interleaving; disclosed).
- Unmatched IDs: **0**.

## Known limitations (disclosed, not hidden)
1. **VectorRAG @10/@20 not available** — its trace persisted only the top‑5 retrieved units. True @10/@20 for VectorRAG would require re-running retrieval (out of Phase‑1 scope: "do not rerun"). Its @10/@20 rows therefore equal @5.
2. **KG interleaving** — see table; KG's fair @5 ≈ its already-fair official @5 (reproduced 78/115; residual is the unrecoverable per-event chunk/slide interleaving).
3. **LightRAG coarse expansion** — one 1,200-token chunk maps to many slides (mean 67.5 mapped units/question), so its top‑5 comes from ~1–2 chunks. This is the pipeline's authoritative behavior and matches how LightRAG scored itself; disclosed for interpretation.
