# 01 — Complete System Map (Phases 1–3)

Reconstructed strictly from executed code, persisted artifacts, and runtime traces. Counts verified directly against the files unless marked otherwise.

## 0. Target & global configuration [FACT]

- **Subject / period:** Adani Ports & SEZ (APSEZ), FY24 (Q1–Q4). Benchmark N = **115** questions.
- **Generation model (all four):** Vertex AI `gemini-2.5-flash`, batch API, `temperature=0.0`, `thinkingBudget=512`. (`system_configurations.json`; `run_stage6c` uses `maxOutputTokens=2048`, config says `4096` — see `02`.)
- **Retrieval embedding:** `BAAI/bge-large-en-v1.5` (1024‑d) for VectorRAG & HyperGraphRAG; **LightRAG uses a different model** (768‑d Vertex `text-embedding-004` per LightRAG audit / OpenAI `text-embedding-3-small` per VectorRAG audit — the two prior docs disagree; UNKNOWN which is correct); KG‑RAG uses none (graph traversal).
- **RAGAS judge:** `gemini-2.5-flash`. RAGAS embedding for HyperGraphRAG = `bge-small-en-v1.5` (`run_stage7c` line 31).

## 1. End-to-end dependency graph

```
RAW CORPORA
  APSEZ FY24 transcripts (679 chunks) ─┐
  APSEZ FY24 slides      (295 slides) ─┴─► ADANIPORTS_Master_Corpus.jsonl (974 records)
        │                                        │
        ▼ (event extraction, Gemini)             ├────────────► VectorRAG path
  Transcript_Annotated_Financial_Events.jsonl (592)             (embed 974 → top-5)
  PPT_Annotated_Financial_Events.jsonl        (526)             │
        │  (1,118 events total; 2 PPT dupes dropped)            ├────────────► LightRAG path
        ▼ (Stage-4 cross-modal linking, cosine ≥0.70)          │   (graphml + vector DB, mix mode)
  relationships_threshold_070.jsonl (111 links)                │
        │                                                       ├────────────► KG-RAG path
        ├──────────────────────────────► financial_kg.graphml  │   (2,510 nodes / 3,941 edges, 1-hop, top-20)
        │                                                       │
        └──► Stage6A construct ─► Financial_Hyperedges.jsonl (1,029)
                                    │
                                  Stage6B index ─► hyperedge_embeddings.npy (1029×1024)
                                                    financial_hypergraph.index (FAISS IndexFlatIP)
                                                    hyperedge_metadata_mapping.json
                                    │
                                  Stage6C benchmark (k=10 retrieval + Gemini 2-pass) ─► system_outputs_hypergraphrag.jsonl
        │
BENCHMARK (benchmark_metadata.jsonl / ADANIPORTS_Final_Benchmark.txt, N=115, gold chunks+slides)
        │
        ▼  per-architecture evaluation (NOT one shared harness — see below)
  evaluation_results_{vectorrag,lightrag,kgrag,hypergraphrag}.jsonl
        │
        ▼  aggregation
  official_four_architecture_metrics.{json,csv}  +  12_recomputed_results.json (paired stats)
```

**Important structural fact [FACT]:** there is **no single "Universal 5‑Layer Evaluation Harness"** in the source code, despite the dependency map naming one. Each architecture is evaluated by its own code path: HyperGraphRAG by `Stage7_Layer1..4` scripts; KG‑RAG by `KG_RAG_Evaluation.ipynb`; VectorRAG & LightRAG by RAGAS cells inside their own notebooks. The `evaluation_results_*.jsonl` files are those per-pipeline outputs concatenated into a shared schema. This is the origin of most comparability problems in `05`/`06`.

## 2. Per-stage table

