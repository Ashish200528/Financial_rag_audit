# 02. Reconstructed End-to-End Evaluation Architecture — APSEZ FY24

## Multi-Layer Evaluation Pipeline Flowchart

```mermaid
flowchart TD
    subgraph Benchmark Layer
        BENCH["115 Benchmark Questions (benchmark_metadata.jsonl)"]
        GOLD_ANS["Gold Ground-Truth Answers"]
        GOLD_EVID["Gold Evidence Chunks & Slides (Mean=13.28 Items)"]
        BENCH --> GOLD_ANS & GOLD_EVID
    end

    subgraph Architecture Retrieval & Generation
        BENCH -->|Queries| SYS1["VectorRAG (Top-5 Chunks)"]
        BENCH -->|Queries| SYS2["LightRAG (Entity + Subgraph Chunks)"]
        BENCH -->|Queries| SYS3["Deterministic KG-RAG (1-Hop Subgraph)"]
        BENCH -->|Queries| SYS4["Financial HyperGraphRAG (Top-5 Hyperedges)"]
    end

    subgraph Evaluation Layer 1: Information Retrieval
        SYS1 & SYS2 & SYS3 & SYS4 --> L1["Layer 1 IR Engine: Precision@5, Recall@5, Hit Rate@5, MRR@5"]
        GOLD_EVID --> L1
    end

    subgraph Evaluation Layer 2: Context Diagnostics
        SYS1 & SYS2 & SYS3 & SYS4 --> L2["Layer 2 Context Diagnostics: Useful, Partially Useful, Irrelevant Noise Chunks, Evidence Sufficiency"]
    end

    subgraph Evaluation Layer 3: RAGAS & Generation Metrics
        SYS1 & SYS2 & SYS3 & SYS4 --> L3["Layer 3 Generation Engine: Faithfulness, Answer Relevancy, Answer Correctness"]
        GOLD_ANS --> L3
    end

    subgraph Evaluation Layer 4: Deterministic Semantic Alignment
        SYS1 & SYS2 & SYS3 & SYS4 --> L4["Deterministic Semantic Engine: BERTScore DeBERTa-v3 F1, BGE-Large Cosine Similarity"]
        GOLD_ANS --> L4
    end

    subgraph Aggregation & Reporting
        L1 & L2 & L3 & L4 --> MASTER["Master Comparison Dataset & Category Stratification"]
    end
```

---

## 2. Universal 5-Layer Evaluation Structure

All 4 architectures are evaluated using identical 5-layer scoring definitions:
1. **Layer 1 (IR Metrics)**: Macro-averaged Precision@5, Recall@5, Hit Rate@5, MRR@5 against ground-truth document chunk and presentation slide IDs.
2. **Layer 2 (Context Diagnostics)**: Context usefulness chunk classification and 3-tier Evidence Sufficiency (`Sufficient / Complete`, `Partially Sufficient / Partial`, `Insufficient / Incomplete`).
3. **Layer 3 (RAGAS Generation Metrics)**: Vertex AI `gemini-2.5-flash` batch evaluator executing standardized Faithfulness, Answer Relevancy, and Answer Correctness prompts.
4. **Deterministic Semantic Alignment**: Token-level DeBERTa-v3 F1 (`BERTScore`) and sentence-level `BAAI/bge-large-en-v1.5` cosine similarity against reference ground-truth answers.
5. **Engineering Characterization**: Standardized retrieval latency, context token length, prompt token budget, and generated answer length.
