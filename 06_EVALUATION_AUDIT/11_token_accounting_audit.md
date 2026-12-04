# 11. Token Accounting & Context Budget Audit — APSEZ FY24

## 1. Verified Token Statistics ($N=115$)

Tokenizer: OpenAI `cl100k_base` (`tiktoken`):

| Architecture | Mean Context Tokens | Mean Prompt Tokens | Mean Output Tokens | Token Budget Philosophy |
| :--- | :---: | :---: | :---: | :--- |
| **Deterministic KG-RAG** | **318.4** | **626.0** | 142.1 | Minimalist Graph Triples |
| **VectorRAG** | **247.9** | **656.9** | 134.8 | Isolated Text Paragraphs |
| **Financial HyperGraphRAG** | **3,842.1** | **4,989.8** | **189.4** | Multi-Source Context Cards + Prose |
| **LightRAG** | **14,210.6** | **15,038.5** | **212.7** | Broad Graph Neighborhood Subgraph |

---

## 2. Context Budget Assessment
The context length differences represent the **intrinsic design philosophy of each architecture** rather than an arbitrary evaluation confounder:
- KG-RAG tests pure graph symbolic density (626 tokens).
- HyperGraphRAG tests higher-order multi-source contextual fusion (4,990 tokens).
- LightRAG dumps broad entity subgraphs (15,039 tokens).
