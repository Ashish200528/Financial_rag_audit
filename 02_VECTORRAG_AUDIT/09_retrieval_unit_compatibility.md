# 09. Retrieval-Unit Compatibility Audit — APSEZ FY24

## 1. The Methodological Unit Incompatibility Problem

A central finding of this forensic audit is the structural misalignment between the **Benchmark Evaluation Unit** and the **VectorRAG Retrieval Unit**:

```
Benchmark Gold Standard:
├── 4-Quarter Trajectory (Q1, Q2, Q3, Q4)
├── Multimodal Evidence (Earnings Call Transcripts + Presentation Slides)
└── Atomic Gold Set Size: Mean = 13.28 distinct evidence objects

VectorRAG Retrieval Output:
└── Fixed Top-K (K = 5 individual text chunks / slides)
```

---

## 2. Impact on Precision@K and Recall@K

1. **Recall@5 Penalization**: Even if VectorRAG retrieves 5 perfectly relevant, essential slides covering Q1–Q4, its Recall@5 is capped at $\frac{5}{13.28} = 0.376$.
2. **Precision@5 Asymmetry**: If VectorRAG retrieves a dense presentation slide that contains facts answering 4 quarters simultaneously, it receives a single hit credit ($1/5 = 0.20$ precision), even though the slide provided 80% of the required factual content.
3. **Hyperedge vs. Chunk Asymmetry**: Higher-order hyperedges bundle 5–10 linked cross-modal facts into a single retrieval unit, allowing HyperGraphRAG to deliver 15–20 facts within top-5 retrieval, while VectorRAG delivers at most 5 chunks.
