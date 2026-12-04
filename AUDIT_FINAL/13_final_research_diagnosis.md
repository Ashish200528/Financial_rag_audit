# 13 — Final Research Diagnosis

## Which conclusions ARE supported by the current evidence
- **All aggregate numbers are reproducible** from raw per-question data (verified). [FACT]
- **No data/gold leakage** into generation contexts or retrieval indexes. [FACT]
- **KG‑RAG is the fastest retriever** (0.184s) and, with HyperGraphRAG, produces the cleanest context (0.00 noise). [FACT]
- **HyperGraphRAG returns denser, low-noise, multi-source context** and the highest faithfulness/BERTScore among a field that is otherwise statistically tied on correctness. [FACT, CONDITIONAL on metric caveats]
- **RAGAS Answer Relevancy is invalid here** (punishes faithful abstention). [SUPPORTED — I concur with the prior audit]
- **Answer Correctness is statistically indistinguishable** among HyperGraphRAG/VectorRAG/LightRAG. [SUPPORTED — a null result]

## Which conclusions must be WITHDRAWN
- **"Financial HyperGraphRAG is the winner / strongly outperforms on Recall@5 (+46%), Hit_Rate@5 (+33%)."** → Withdraw. The advantage is a metric artifact of unequal K (10 vs 5) and unequal retrieval-unit granularity (~14 units vs 5). Under a fair Top‑5, its hit rate (~0.565) falls below VectorRAG's (0.687). [BUG‑1/2]
- **"Higher-order representation is validated."** → Withdraw. 96.8% of hyperedges are singletons; the higher-order structure is ~3% realized. [DW‑1]
- **"@5" as the label on HyperGraphRAG's IR metrics.** → Withdraw; they are K=10, untruncated.
- **"RAGAS configurations are comparable across all four."** → Withdraw. KG‑RAG used an LLM-judge, not RAGAS.
- **Any faithfulness/correctness ranking that crosses the KG‑RAG boundary**, and **any generation ranking that ignores the 23× context-budget gap.** → Withdraw / heavily caveat.
- **The `22_FINAL` snapshot table's VectorRAG/LightRAG Hit_Rate/MRR/Correctness values** (stale/incorrect). → Discard; use the official/`06` values.

## Which conclusions are UNKNOWN pending experiments
- Whether higher-order representation has *any* fair-metric retrieval advantage (needs EXP‑1 + EXP‑2).
- Whether HyperGraphRAG's context quality survives a controlled context budget (EXP‑4).
- The true generation ranking under one instrument + non-generator judge (EXP‑5).
- LightRAG's actual retrieval embedding model (two audit docs disagree). [UNKNOWN]

---

## THE FINAL QUESTION
**"What is the smallest set of high-confidence changes and controlled experiments required to turn the current system into a scientifically defensible, reproducible, publication-quality research system?"**

Six changes and four experiments — all evidence-driven, none a rewrite:

**Changes (fix measurement, not architecture):**
1. **One IR metric for all four systems** — canonical ID namespace, common K, common top-k truncation (fixes BUG‑1/2/3, the master flaw).
2. **Reconcile and honestly label K** (config==code==report).
3. **One generation-metric instrument for all four** — put KG‑RAG on the same RAGAS (or move all to one judge), one embedding, and a **judge model different from the generator** (fixes M‑3/M‑4).
4. **Withdraw RAGAS Answer Relevancy** (or replace with an abstention-aware relevancy).
5. **Control or explicitly covary the context budget** and **standardize the generation prompt/output cap** (fixes DW‑3/‑5, BUG‑5/6).
6. **Add multiple-comparison correction + bootstrap CIs on every reported metric**, and **ship the missing transforms/corpora** so the pipeline reproduces end-to-end.

**Experiments (attribute the effects):**
- **EXP‑1** common-unit/common-K re-evaluation (metric artifact vs real retrieval).
- **EXP‑4** equal-context-budget generation (budget vs architecture).
- **EXP‑5** unified-instrument, non-generator-judge re-scoring (evaluation mismatch vs representation).
- **EXP‑6** single-fact vs multi-hop stratification (benchmark bias).
- *(EXP‑2 fragmentation ablation is required only if the goal is a systems paper claiming a higher-order advantage.)*

**Do this and the honest, defensible contribution becomes:** a multimodal financial QA benchmark with gold cross-modal evidence, plus the demonstrated finding that **retrieval-unit granularity and K — not the RAG paradigm — dominate standard IR metrics**, with a cross-modal hyperedge store that delivers the cleanest, densest context but whose higher-order advantage is bounded by cross-modal linking recall. That is a real paper. "HyperGraphRAG wins" is not — yet.

---
*Audit complete. Repository unmodified. All findings trace to executed code, persisted artifacts, raw traces, and raw results; prior audit reports were used for navigation and cross-checked, and their internal contradictions are logged in `08`.*
