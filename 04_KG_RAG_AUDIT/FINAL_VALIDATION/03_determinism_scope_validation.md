# 03. Determinism Scope Validation — APSEZ FY24

## 1. Clarification of "100% Deterministic" Scope

The claim that KG-RAG is "100% deterministic" is **true for graph construction and graph retrieval**, but must be properly delineated across the four pipeline phases:

```
[User Question]
      │
      ▼  (Phase A: LLM-Based)
[Structured Query JSON] ───► Probabilistic (Gemini 2.5 Flash, temp=0.0)
      │
      ▼  (Phase B: 100% Deterministic)
[Seed Matching & Graph Traversal] ───► Deterministic (NetworkX In-Memory Traversal)
      │
      ▼  (Phase C: 100% Deterministic)
[Context Reconstruction] ───► Deterministic (String formatting of structured triples & text)
      │
      ▼  (Phase D: LLM-Based)
[Final Answer Generation] ───► Probabilistic (Gemini 2.5 Flash, temp=0.0)
```

---

## 2. Precise Phase-by-Phase Determinism Table

| Pipeline Phase | Component | Execution Engine | Classification | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Offline** | Graph Compilation | Python / NetworkX | **100% DETERMINISTIC** | Rule-based canonicalization and edge insertion. Zero probabilistic models used during graph assembly. |
| **Phase A** | Query Understanding | `gemini-2.5-flash` | **LLM-BASED** | Converts free-form natural language questions into structured query JSON (`entities`, `metrics`, `time_periods`). Runs at `temperature = 0.0` for maximum consistency, but remains an LLM inference step. |
| **Phase B** | Seed Matching & Traversal | NetworkX `MultiDiGraph` | **100% DETERMINISTIC** | Exact string matching of seed nodes, deterministic 1-hop edge traversal, deterministic set-intersection scoring, and stable sorting. Zero vector embeddings or ANN approximations. |
| **Phase C** | Context Reconstruction | Python Template Engine | **100% DETERMINISTIC** | Deterministic string formatting joining graph triples with underlying source text. |
| **Phase D** | Answer Synthesis | `gemini-2.5-flash` | **LLM-BASED** | Synthesizes retrieved context into final natural language answers (`temperature = 0.0`, `thinkingBudget: 512`). |

### Audit Rule:
In all documentation, refer to the system as **"Deterministic Graph Traversal KG-RAG"** to accurately convey that retrieval is deterministic while query parsing and answer generation utilize LLMs.
