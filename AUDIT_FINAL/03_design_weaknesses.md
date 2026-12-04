# 03 — Design Weaknesses (Phases 3, 8)

Architectural choices that weaken the work but are *choices*, not defects. Distinguished from bugs (`02`) and methodology (`04`).

---

## DW‑1 — The hypergraph is a near-flat event store, not a higher-order structure [DESIGN WEAKNESS · CONFIDENCE: HIGH]

From `Financial_Hyperedges.jsonl`: **996/1,029 (96.8 %) hyperedges bind exactly one event**; 33 are multimodal; only 18 bind ≥3 events; mean member-event count 1.086. The "hyperedge" abstraction is realized for only ~3 % of the store. The higher-order machinery (connected components on Stage‑4 links) had only 111 links (44 of them borderline 0.70–0.73) to work with, yielding 33 composite edges. **The representation cannot demonstrate a higher-order advantage it does not structurally contain.** This is the design ceiling behind H2/H3 in `07`.

*Note on framing:* the "79.69 % bind ≥3 nodes / mean cardinality 4.33" statistic is real but counts **semantic attributes of a single event** (entities+metrics+dimensions+time), not multiple bound facts. It measures annotation richness, not higher-order linkage.

## DW‑2 — Retrieval unit and K are chosen per-architecture, guaranteeing incomparable IR metrics [DESIGN WEAKNESS → drives the confounder in 06]

Unit: chunk (Vector) / chunk+subgraph (Light) / triplet→chunk+slides (KG) / hyperedge→expanded set (Hyper). K: 5 / (mix, ~13–19) / 20 / 10. The evaluation then reports a single "@5" column across all of them. Even with BUG‑1 fixed, comparing "5 chunks" to "5 hyperedges" measures **unit compression**, not ranking skill, unless normalized to a common evidence unit (which the design never does).

## DW‑3 — Severe context-budget disparity is baked into the designs [DESIGN WEAKNESS]

Mean prompt tokens: VectorRAG 657, KG‑RAG 626, HyperGraphRAG 4,990, **LightRAG 15,038**. The generation model sees up to 23× more evidence for one system than another. Any generation-quality comparison (faithfulness, correctness, relevancy, BERTScore) is partly a comparison of context budgets. This is a design decision (each system's "natural" context), but it makes generation metrics non-attributable to the retrieval architecture.

## DW‑4 — Fixed, low retrieval budget vs a multi-quarter benchmark [DESIGN WEAKNESS]

40 % of questions require ≥2 quarterly facts (13.9 % require ≥4). With multi-quarter facts fragmented across singleton quarterly hyperedges (DW‑1), a small fixed K cannot assemble a full-year answer. This is an intrinsic mismatch between the representation (fragmented) and the task (trajectory reasoning), independent of ranking.

## DW‑5 — Per-architecture generation prompts (not a single shared prompt) [DESIGN WEAKNESS]

Each pipeline ships its own generation system prompt (VectorRAG "financial analyst… state evidence does not contain the answer"; HyperGraphRAG "state that evidence is insufficient" + JSON schema; etc.). They share intent but differ in wording and output format (HyperGraphRAG demands JSON, then regex-extracts). Prompt wording measurably affects abstention behavior, which RAGAS Answer Relevancy punishes (see `05`). A shared, identical prompt is the controlled choice.

## DW‑6 — Query representation for HyperGraphRAG is a serialized LLM frame, embedded whole [DESIGN WEAKNESS]

HyperGraphRAG builds a multi-section retrieval string (intent+summary+entities+metrics+dims+period) from a Gemini pass, then BGE-encodes the whole block. This dilutes the query vector with boilerplate section headers and can drift from specific asset vocabulary (the audit's own "dense semantic miss" on 29.6 % of questions). A leaner query representation is a reasonable alternative and a cheap ablation.

## DW‑7 — Answer-relevancy-hostile output style [DESIGN WEAKNESS]

Three of four systems are instructed to explicitly flag insufficient/partial evidence. This is *good* financial practice but interacts badly with RAGAS Answer Relevancy (which then generates "what is missing?" style synthetic questions and scores ~0). The design optimizes for faithfulness at the direct expense of a headline metric — a real weakness in how success was defined, not just measured.
