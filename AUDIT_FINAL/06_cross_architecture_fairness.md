# 06 — Cross-Architecture Fairness (Phase 6)

## Control table

| Variable | VectorRAG | LightRAG | KG‑RAG | HyperGraphRAG | Controlled? |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Benchmark (115 Q) | identical | identical | identical | identical | **YES** |
| Gold answers | identical | identical | identical | identical | **YES** |
| Gold evidence set | identical (mean 13.28) | identical | identical | identical | **YES** |
| Source corpus | 974 records | 974 | 974 | 974 (via events) | **YES** |
| Generation model | gemini-2.5-flash | same | same | same | **YES** |
| Generation temp | 0.0 | 0.0 | 0.0 | 0.0 | **YES** (docs say 0.1 — wrong) |
| Retrieval embedding | BGE-large 1024 | **768‑d (model disputed)** | none (graph) | BGE-large 1024 | **NO** |
| Retrieval unit | chunk | chunk+subgraph | triplet→units | hyperedge→expanded | **NO** |
| Retrieval K | 5 | mix (~13–19 units) | 20 | **10** | **NO** |
| Precision denominator `|R|` | 5.0 | 5.0 | 4.85 | **14.19** | **NO** |
| Top‑K truncation in IR metric | yes | yes | yes | **no** | **NO** |
| Context budget (prompt tokens) | 657 | **15,038** | 626 | 4,990 | **NO** |
| Generation prompt | own | own | own | own (JSON) | **NO** (intent only) |
| Gen output cap | — | — | — | 2048 (config says 4096) | partial |
| Gen metric engine | RAGAS | RAGAS | **LLM‑judge** | RAGAS | **NO** |
| RAGAS embedding | (own) | (own) | n/a | **bge-small** | **NO** |
| Semantic metrics | DeBERTa/BGE | same | same | same | **YES** |
| Latency measure | retrieval-only | same | same | same | **YES** |
| Token accounting | tokenizer | same | same | same | **YES** |

## Comparison validity verdicts

**VALID (defensible as-is):**
- **Latency** comparison (retrieval-only, same clock). KG‑RAG genuinely fastest (0.184s).
- **Context budget / prompt-token** comparison — *as a description of each design's footprint*, not as a covariate-free input to quality metrics.
- **Existence of the same benchmark/gold** across systems.

**CONDITIONALLY VALID (valid only with stated caveats / after normalization):**
- **Faithfulness, Answer Correctness, BERTScore, BGE cosine** — comparable *only* among the three RAGAS systems (exclude KG‑RAG), and *only* acknowledging the 23× context-budget disparity. Note: Answer Correctness differences among Hyper/Vector/Light are **not statistically significant** (`09`), so no ranking is supported anyway.
- **Hit_Rate / MRR** — comparable *only after* HyperGraphRAG is re-evaluated at a true Top‑5 on a common unit.

**NOT VALID (must not be used for cross-architecture claims without redesign):**
- **Precision@5 / Recall@5** across all four — unequal denominator and K (BUG‑1/2). This includes the headline "HyperGraphRAG highest Recall@5."
- **Any faithfulness/correctness comparison that crosses the KG‑RAG boundary** — different measurement instrument (M‑3).
- **Answer Relevancy** — invalid for all four (abstention artifact, M‑5).
- **The `four_architecture_retrieval_comparison.jsonl` artifact** — broken (BUG‑3).

## Bottom line

Only 6 of ~19 experimental variables are actually controlled. The comparison is **fair on inputs (benchmark/gold/generator) but not on measurement (retrieval unit, K, metric engine) or on the intervening pipeline (embedding, context budget, prompt).** No cross-architecture *quality* ranking in the current results survives as-is; the retrieval ranking is confounded and the generation ranking is under-powered and instrument-inconsistent.
