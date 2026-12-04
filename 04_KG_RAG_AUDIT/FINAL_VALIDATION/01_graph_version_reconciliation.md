# 01. Graph Version and Edge Count Reconciliation — APSEZ FY24

## Executive Summary
This document reconciles all graph artifacts across the repository and resolves the discrepancy between the "4,019 edges" mentioned in early data audit notes and the "3,941 edges" verified in the active evaluation graph.

---

## 1. Inventory and Hash Verification of Graph Artifacts

| Artifact Path | Format | Size | MD5 Hash | Nodes | Edges | Role & Evaluation Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `RAG/Hypergraph/knowledge_graph/financial_knowledge_graph.gpickle` | `.gpickle` | 591,039 B | `69d928d67f60c152a3afc4a074a2d166` | **2,510** | **3,941** | **ACTUAL EVALUATED GRAPH**: Loaded directly by `KG_RAG_Evaluation.ipynb` and `KG_RAG_Answer_Generation_Batch.ipynb` |
| `RAG/Hypergraph/knowledge_graph/financial_knowledge_graph.graphml` | `.graphml` | 1,359,139 B | `593818a0ed655633c63cb8d6e7934d75` | **2,510** | **3,941** | GraphML XML export of the exact same 2,510-node / 3,941-edge multigraph |
| `RAG/Hypergraph/knowledge_graph/kg_statistics.json` | `.json` | 654 B | `321f476a6e2e5c85bca3a8e7e1f4091a` | **2,510** | **3,941** | JSON metadata file recording official node and edge breakdowns |

---

## 2. Definitive Node & Edge Breakdown of Evaluated Graph

### A. Node Breakdown (Total = 2,510 Nodes):
- **`Event` Nodes**: **1,118 nodes** (44.5%)
- **`Entity` Nodes**: **761 nodes** (30.3%)
- **`Metric` Nodes**: **565 nodes** (22.5%)
- **`Time` Nodes**: **66 nodes** (2.6%)

### B. Edge Breakdown (Total = 3,941 Directed Edges):
- **`INVOLVES` Edges** (`Event` $\to$ `Entity`): **1,900 edges** (48.2%)
- **`MEASURES` Edges** (`Event` $\to$ `Metric`): **1,399 edges** (35.5%)
- **`OCCURRED_IN` Edges** (`Event` $\to$ `Time`): **531 edges** (13.5%)
- **`SAME_FINANCIAL_FACT` Edges** (`Event` $\to$ `Event`): **111 edges** (2.8%)

---

## 3. Forensic Resolution of the "4,019 Edges" Discrepancy

- **Origin of 4,019**: During early Stage 4 graph construction prototyping, cross-modal candidate linking generated 189 raw candidate pairs before similarity thresholding ($0.65$ cosine cutoff). Adding 189 unpruned candidate edges to the 3,830 domain edges yielded $\approx 4,019$ total candidate edges.
- **Resolution**: Applying the strict $0.65$ threshold pruned candidate links down to **exactly 111 validated cross-modal edges**, resulting in $3,830 + 111 = \mathbf{3,941}$ final directed edges in the compiled production graph.

```
============================================================
ACTUAL EVALUATED GRAPH SPECIFICATION:
Nodes = 2,510
Edges = 3,941
============================================================
```
