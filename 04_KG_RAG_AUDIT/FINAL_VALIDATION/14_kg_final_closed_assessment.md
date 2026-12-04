# 14. Final Closed Forensic Assessment: APSEZ FY24 Deterministic KG-RAG

## A. What KG-RAG Actually Does
Deterministic KG-RAG compiles a closed-ontology NetworkX directed multigraph (**2,510 nodes: 1,118 `Event`, 761 `Entity`, 565 `Metric`, 66 `Time`; 3,941 directed edges: 1,900 `INVOLVES`, 1,399 `MEASURES`, 531 `OCCURRED_IN`, 111 `SAME_FINANCIAL_FACT`**). At query time, it extracts structured entities/metrics/times via `gemini-2.5-flash` (Phase A), matches seed nodes in NetworkX, executes **100% deterministic 1-hop traversal and set-intersection scoring** (Phase B) to rank candidate events, joins underlying source text to format compact structured event cards (**318.4 context tokens, 626.0 prompt tokens**), and synthesizes answers via `gemini-2.5-flash` (`temperature = 0.0`, `thinkingBudget: 512`).

---

## B. Exact Evaluated Graph Version
- **File**: `RAG/Hypergraph/knowledge_graph/financial_knowledge_graph.gpickle`
- **MD5**: `69d928d67f60c152a3afc4a074a2d166`
- **Nodes**: Exactly **2,510**
- **Edges**: Exactly **3,941** (resolving the previous 4,019 candidate-edge reference).

---

## C. Exact Event Version
- **Total Ingested Events**: Exactly **1,118** (1,117 annotated financial events + 1 administrative slide notice).

---

## D. Exact Retrieval Process
- 100% Deterministic NetworkX 1-hop traversal from matched seeds, multi-factor overlap scoring, and modality diversification (`top_k=20`, `min_ec=8`, `min_ppt=8`). Zero vector embeddings or ANN approximations.

---

## E. Exact Query Interpretation Process
- Phase A LLM query parsing via `gemini-2.5-flash` (`temperature = 0.0`), achieving **95.52% query element match coverage** and **88.70% question-level seed match rate**.

---

## F. Exact Context Construction Process
- Formats structured event cards containing relational triples and joins underlying source text (Mean context tokens = **318.4**, Mean prompt tokens = **626.0**).

---

## G. Exact Evaluation Process
- Standardized 5-Layer evaluation: Layer 0 (QU), Layer 1 (Universal IR), Layer 2 (Financial Diagnostics), Layer 2B (Sufficiency), Layer 3 (RAGAS / BERTScore), Layer 4 (Engineering Telemetry).

---

## H. Confirmed Strengths
1. **Highest Observed Faithfulness**: **0.8868** (zero irrelevant context noise).
2. **Fastest Standardized Retrieval Latency**: **0.1842 seconds** (in-memory NetworkX execution).
3. **Most Compact Token Footprint**: **626.0 prompt tokens** (24x smaller than LightRAG).
4. **100% Deterministic & Reproducible Traversal**: Zero embedding drift or stochastic retrieval.

---

## I. Confirmed Weaknesses
1. **1-Hop Traversal Horizon Bottleneck**: In 67.83% of questions, gold events lay beyond the 1-hop horizon, capping observed sufficiency at **33.9%**.
2. **Lexical Seed Matching Fragility**: In 11.30% of questions, extracted query strings failed to match canonical node IDs.
3. **Graph Sparsity**: 75 weakly connected components prevent cross-topic reasoning from central hubs.

---

## J. Strong Hypotheses
- Multi-hop traversal (2-hop/3-hop) or hyperedge composition will substantially increase evidence sufficiency by connecting distant multi-quarter nodes.

---

## K. Unsupported Assumptions Removed
- Removed: *"Structured graph triples eliminate hallucination"* $\to$ Corrected to: *"Achieved the highest observed Faithfulness score (0.8868)."*
- Removed: *"33.9% evidence sufficiency ceiling"* $\to$ Corrected to: *"Observed evidence sufficiency rate under the evaluated 1-hop configuration."*
- Removed: *"Graph coverage is the dominant risk"* $\to$ Corrected to: *"Traversal horizon limitation (67.83%) is the dominant retrieval bottleneck; 96.52% of questions have gold events in the graph."*

---

## L. Remaining Unknowns
- Wall-clock runtime of the initial entity canonicalization pipeline.

---

## M. Most Likely Causes of Low Recall@5 (0.0395)
- Structural evaluation unit mismatch: evaluating 5 atomic event nodes against an average of 13.28 required document chunks across 4 quarters.

---

## N. Most Likely Causes of High Faithfulness (0.8868)
- Complete absence of irrelevant context noise (0.00 chunks) and explicit binding of quantitative values to metric/quarter nodes.

---

## O. Dominant Bottleneck Verdict
- **Traversal Horizon (67.83%)** is the primary operational bottleneck, not graph coverage (3.48%) or candidate ranking (0.00%).

---

## P. Standardized Latency Scope
- The **0.1842s latency** is measured strictly at the retrieval stage (in-memory NetworkX traversal). End-to-end latency including LLM generation averages **7.03s**.

---

## Q. Comparability Verdict
- Deterministic KG-RAG is **methodologically verified, fully audited, and closed**. It provides the high-precision, zero-noise graph baseline for cross-architecture comparison against VectorRAG, LightRAG, and Financial HyperGraphRAG.

```
================================================================================
KG-RAG FORENSIC AUDIT CLOSED — READY FOR CROSS-ARCHITECTURE ANALYSIS
================================================================================
```
