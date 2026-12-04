# 02 — Confirmed Bugs (Phase 9)

Only defects verified against source are listed. Each: FILE · FUNCTION/CELL · CODE BEHAVIOR · WHY WRONG · EXPECTED · IMPACT · CONFIDENCE. Design choices are in `03`; methodology in `04`.

---

## BUG‑1 — HyperGraphRAG retrieval metrics omit the Top‑K truncation that every other system applies [BUG · CONFIDENCE: HIGH]

- **FILE / FUNCTION:** `Stage7_Layer1_Evaluation/run_stage7a_layer1.py`, main loop (lines ~96–133).
- **CODE BEHAVIOR:** builds `retrieved_evidence_set = set(retrieved_transcript_chunks) | set(retrieved_ppt_slides)` from **all** member chunks/slides unpacked from the **10** retrieved hyperedges, then `precision = relevant/len(retrieved_evidence_set)`, `recall = relevant/len(gold)`. No `[:k]` slicing.
- **WHY WRONG:** KG‑RAG's `calculate_universal_ir_metrics` (and VectorRAG/LightRAG) compute `top_k = deduped_retrieved[:k]` then `precision = hits/len(top_k)`. HyperGraphRAG's denominator is the *entire* expanded set (mean **14.19**, range 3–28), not `k`. The KG code even comments that the truncation policy is "identical across VectorRAG, LightRAG, KG-RAG, HypergraphRAG" — it is not.
- **EXPECTED:** rank the expanded evidence units and truncate to a common K before scoring, identical to the other three.
- **IMPACT:** the official "Precision@5 / Recall@5 / Hit_Rate@5" for HyperGraphRAG are **Precision/Recall/Hit over ~14 units at K=10**, not @5. This mechanically raises its recall/hit-rate and lowers its precision. It is the direct cause of HyperGraphRAG's headline "highest Recall@5 / Hit_Rate@5." Invalidates the primary cross-architecture retrieval comparison.

## BUG‑2 — K mismatch between configuration and executed code (5 vs 10) [BUG · CONFIDENCE: HIGH]

- **FILE:** `run_stage6c_full_benchmark.py` line 381 `faiss_index.search(q_emb, k=10) # k=10 frozen depth`; line 666 `"retrieval_k": 10`. `Stage7` variables named `top10_hyperedges`.
- **vs.** `system_configurations.json` → HyperGraphRAG `top_k: 5`; and every prior audit doc ("Top-5 hyperedges", "fixed K=5 prunes ranks 6–10").
- **WHY WRONG:** the documented experimental parameter (K=5) is not the one executed (K=10). All "Top‑5 truncation" analysis in the HyperGraphRAG audit is built on a false premise.
- **IMPACT:** every HyperGraphRAG "@5" number is a K=10 number; the "Top‑5 truncation affects 10.4%" failure mode is mis-scoped; the "9.30 source objects at K=5" normalization understates the true ~14 at K=10. High impact on interpretation.

## BUG‑3 — `four_architecture_retrieval_comparison.jsonl` carries copied, not recomputed, metrics over non-joining IDs [BUG · CONFIDENCE: HIGH]

