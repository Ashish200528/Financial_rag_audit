# 10. Standardized Retrieval & End-to-End Latency Audit — APSEZ FY24

## 1. Latency Boundary Decomposition

| Architecture | Standardized Retrieval Latency | Generation API Latency (Gemini 2.5 Flash) | Total End-to-End Latency |
| :--- | :---: | :---: | :---: |
| **Deterministic KG-RAG** | **0.1842s (Fastest)** | ~8.50s | **8.68s** |
| **VectorRAG** | **0.3502s** | ~8.90s | **9.25s** |
| **LightRAG** | **0.4285s** | ~14.20s | **14.63s** |
| **Financial HyperGraphRAG** | **0.4573s** | ~9.80s | **10.26s** |

---

## 2. Key Telemetry Findings
- Deterministic KG-RAG executes in **0.1842 seconds** because BFS 1-hop subgraph extraction over in-memory adjacency lists incurs zero neural network overhead.
- Financial HyperGraphRAG executes dense retrieval in **0.4573 seconds** (BGE query encoding + FAISS inner-product search).
