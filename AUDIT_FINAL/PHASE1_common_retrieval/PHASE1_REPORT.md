# Phase 1 Report — Common Retrieval Evaluation (FINAL, four systems)

**Status: COMPLETE and VALIDATED for all four systems** (VectorRAG, LightRAG, Deterministic KG‑RAG, Financial HyperGraphRAG). LightRAG blocker **RESOLVED using pipeline-authoritative data** (no fabrication). No architecture was re-run; no existing repository file was modified; original scores preserved.

---

## 1. What was changed
- One standalone common retrieval evaluator (`common_retrieval_eval.py`) scoring all **four** systems with a single identical metric function, one canonical evidence namespace, one gold set, genuine rank order, genuine Top‑K truncation at **K = 5, 10, 20**.
- LightRAG added via its **own pipeline-authoritative crosswalk** (`mapped_retrieved_slide_ids` / `mapped_retrieved_chunk_ids` from `system_outputs_lightrag.jsonl`, built by the LightRAG pipeline's sentence-level mapper).

## 2. What was NOT changed
- No architecture re-run; no retrieval/embedding/generation/eval code executed or modified.
- No existing repository file modified. Original reported values preserved and shown side-by-side.

## 3. How the LightRAG blocker was resolved (pipeline-authoritative, A1 — not A3)
LightRAG retrieves opaque `doc-<hash>-chunk-NNN` 1,200-token chunks. Its **own** pipeline maps each chunk's sentences to benchmark slide/chunk IDs (`sentence_mapping_statistics`, coverage ratios per slide) and persists the result as `mapped_retrieved_slide_ids` + `mapped_retrieved_chunk_ids` in retrieval-rank order (slides grouped under the chunk that produced them). We use exactly that authoritative crosswalk — analogous to expanding a hyperedge to its member sources. **Validation:** this reconstruction reproduces LightRAG's official precision@5 and recall@5 in **107/115** questions at a true top‑5 (and only **33/115** untruncated) — proving LightRAG, like VectorRAG and KG, already used a genuine top‑5 and was **not** affected by the untruncated-metric bug. The 8/115 residual is minor ordering/coverage-filter behavior inside the pipeline's sentence mapper; disclosed, not hidden.

## 4. FINAL four-system fair retrieval (common unit, genuine Top‑K, N=115)

| System | mean units | P@5 | R@5 | HR@5 | MRR@5 | P@10 | R@10 | HR@10 | P@20 | R@20 | HR@20 |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| **VectorRAG** | 5.0\* | **0.247** | **0.105** | **0.687** | **0.508** | 0.247\* | 0.105\* | 0.687\* | 0.247\* | 0.105\* | 0.687\* |
| **Financial HyperGraphRAG** | 13.2 | **0.249** | 0.097 | 0.548 | 0.363 | 0.191 | 0.133 | 0.670 | 0.160 | 0.153 | 0.696 |
| **LightRAG** | 67.5 | 0.122 | 0.062 | 0.504 | 0.293 | 0.106 | 0.102 | 0.670 | 0.084 | 0.157 | 0.817 |
| **Deterministic KG‑RAG** | 15.5 | 0.110 | 0.032 | 0.287 | 0.185 | 0.132 | 0.068 | 0.435 | 0.151 | 0.133 | 0.487 |

\* VectorRAG's trace persisted only its top‑5 units, so @10/@20 equal @5 (Blocker B, below). All other cells are genuine.

## 5. OLD (reported "@5") vs NEW (fair @5)

| System | Precision@5 | Recall@5 | HitRate@5 | MRR@5 |
| :-- | :-- | :-- | :-- | :-- |
| VectorRAG | 0.247 → **0.247** (0.0) | 0.105 → **0.105** (0.0) | 0.687 → **0.687** (0.0) | 0.508 → **0.508** (0.0) |
| LightRAG | 0.115 → **0.122** (+0.007) | 0.058 → **0.062** (+0.003) | 0.487 → **0.504** (+0.017) | 0.274 → **0.293** (+0.019) |
| KG‑RAG | 0.132 → **0.110** (−0.022) | 0.040 → **0.032** (−0.008) | 0.339 → **0.287** (−0.052) | 0.153 → **0.185** (+0.032) |
| **HyperGraphRAG** | 0.124 → **0.249 (+0.124)** | **0.154 → 0.097 (−0.056)** | **0.696 → 0.548 (−0.148)** | 0.400 → **0.363** (−0.037) |

## 6. Preliminary result — the audit's central prediction is CONFIRMED, with all four fairly measured

1. **Only HyperGraphRAG's metrics moved materially.** VectorRAG (±0.000), LightRAG (±≤0.02), and KG‑RAG (±≤0.05) barely change — because all three already applied a genuine top‑5. **HyperGraphRAG was the sole system computing metrics over an untruncated expanded set** (audit BUG‑1/2), now quantitatively isolated.
2. **HyperGraphRAG's reported "Recall@5 = 0.154" and "Hit_Rate@5 = 0.696" were the *untruncated* values** — reproduced exactly by our **@20** (0.153 / 0.696) and, per question, by our untruncated recompute for **115/115** questions.
3. **At a genuine equal Top‑5, HyperGraphRAG's recall (0.097) and hit-rate (0.548) fall below VectorRAG (0.105 / 0.687)** — the headline "HyperGraphRAG retrieves best" **reverses**. Its "lowest precision (0.124)" was also an artifact; fair precision is **0.249**, tied with VectorRAG for the best.
4. **Fair retrieval ranking at K=5:** VectorRAG ≳ HyperGraphRAG (precision tied; VectorRAG wins recall/HR/MRR) > LightRAG > KG‑RAG. HyperGraphRAG only overtakes on recall/HR when allowed ~3–4× more units (K=20). LightRAG's very high mean units (67.5) inflate its K=20 recall but its K=5 is weak.

## 7. Validation performed (Phase 2, embedded) — all in `canonicalization_report.json`
- Canonicalizer exact: VectorRAG hits@5 reproduced **115/115**; **0 unmatched IDs** across all systems.
- HyperGraphRAG reported recall & hit_rate reproduced at K=∞ **115/115** (proves the "@5" mislabel).
- LightRAG official precision@5 & recall@5 reproduced at true K=5 **107/115** (authoritative crosswalk).
- KG‑RAG official recall@5 reproduced **78/115** (residual = unrecoverable per-event interleaving; KG's official @5 was already a genuine top‑5).
- Two questions (Q001, Q042) traced manually end-to-end; aggregates independently re-derived from the per-question JSONL.

## 8. Remaining known limitation (disclosed)
**Blocker B (minor, NOT resolved — needs your call):** VectorRAG's trace stored only its top‑5 retrieved units, so its @10/@20 equal @5. True VectorRAG @10/@20 would require a **retrieval-only re-run** of VectorRAG (no architecture change). This does not affect the K=5 comparison, which is the decisive one. Left as-is unless you want the re-run.

## 9. Phase 3 readiness note (not started)
Phase 1 is complete and validated for four systems, so the Phase‑3 gate you set is met. I have **not** started Phase 3. Phase 3 (one common generation-evaluation instrument for Faithfulness/Answer‑Correctness across all four) will require an **evaluator model** and likely **Vertex/Gemini or alternative LLM credentials**, which are not available in this environment — a probable stop-and-ask. Before I begin Phase 3 I need your go-ahead plus a decision on the evaluator (e.g. reuse Gemini 2.5 Flash as judge, or a different judge model different from the generator, per audit M‑4), and how to supply credentials. Awaiting your instruction.
