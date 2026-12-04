# 17. Final Assessment: APSEZ FY24 VectorRAG Pipeline

## A. What VectorRAG Actually Does
VectorRAG performs dense semantic retrieval using `BAAI/bge-large-en-v1.5` over two isolated in-memory vector databases (679 transcript chunks and 295 presentation slides). For any query, it retrieves Top-5 from transcripts and Top-5 from slides, globally sorts the 10 candidates by cosine similarity, and passes the Top-5 overall chunks (656.9 prompt tokens) to `gemini-2.5-flash` (`temperature=0.1`) for grounded synthesis.

---

## B. What is Confirmed Correct
- Correct BGE query prefixing (`"Represent this sentence for searching relevant passages: "`).
- Exact mathematical equivalence to `IndexFlatIP` via normalized dot products.
- Zero row-shift or ID-transposition errors across all 974 vectors.
- Faithful LLM answer generation (`Faithfulness = 0.8532`, `BERTScore F1 = 0.8528`).

---

## C. What is Questionable
- Fixed evidence budget ($K=5$) on a benchmark where 100% of questions require an average of 13.28 evidence items across 4 quarters.
- Comparing a 656.9-token VectorRAG context against a 4,989.8-token HyperGraphRAG context.

---

## D. What is Likely Wrong
- Using standard RAGAS Answer Relevancy without abstention masking, causing 58 legitimate, grounded partial-answer abstentions to score `0.0`.

---

## E. What is Unknown
- Per-query generation token latency logs from the original Colab run.

---

## F. Top 5 VectorRAG Bottlenecks
1. **Severe Evidence Capacity Deficit ($K=5$ vs. 13.3 Required)**: Mathematically limits Recall to $\le 37.6\%$.
2. **Cross-Quarter Semantic Dispersion**: Dense query embedding matches 1 or 2 quarters, missing the remaining 2 quarters.
3. **No Post-Retrieval Context Expansion**: Unlinked chunks fail to recover adjacent conversational context or linked slides.
4. **Information Asymmetry**: Presentation slides contain ~7.8x more text than transcript chunks, creating uneven context distribution.
5. **Absence of Hybrid BM25 / Keyword Retrieval**: Pure dense cosine fails on exact quarterly numerical identifiers without strong semantic context.

---

## G. Top 5 Experimental Confounders
1. Context token disparity (656.9 vs. 4,989.8 tokens).
2. Atomic chunk retrieval vs. composite hyperedge retrieval at identical $K=5$.
3. RAGAS Answer Relevancy penalty on conservative abstentions.
4. Unconstrained candidate pooling vs. entity-grounded candidate subgraph extraction.
5. Multi-modal benchmark design inherently favoring structured multi-modal graph representations.

---

## H. Impact of Upstream Data Issues on VectorRAG
- **13.28 Avg Evidence Items**: **Directly causes VectorRAG's 10.51% recall ceiling**.
- **Missing Financial Attributes in Events**: **No effect** on VectorRAG (VectorRAG indexes raw text, not extracted events).
- **Unit Normalization to Null**: **No effect** on VectorRAG (VectorRAG reads raw un-normalized slide/transcript prose).
- **Presentation Chart Dropout**: **Minor effect** (affects visual slides where text tables were incomplete).

---

## I. Methodological Trustworthiness
The reported VectorRAG results are **technically correct and reproducible for the exact configuration evaluated ($K=5$, cl100k prompt tokens=656.9)**, but should be interpreted as a **constrained fixed-chunk baseline** rather than an upper bound on what dense retrieval could achieve with larger context budgets ($K=15$ or $K=20$).

---

## J. What Must Be Fixed Before Definitive Comparison
- Evaluate VectorRAG at equal context token budgets ($K=15$ or $K=20$) to match HyperGraphRAG's ~4,000–5,000 token context.
- Implement abstention-aware Answer Relevancy scoring.

---

## K. Recommended Diagnostic Experiment
- **Top-$K$ Scaling Diagnostic**: Re-evaluate VectorRAG across $K \in \{5, 10, 15, 20, 25\}$ to measure the exact point where evidence sufficiency saturates.
