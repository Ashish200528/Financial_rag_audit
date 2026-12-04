# 08 — Authoritative Results (Phase 11)

One table. Every number recomputed from the raw per-question `evaluation_results_*.jsonl` (N=115) and cross-checked against `official_four_architecture_metrics.json`. **All official macro-averages reproduce exactly** — these are the authoritative values. The prior audit's *other* summary tables (e.g. `22_FINAL` snapshot) contain **stale/incorrect** VectorRAG & LightRAG Hit_Rate/MRR/Correctness and must be discarded (see contradictions below).

## Authoritative macro-averages (N = 115)

| Metric | VectorRAG | LightRAG | KG‑RAG | HyperGraphRAG | Source / confidence |
| :-- | :--: | :--: | :--: | :--: | :-- |
| Precision@5* | **0.2470** | 0.1148 | 0.1322 | 0.1243 | raw mean; **HIGH** value / **LOW** comparability |
| Recall@5* | 0.1051 | 0.0583 | 0.0395 | **0.1536** | raw mean; HIGH value / **LOW** comparability |
| Hit_Rate@5* | 0.6870 | 0.4870 | 0.3391 | **0.6957** | raw mean; HIGH value / LOW comparability |
| MRR@5* | **0.5075** | 0.2743 | 0.1530 | 0.4002 | raw mean; HIGH value / LOW comparability |
| Faithfulness | 0.8532 | 0.8579 | 0.8868† | 0.8843 | raw mean; HIGH / CONDITIONAL |
| Answer Relevancy | 0.4292 | 0.5880 | 0.4621† | 0.3954 | raw mean; HIGH / **INVALID metric** |
| Answer Correctness | 0.4879 | 0.5263 | 0.4480† | 0.4915 | raw mean; HIGH / CONDITIONAL (ns diffs) |
| BERTScore F1 | 0.8528 | 0.8614 | 0.8816 | **0.8862** | raw mean; HIGH / CONDITIONAL |
| BGE Cosine | 0.8113 | **0.8414** | 0.8145 | 0.8172 | raw mean; HIGH / CONDITIONAL |
| Retrieval latency (s) | 0.3502 | 0.4285 | **0.1842** | 0.4573 | raw mean; **HIGH / VALID** |
| Mean prompt tokens | 656.9 | 15,038.5 | 626.0 | 4,989.8 | raw mean; **HIGH / VALID** |

`*` "@5" is a **misnomer for HyperGraphRAG** (computed at K=10 over an untruncated ~14-unit set) and, to a lesser degree, reflects unequal retrieval units for all systems. `†` KG‑RAG generation metrics come from a **different evaluator (LLM-judge)** than the other three (RAGAS) — not directly comparable.

## Verified structural / diagnostic facts

| Quantity | Value | Source |
| :-- | :-- | :-- |
| Hyperedges | 1,029 (33 matched, 539 transcript, 457 ppt) | `Financial_Hyperedges.jsonl` |
| Singleton hyperedges | **996 (96.8%)**, mean member events 1.086 | raw count |
| Multimodal hyperedges | 33 (122 events) | raw count |
| Attribute cardinality ≥3 nodes | 79.7% (mean 4.33) — *attributes, not events* | `05_hyperedge_cardinality_truth.json` |
| Gold hyperedge reachability | Top‑5 56.52% · Top‑10 66.96% · absent/>10 33.04% | prior rank artifact |
| Precision denominator `|R|` | Vec 5.0 · Light 5.0 · KG 4.85 · **Hyper 14.19** | recomputed from raw ratios |
| Cross-modal links | 111 (44 in 0.70–0.73) | `relationships_threshold_070.jsonl` |
| Benchmark | 100% multi-hop cross-modal, mean 13.28 gold units (65% slides), 0 single-fact | benchmark files |

## Corrected / interpreted headline numbers

- **HyperGraphRAG true Top‑5 Hit_Rate ≈ 0.565** (from the 56.52% rank reachability), **below VectorRAG's 0.687** — the reported 0.696 "@5" is a Top‑10 quantity. [derived, MEDIUM‑HIGH confidence]
- **No statistically significant Answer Correctness differences** among HyperGraphRAG / VectorRAG / LightRAG (`09`). The only significant correctness gap is LightRAG > KG‑RAG (p=0.0003) — and that crosses the RAGAS/LLM-judge boundary, so it is confounded (M‑3).
- **Recall@5 "significance" (Hyper > all, p<0.01) is real arithmetic on a confounded metric** — significant but not causally attributable to representation.

## Contradictions between the repository's own "authoritative" tables [FACT]

1. `system_configurations.json` HyperGraphRAG `top_k=5` **vs** code `k=10`. Authoritative: **10**.
2. `06/FINAL/final_evaluation_truth.md` VectorRAG Hit_Rate 0.687 / MRR 0.5075 **vs** `05/22_FINAL` snapshot VectorRAG Hit_Rate 0.5217 / MRR 0.3012 (and LightRAG 0.487 vs 0.4087). Authoritative: the `06`/official values (they reproduce from raw). The `22_FINAL` snapshot is **wrong** for non-HyperGraphRAG rows.
3. Generation temp: code/config 0.0 **vs** fairness docs 0.1. Authoritative: **0.0**.
4. HyperGraphRAG expansion: prior audit "9.30 units at K=5" **vs** measured **~14 at K=10**. Authoritative: ~14.
