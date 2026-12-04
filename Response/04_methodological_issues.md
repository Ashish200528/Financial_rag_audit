# 04 — Methodological Issues (Phases 3–5)

How the *study* was conducted, independent of code correctness.

---

## M‑1 — No single evaluation harness; four self-evaluations concatenated [METHODOLOGICAL LIMITATION · HIGH]

The `evaluation_results_*.jsonl` are produced by four different code paths (HyperGraphRAG `Stage7`, KG notebook, VectorRAG/LightRAG RAGAS cells). They share a *schema* but not an *implementation*. A methodologically sound comparison requires one harness consuming `(question, gold, retrieved_units, answer)` for every system and applying identical scoring. The current design cannot guarantee identical metric semantics — and in fact does not deliver them (M‑2, M‑3).

## M‑2 — Retrieval metric definition is not identical across systems [METHODOLOGICAL LIMITATION · HIGH]

Verified: three systems truncate to top‑K, HyperGraphRAG does not (BUG‑1); the "@5" label is applied uniformly to non-uniform computations (BUG‑2). Verified per-question precision denominators: **5.0 / 5.0 / 4.85 / 14.19**. The retrieval comparison is therefore between different estimators, not the same estimator on different systems.

## M‑3 — Generation metric engine differs across systems [METHODOLOGICAL LIMITATION · HIGH]

VectorRAG, LightRAG, HyperGraphRAG use **RAGAS**; KG‑RAG (`evaluation_version v2.0`) uses a **single LLM‑as‑judge**. Signature in the raw data: KG‑RAG has **34 distinct** answer-correctness values across 115 questions vs **115 distinct** for each RAGAS system; KG relevancy has 19 distinct values vs 52–78. Additionally, HyperGraphRAG's RAGAS uses `bge-small` embeddings for Answer Relevancy while the others differ. Consequence: `Faithfulness / Answer Relevancy / Answer Correctness` are **not measured on one instrument**, so a "KG‑RAG has highest faithfulness (0.8868)" style claim is not defensible.

## M‑4 — Self-evaluation with the generator model [METHODOLOGICAL LIMITATION · MEDIUM]

The RAGAS judge and the KG LLM-judge are the *same model family* (`gemini-2.5-flash`) that generated the answers. Same-model judging is a known source of leniency/style bias. The leakage audit correctly checks that gold answers don't reach the generator, but does not address generator↔judge identity. A different judge model (or a panel) is standard practice.

## M‑5 — RAGAS Answer Relevancy is unfit for abstaining financial answers [METHODOLOGICAL LIMITATION · HIGH — concurs with prior audit doc 08]

50–56 % of zero-relevancy scores are the RAGAS mechanism punishing faithful "evidence insufficient" answers (verified zero-counts: Vector 58, Light 38, KG 16, Hyper 64, matching the prior audit). Answer Relevancy should be **withdrawn as a comparative metric** or replaced (e.g. question-answerability judged directly). I concur with the prior audit here; it is one of its strongest findings.

## M‑6 — Benchmark construction embeds an evaluation bias toward multi-unit retrievers [METHODOLOGICAL LIMITATION / EXPERIMENTAL CONFOUNDER · HIGH]

**100 % of the 115 questions require both transcript and presentation evidence; mean 13.28 gold units; zero single-fact questions.** Real financial QA is dominated by single-fact lookups. A benchmark with no single-fact questions structurally favors systems that dump many units (high recall) and penalizes precise atomic retrieval — precisely the axis on which HyperGraphRAG "wins." The benchmark is a legitimate stress test but is **not representative**, and this shapes the entire result.

## M‑7 — Prompt/protocol not held constant [METHODOLOGICAL LIMITATION · MEDIUM]

Per-architecture generation prompts (DW‑5), differing `maxOutputTokens` (BUG‑5), differing retrieval embedding models (VectorRAG/Hyper BGE-large vs LightRAG 768‑d vs KG none), and differing RAGAS versions/embeddings. Each is individually small; together they mean "all else equal" does not hold for any generation-side comparison.

## M‑8 — Temperature documented inconsistently [METHODOLOGICAL LIMITATION · LOW]

Code and `system_configurations.json` use `temperature=0.0`; two fairness audit docs state `0.1`. The executed value (0.0) should be treated as authoritative; the docs are wrong. Minor, but symptomatic of documentation drift.

## M‑9 — Reproducibility gap: transforms and corpus files absent [METHODOLOGICAL LIMITATION · MEDIUM]

Preprocessing, extraction, linking, KG-build, benchmark-generation code and the `Transcript_Only/PPT_Only` corpora are not in the handoff, despite `MISSING_AND_AMBIGUOUS.md` asserting "0 missing." Outputs are present (downstream is auditable) but the pipeline is not end-to-end reproducible from the package.