- **FILE:** `06_EVALUATION_AUDIT/RUNTIME_DATA/four_architecture_retrieval_comparison.jsonl` (the audit's "normalized" cross-arch file).
- **CODE BEHAVIOR (verified by inspection of 460 rows):** `matched_units` is empty for 79/115 VectorRAG, 56/115 LightRAG, 80/115 HyperGraphRAG rows, yet `precision_at_5`/`recall_at_5` are non-zero (e.g. Q001 VectorRAG matched=[] but precision=0.4). `precision_at_5 == len(matched)/len(retrieved)` fails in most rows. HyperGraphRAG `retrieved_units` is **entirely empty** (mean 0). Gold IDs (`ADANIPORTS-ppt_Q2-Page_45`) and retrieved IDs (`…PPT_S051_C0000`, LightRAG `doc-…-chunk-022`) are in **different namespaces** and never join.
- **WHY WRONG:** the file presents itself as a normalized common-unit comparison but the precision/recall are lifted from each pipeline's own (differently-defined) values while the unit lists don't match; total matched = 256 across 460 rows (almost all from KG-RAG's coincidentally-similar format).
- **EXPECTED:** canonicalize all IDs to one namespace, recompute matched/precision/recall from the normalized sets.
- **IMPACT:** any downstream use of this file as a "fair" comparison is invalid. It cannot support cross-architecture retrieval conclusions. (It does not feed the official metrics — those come from the per-arch eval files — so this is a broken audit artifact, not a corruption of headline numbers.)

## BUG‑4 — Hyperedge `source_ids` double-count the same slide in two namespaces [BUG · CONFIDENCE: MEDIUM‑HIGH]

- **FILE:** persisted `hyperedge_metadata_mapping.json` / retrieval truth (`hypergraph_115_retrieval_truth.jsonl`).
- **BEHAVIOR:** a single hyperedge lists the same slide as both `ADANIPORTS_FY24_Q4_PPT_S023_C0000` and `ADANIPORTS-ppt_Q4-Page_23` (e.g. Q001 rank‑5). The recovery step dedups by *string*, so both survive.
- **WHY WRONG:** the two strings denote one physical slide; only the `Page` form can match gold. The `S0dd_C0000` form is an unmatchable duplicate that inflates the retrieved-evidence denominator (worsening precision) without any chance of a match.
- **IMPACT:** contributes to the inflated ~14-unit denominator; a fraction of HyperGraphRAG's low precision is this bookkeeping artifact, not retrieval quality. Confidence MEDIUM‑HIGH because I could not fully re-run the recovery join (corpus files absent), but the double-namespace is present in the persisted trace.

## BUG‑5 — `maxOutputTokens` mismatch (2048 vs 4096) [BUG · CONFIDENCE: MEDIUM]

- **FILE:** `run_stage6c` Pass‑1/Pass‑2 `generationConfig.maxOutputTokens = 2048`; `system_configurations.json` → `max_output_tokens: 4096`.
- **WHY WRONG:** documented generation capacity is double the executed value; combined with regex JSON extraction (below) this risks silent truncation of long financial answers.
- **IMPACT:** low–medium; possible truncation on the longest answers, affecting correctness/relevancy for HyperGraphRAG specifically.

## BUG‑6 — Fragile regex answer extraction for HyperGraphRAG [BUG · CONFIDENCE: MEDIUM]

- **FILE:** `run_stage6c` lines ~612–629. Parses the model's JSON answer with `re.search(r'"answer"\s*:\s*"(.*?)"...')` and string splits, replacing newlines.
- **WHY WRONG:** answers containing escaped quotes, nested braces, or spanning the `maxOutputTokens` cutoff can be mis-extracted or partially captured; other systems pass full text. This introduces a generation-side artifact unique to HyperGraphRAG that its RAGAS Answer Relevancy/Correctness then scores.
- **IMPACT:** low–medium; plausibly contributes to HyperGraphRAG's low Answer Relevancy independent of representation.

## NOT bugs (explicitly cleared)

- **Gold-set consistency:** gold `provenance` in the `.txt` benchmark and `gold_chunk_ids/gold_slide_ids` in the `.jsonl` are identical in content across all 115 questions; the two files differ only in key names. Each consumer reads a matching file. **No gold leakage or gold divergence.** [FACT]
- **Aggregation:** every official macro-average recomputes **exactly** from the raw per-question `layer1/layer3/semantic` values (verified for all four systems, all metrics). Aggregation is not buggy. [FACT]
- **VectorRAG 0-match in the comparison file** is a property of BUG‑3, not of VectorRAG's own eval, which uses a working slide-ID normalization regex.