| Stage | Input | Output | Schema (key fields) | Code | Model / params | Provenance | Failure modes |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Corpus | raw EC/PPT | `Master_Corpus.jsonl` (974) | `chunk_id, text, metadata` | preprocess nb (not in handoff) | — | chunk/slide IDs | 35.6% transcript chunks <100 chars; 15 flattened tabular slides >3k chars |
| Event extraction | corpus | 592 + 526 events | `event_id, description, financial_attributes` | extraction nb (not in handoff) | Gemini | `chunk_id`/`slide_id` | 14.2% transcript / 5.9% PPT events drop numeric values; 63.1% slides → NO_EVENT |
| Cross-modal link | events | 111 links | pairwise `≥0.70` | Stage4 (not in handoff) | BGE cosine | event pairs | 44/111 links in 0.70–0.73 (topical, not equivalence); candidate space capped by Stage-3 alignment |
| Hyperedge build | events+links | `Financial_Hyperedges.jsonl` (1,029) | `hyperedge_id, member_events, semantic{entities,metrics,...}, evidence{chunk_ids,slide_ids}` | `run_stage6a` | connected components | member events, chunk/slide ids | **996/1029 singletons**; only 33 multimodal |
| Index | hyperedges | `.index`, `.npy`, mapping | 1029×1024 float32, `IndexFlatIP` | `run_stage6b` | BGE-large, L2-norm | FAISS row → hyperedge | serialization text quality |
| Benchmark | — | 115 Q | `question, ground_truth_answer, provenance{source_chunks,linked_slides}` (.txt) / `gold_chunk_ids,gold_slide_ids` (.jsonl) | Synthetic QA Generator7 (not in handoff) | Gemini | gold chunk/slide ids | 100% multi-hop cross-modal, 0 single-fact (benchmark bias) |
| Retrieval (per arch) | Q + index | retrieved units | arch-specific | see §3 | see §0 | per-arch id scheme | K & unit differ across arch |
| Generation | Q + context | answers | `generated_answer` | per arch | Gemini `temp 0.0` | — | regex answer extraction (HyperGraphRAG), abstention wording |
| Eval L1 (IR) | gold vs retrieved | P/R/HR/MRR | `layer1{precision_at_k,...}` | per arch (**divergent** — see `05`) | none | — | **HyperGraphRAG omits top-k truncation** |
| Eval L3 (gen) | ans vs gold | faith/rel/corr | `layer3{...}` | RAGAS (Vec/Light/Hyper) / LLM-judge (KG) | Gemini | — | RAGAS relevancy 0.00 on abstention; KG different engine |
| Semantic | ans vs gold | BERTScore, BGE cos | `deterministic_semantic_evaluation` | per arch | DeBERTa-v3-large / BGE-large | — | number-insensitive |
| Aggregate | eval files | official metrics + stats | macro means, paired t/Wilcoxon | audit scripts | — | per-question → macro | mixed provenance folded into one table |

## 3. The four architectures (reconstructed from code)

**VectorRAG** — `Vector Rag Pipeline (Gemini).ipynb`.
INPUT question → **dual dense search** (transcript pool + PPT pool each top-5, BGE-large cosine) → global sort → **top-5 chunks** (`scored_candidates[:5]`) → own analyst prompt (with abstention clause) → Gemini. Eval: universal IR @5 with a slide-ID normalization regex (`FY24_Q\d_PPT_S0*(\d+)`→Page); **RAGAS** (`ragas==0.2.10`) for L3. Retrieval unit = atomic chunk. Precision denom = 5. Mean prompt tokens 656.9.

**LightRAG** — `LightRAG Evaluation (Layer 1).ipynb` + `lightrag/` library.
INPUT question → **`mix` mode** (entity/relation + chunk vector retrieval over a GraphML KG) → large 1,200-token chunks + subgraph → own prompt → Gemini. Eval: universal IR @5 (`retrieved_list[:k]`); **RAGAS** for L3. Retrieval unit = chunk+subgraph; ~13–19 raw units before the @5 truncation. Mean prompt tokens **15,038.5** (23× VectorRAG). Embedding model differs (768‑d).

**Deterministic KG‑RAG** — `KG_RAG_Evaluation.ipynb`.
INPUT question → Gemini query understanding → seed-node match into NetworkX KG (2,510 nodes / 3,941 edges) → **1-hop traversal, top‑20 events** → events → (chunk_id + linked_slide_ids) in rank order → own prompt → Gemini. Eval: **genuine universal `calculate_universal_ir_metrics`** with `deduped[:k]` truncation (the cleanest of the four); **LLM‑as‑judge** for L3 (`evaluation_version v2.0`). Precision denom = 5 (truncated from 20). Mean prompt tokens 626.0. Lowest latency (0.184s).

**Financial HyperGraphRAG** — `run_stage6c_full_benchmark.py` + `Stage7_Layer1..4`.
INPUT question → **Pass‑1 Gemini query understanding** → retrieval representation string → BGE-large encode → **FAISS `k=10`** ("`k=10 frozen depth`") → 10 hyperedges → **unpack all member events → union of chunk_ids + slide_ids (dedup, no truncation)** → context cards → **Pass‑2 Gemini** (own prompt with "state that evidence is insufficient" clause, JSON `{answer,confidence}`, regex-parsed). Eval L1 = **Precision@10/Recall@10 over the whole expanded set** (`run_stage7a`), relabeled "@5" downstream. L3 = **RAGAS** with `bge-small` embeddings. Retrieval unit = hyperedge → ~14 expanded units. Mean prompt tokens 4,989.8; latency 0.457s.

## 4. Assumptions & provenance gaps [UNKNOWN]

- The corpus-preprocess, event-extraction, Stage‑4 linking, KG-build, and benchmark-generation scripts are **not in the handoff** (`MISSING_AND_AMBIGUOUS.md` claims "0 missing" — not accurate for reproducibility). Their outputs are present, so downstream is verifiable; the transforms themselves are not.
- `ADANIPORTS_FY24_Transcript_Only.jsonl` / `PPT_Only.jsonl` (consumed by HyperGraphRAG evidence recovery and the gold `orig2full` mapping) are **not in `08_DATA`**, so HyperGraphRAG's chunk-level gold matching cannot be fully re-executed from the handoff alone.
