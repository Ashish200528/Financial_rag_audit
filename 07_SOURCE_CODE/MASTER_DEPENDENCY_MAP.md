# Master Dependency Map — APSEZ FY24 Financial RAG Systems

## Cross-Architecture Dependency Graph

```mermaid
flowchart TD
    subgraph Raw Corpora
        T_RAW["APSEZ FY24 Transcripts (679 chunks)"]
        P_RAW["APSEZ FY24 Slides (295 slides)"]
        T_RAW & P_RAW --> MASTER_CORPUS["ADANIPORTS_Master_Corpus.jsonl (974 source records)"]
    end

    subgraph Event Extraction & Cross-Modal Linking
        T_RAW --> T_EV["Transcript_Annotated_Financial_Events.jsonl (592 events)"]
        P_RAW --> P_EV["PPT_Annotated_Financial_Events.jsonl (526 events)"]
        T_EV & P_EV --> RELS["relationships_threshold_070.jsonl (111 links)"]
    end

    subgraph VectorRAG Path
        MASTER_CORPUS --> BGE_VEC["document_embeddings.npy (974x1024)"]
        BGE_VEC --> VEC_PIPE["Vector Rag Pipeline (Gemini).ipynb"]
        VEC_PIPE --> VEC_OUT["system_outputs_vectorrag.jsonl"]
    end

    subgraph LightRAG Path
        MASTER_CORPUS --> LIGHT_GRAPH["graph_chunk_entity_relation.graphml"]
        LIGHT_GRAPH --> LIGHT_PIPE["LightRAG Evaluation (Layer 1).ipynb"]
        LIGHT_PIPE --> LIGHT_OUT["system_outputs_lightrag.jsonl"]
    end

    subgraph Deterministic KG-RAG Path
        T_EV & P_EV & RELS --> KG_GRAPH["financial_kg.graphml (2,510 nodes, 3,941 edges)"]
        KG_GRAPH --> KG_PIPE["KG_RAG_Evaluation.ipynb"]
        KG_PIPE --> KG_OUT["system_outputs_kgrag.jsonl"]
    end

    subgraph Financial HyperGraphRAG Path
        T_EV & P_EV & RELS --> S6A["Stage 6A Construction (run_stage6a_pipeline.py)"]
        S6A --> HYP_STORE["Financial_Hyperedges.jsonl (1,029 hyperedges)"]
        HYP_STORE --> S6B["Stage 6B Indexing (run_stage6b_pipeline.py)"]
        S6B --> FAISS_INDEX["financial_hypergraph.index & hyperedge_embeddings.npy"]
        FAISS_INDEX & MASTER_CORPUS --> S6C["Stage 6C Full Benchmark (run_stage6c_full_benchmark.py)"]
        S6C --> HYP_OUT["system_outputs_hypergraphrag.jsonl"]
    end

    subgraph Universal Evaluation
        BENCH["benchmark_metadata.jsonl (115 questions)"]
        VEC_OUT & LIGHT_OUT & KG_OUT & HYP_OUT & BENCH --> EVAL_PIPE["Universal 5-Layer Evaluation Harness"]
        EVAL_PIPE --> FINAL_RESULTS["official_four_architecture_metrics.json"]
    end
```
