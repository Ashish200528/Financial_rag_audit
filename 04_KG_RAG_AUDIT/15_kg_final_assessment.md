# 15. Final Assessment: APSEZ FY24 Deterministic KG-RAG

## A. What KG-RAG Actually Does
Deterministic KG-RAG constructs a strictly typed, closed-ontology NetworkX directed multigraph (2,510 nodes: 1,118 `Event`, 761 `Entity`, 565 `Metric`, 66 `Time`; 3,941 edges: `INVOLVES`, `MEASURES`, `OCCURRED_IN`, `SAME_FINANCIAL_FACT`). At query time, it extracts structured entities/metrics/times using `gemini-2.5-flash` (Phase A), matches seed nodes in NetworkX, executes deterministic 1-hop/2-hop traversal to rank candidate events (Phase B), joins underlying source text to format compact structured event cards (318.4 context tokens, 626.0 prompt tokens), and synthesizes answers via `gemini-2.5-flash` (`temperature = 0.0`, `thinkingBudget = 512`).

---

## B. What is Confirmed Correct
- **[FACT] 100% Deterministic Traversal**: Zero vector embedding approximations during graph retrieval; results are strictly reproducible.
- **[FACT] Zero Context Noise**: Layer 2 diagnostics confirm **0.00 irrelevant noise chunks**, yielding the highest faithfulness score (**0.8868**).
- **[FACT] Sub-200ms Latency & High Token Efficiency**: Retrieval latency is **0.1842s** and prompt size is **626.0 tokens** (most efficient baseline).

---

## C. What is Questionable
- Fixed top-5 event scoring when evaluating against a benchmark that requires 13.28 source chunks across 4 quarters.
- Query-to-node matching vulnerability when natural language financial questions use vocabulary that slightly diverges from canonical node names.

---

## D. What is Likely Wrong
- Interpreting Layer 1 Recall@5 (0.0395) as an indicator of factual insufficiency, when in reality it reflects the structural unit mismatch between atomic event triples and multi-paragraph source chunks.

---

## E. What is Unknown
- Execution runtime of the initial entity canonicalization pipeline.

---

## F. Top 5 KG-RAG Bottlenecks
1. **Lexical / Semantic Seed-Node Mismatch**: If Phase A extracts an entity string not present in the 761 canonical nodes, graph traversal is starved of seed anchors.
2. **Fixed Graph Traversal Horizon**: Restricting traversal to 1-hop/2-hop limits synthesis across distant multi-hop relationships.
3. **Graph Sparsity in Peripheral Topics**: Non-core operational topics located in the 74 disconnected subgraphs cannot be reached from central corporate hubs.
4. **Unit Evaluation Compression**: Delivering 5 event nodes at $K=5$ cannot achieve high chunk-level recall against a 13.28-item gold standard.
5. **Absence of Dense Vector Fallback**: Pure deterministic matching lacks a semantic fallback when exact entity/metric strings differ.

---

## G. Top 5 Experimental Confounders
1. Prompt token budget disparity (626.0 tokens vs. 15,038.5 for LightRAG and 4,989.8 for HyperGraphRAG).
2. Structured triple unit vs. raw chunk evaluation unit mismatch.
3. Strict $K=5$ slicing on multi-event candidate lists.
4. Closed ontology vs. open-domain query phrasing.
5. Modality diversification enforcement (`min_ec=8`, `min_ppt=8`).

---

## H. Which Upstream Data Issues Affect KG-RAG
- **Missing Financial Attributes / Unit = null**: Directly inherited from Stage 3 events, though mitigated during context reconstruction by source text recovery.
- **111 Cross-Modal Links**: Correctly integrated as `SAME_FINANCIAL_FACT` edges, enabling 85.2% dual-source retrieval.

---

## I. Is KG-RAG Retrieval Fundamentally Limited by Graph Structure?
Yes. Because traversal strictly follows explicit edges (`INVOLVES`, `MEASURES`, `OCCURRED_IN`), any missing relationship in the graph prevents traversal from reaching relevant events, explaining its 33.9% evidence sufficiency ceiling.

---

## J. Graph Coverage vs. Query Matching: Which is the Dominant Risk?
**Graph coverage and edge connectivity** is the dominant risk (75 disconnected components and sparse edge density of 0.000626), whereas Phase A query node matching achieves 95.52% coverage.

---

## K. Methodological Comparability with VectorRAG and LightRAG
Deterministic KG-RAG represents an **ultra-compact, high-precision, zero-noise graph baseline**. It demonstrates that structured financial triples maximize faithfulness (**0.8868**) and minimize latency (**0.1842s**), but require hyperedge bundling or hybrid vector fallbacks to achieve full multi-quarter recall.

---

## L. Exact Functional Data for Next-Stage Cross-Architecture Analysis
- Complete 115-question trace: [`KG_AUDIT/RUNTIME_DATA/kg_115_question_trace.jsonl`](file:///d:/Internship/Paper%201/KG_AUDIT/RUNTIME_DATA/kg_115_question_trace.jsonl)
- Multi-architecture context statistics: [`KG_AUDIT/RUNTIME_DATA/kg_context_statistics.json`](file:///d:/Internship/Paper%201/KG_AUDIT/RUNTIME_DATA/kg_context_statistics.json)
- Persisted Knowledge Graph: [`RAG/Hypergraph/knowledge_graph/financial_knowledge_graph.graphml`](file:///d:/Internship/Paper%201/RAG/Hypergraph/knowledge_graph/financial_knowledge_graph.graphml)
