# 03. Benchmark Version & Question-Level Identity Audit — APSEZ FY24

## 1. Cross-Architecture Benchmark Consistency Verification

| Verification Dimension | VectorRAG | LightRAG | Deterministic KG-RAG | Financial HyperGraphRAG | All Identical? |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Total Question Count** | 115 | 115 | 115 | 115 | **YES (100%)** |
| **Question ID Set** | `Q001`–`Q115` | `Q001`–`Q115` | `Q001`–`Q115` | `Q001`–`Q115` | **YES (100%)** |
| **Question Text Exact Match** | 115 / 115 | 115 / 115 | 115 / 115 | 115 / 115 | **YES (100%)** |
| **Ground Truth Answer Text** | 115 / 115 | 115 / 115 | 115 / 115 | 115 / 115 | **YES (100%)** |
| **Gold Evidence Pointers** | 115 / 115 | 115 / 115 | 115 / 115 | 115 / 115 | **YES (100%)** |
| **Reasoning Categories** | 115 / 115 | 115 / 115 | 115 / 115 | 115 / 115 | **YES (100%)** |

---

## 2. Verdict
- **FACT**: All four architectures were evaluated against **the exact same 115 benchmark questions, gold answers, and gold evidence definitions**. There is zero benchmark divergence or question mismatch.
