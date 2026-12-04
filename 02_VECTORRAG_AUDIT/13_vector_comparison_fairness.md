# 13. Controlled Baseline Comparison Audit — APSEZ FY24

## 1. Controlled Experimental Variables Across RAG Baselines

To evaluate whether the comparative benchmark results between VectorRAG, LightRAG, KG-RAG, and Financial HyperGraphRAG are methodologically fair, we audit the controlled variables:

| Experimental Parameter | VectorRAG | LightRAG | Deterministic KG-RAG | Financial HyperGraphRAG | Controlled? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Benchmark Questions ($N=115$)** | Identical 115 questions | Identical 115 questions | Identical 115 questions | Identical 115 questions | **YES** |
| **Underlying Source Corpus** | 679 EC + 295 PPT (974 items) | 679 EC + 295 PPT (974 items) | 679 EC + 295 PPT (974 items) | 679 EC + 295 PPT (974 items) | **YES** |
| **Generation LLM** | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | `gemini-2.5-flash` | **YES** |
| **Generation Temperature** | `0.1` | `0.1` | `0.1` | `0.1` | **YES** |
| **Evaluation Metrics & Judge** | Standardized 5-Layer Harness | Standardized 5-Layer Harness | Standardized 5-Layer Harness | Standardized 5-Layer Harness | **YES** |
| **Embedding Model** | `BAAI/bge-large-en-v1.5` | OpenAI `text-embedding-3-small` | N/A (Graph Traversal) | `BAAI/bge-large-en-v1.5` | **PARTIAL** |
| **Retrieval Unit** | Individual Text Chunks | Entity / Community Summaries | Subgraph Triples | Higher-Order Hyperedges | **UNEVEN** |
| **Retrieved Context Budget (Mean Prompt Tokens)** | **656.9 tokens** | **15,038.5 tokens** | **626.0 tokens** | **4,989.8 tokens** | **UNEVEN** |

---

## 2. Key Methodological Confounders

1. **Context Window & Information Density Disparity**:
   - VectorRAG provides only **656.9 prompt tokens** on average, whereas HyperGraphRAG provides **4,989.8 tokens** (7.6x more context) and LightRAG provides **15,038.5 tokens** (22.9x more context).
   - *Impact*: VectorRAG's lower generation performance is largely a direct consequence of a restricted context budget rather than generator failure.
2. **Retrieval Unit Bundling**:
   - HyperGraphRAG retrieves composite hyperedges that each contain 5–10 interconnected cross-modal facts. VectorRAG retrieves raw, unlinked text chunks. Comparing them at $K=5$ measures unit compression rather than retrieval ranking capability.
