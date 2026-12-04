# 07. Context Quality & Diagnostics Audit — APSEZ FY24

## 1. Layer 2 Context Quality Distribution ($N=115$)

| Architecture | Useful Chunks (Mean) | Partially Useful Chunks | Irrelevant Noise Chunks | Redundancy Count |
| :--- | :---: | :---: | :---: | :---: |
| **VectorRAG** | 1.35 | 1.55 | **2.15** | 0.62 |
| **LightRAG** | 2.47 | 3.15 | **6.33** | 1.70 |
| **Deterministic KG-RAG** | 2.00 | 1.00 | **0.00** | 0.00 |
| **Financial HyperGraphRAG** | **3.20** | **1.80** | **0.00** | 0.20 |

---

## 2. Key Diagnostic Findings
- **Financial HyperGraphRAG and KG-RAG deliver 0.00 irrelevant noise chunks**, eliminating distracting out-of-topic text.
- **LightRAG suffers from massive irrelevant noise (6.33 chunks/query)** due to broad graph neighborhood traversal.
- **VectorRAG contains 2.15 irrelevant noise chunks/query** due to dense text similarity collisions.
