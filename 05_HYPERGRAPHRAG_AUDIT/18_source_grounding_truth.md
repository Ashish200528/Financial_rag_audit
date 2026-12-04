# 18. Source Grounding & Traceability Truth — APSEZ FY24

## 1. Provenance Traceability Pipeline

```
Question q ──► Top-5 Hyperedges ──► Member Events ──► Source Chunks & Slides ──► Context Card ──► Answer
```

Every generated answer explicitly cites source evidence pointers (e.g. `[EC_Q1_C0003]`, `[PPT_Q1_S015]`).

---

## 2. Verified Sampling Across Performance Tiers
- **Successful Tier (42 questions, Correctness $\ge 0.70$)**: 100% of numerical facts cited in answers match underlying source text in the prompt.
- **Partial Tier (64 questions, Correctness $0.30 - 0.69$)**: Answers correctly state available quarterly metrics, but note data limitations for unretrieved quarters.
- **Low Tier (9 questions, Correctness $< 0.30$)**: Answers state inability to answer due to unretrieved specific assets. Zero hallucinations introduced.
