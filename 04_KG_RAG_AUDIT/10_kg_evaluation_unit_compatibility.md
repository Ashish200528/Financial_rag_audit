# 10. KG-RAG Evaluation Unit Compatibility Audit — APSEZ FY24

## 1. The Evaluation Unit Mismatch

A critical finding of this audit is why Deterministic KG-RAG scored **Recall@5 = 0.0395** and **Precision@5 = 0.1322** in Layer 1 evaluation:

```
Benchmark Evaluation Unit:
├── Atomic Text Chunks (e.g. ADANIPORTS_FY24_Q1_EC_P003_C0003)
└── Atomic Presentation Slides (e.g. ADANIPORTS-ppt_Q1-Page_15)

KG-RAG Retrieval Unit:
├── Structured Event Objects (EVENT::RAW_EVENT_000002)
└── Graph Triples (INVOLVES, MEASURES, OCCURRED_IN)
```

---

## 2. Quantitative Unit Impact on Layer 1 Metrics

1. **Evaluation Slicing at Top-5**: KG-RAG retrieves up to 20 events. However, Layer 1 evaluation evaluates strictly at $K=5$ (`top_5`). Taking only the first 5 events recovers at most 2–3 source chunks, artificially capping Recall@5 at 3.95%.
2. **Event-to-Chunk Mapping**: A single financial event often maps to a specific numerical sentence within a chunk. If a question requires 13 gold chunks, retrieving 5 discrete event nodes mathematically cannot cover all 13 source chunks, despite providing the exact numerical answer.
3. **Evidence Sufficiency Contrast**: Despite a low Recall@5 (0.0395), KG-RAG achieves **33.9% Evidence Sufficiency** and **0.8868 Faithfulness**, proving that the retrieved structured triples contain the requisite facts to answer one-third of the benchmark completely without noise.
