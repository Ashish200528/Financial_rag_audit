# 02. Reconstructed LightRAG Architecture — APSEZ FY24

## Pipeline Flowchart

```mermaid
flowchart TD
    subgraph Offline Ingestion & Graph Construction
        RAW_DOCS["8 Raw Text Files (4 EC Transcripts + 4 PPT Texts)"] -->|Native Token Chunker size=1200, overlap=100| CHUNKS["174 Large Text Chunks (kv_store_text_chunks.json)"]
        CHUNKS -->|Gemini 2.5 Flash Extraction| ENT_REL["3,468 Entities + 6,146 Relations"]
        ENT_REL -->|NetworkX Graph Storage| GRAPH["graph_chunk_entity_relation.graphml"]
        CHUNKS -->|Vertex text-embedding-004 (768d)| VDB_C["vdb_chunks.json (174 vectors)"]
        ENT_REL -->|Vertex text-embedding-004 (768d)| VDB_E["vdb_entities.json (3,468 vectors)"]
        ENT_REL -->|Vertex text-embedding-004 (768d)| VDB_R["vdb_relationships.json (6,146 vectors)"]
    end

    subgraph Online Query Processing & Dual Retrieval
        Q["User Question q"] -->|Gemini Query Decomposition| KWS["High-Level Keywords + Low-Level Keywords"]
        Q & KWS -->|text-embedding-004| Q_VEC["Query Vector (1x768)"]
        Q_VEC & VDB_E -->|NanoVectorDB Cosine Search| RET_E["Top Matched Entities"]
        Q_VEC & VDB_R -->|NanoVectorDB Cosine Search| RET_R["Top Matched Relationships"]
        Q_VEC & VDB_C -->|NanoVectorDB Cosine Search| RET_C["Top Matched Chunks (up to 15 chunks)"]
        RET_E -->|1-Hop Graph Neighbor Expansion| EXP_E["Expanded Graph Subgraph (1-hop neighbors)"]
    end

    subgraph Context Assembly & LLM Generation
        RET_C & EXP_E & RET_R -->|Concatenate into Structured Sections| HUGE_CTX["Unified Context Window (Mean = 14,210.6 tokens)"]
        HUGE_CTX & Q -->|Inject into Generation Template| PROMPT["Prompt (Mean = 15,038.5 tokens)"]
        PROMPT -->|Vertex AI Gemini 2.5 Flash temp=0.1| GEN_ANS["Generated Answer (Mean = 212.7 tokens)"]
    end

    subgraph Multi-Layer Evaluation Harness
        GEN_ANS & Q & HUGE_CTX -->|Evaluation Suite| EVAL["Layer 1 (0.0583 Recall), Layer 2B (41.7% Sufficiency), Layer 3 (0.8579 Faithfulness)"]
    end
```

---

## Detailed Step-by-Step Architecture Specifications

### 1. Ingestion & Chunking
- **Input**: 8 consolidated raw text files representing APSEZ FY24 reporting:
  - 4 Transcripts: `ADANIPORTS_FY24_Q1_Transcript.txt`, `ADANIPORTS_FY24_Q2_Transcript.txt`, `ADANIPORTS_FY24_Q3_Transcript.txt`, `ADANIPORTS_FY24_Q4_Transcript.txt`
  - 4 Presentations: `ADANIPORTS_FY24_Q1_PPT.txt`, `ADANIPORTS_FY24_Q2_PPT.txt`, `ADANIPORTS_FY24_Q3_PPT.txt`, `ADANIPORTS_FY24_Q4_PPT.txt`
- **Chunking Algorithm**: LightRAG native token chunker (`chunk_token_size = 1200`, `chunk_overlap_token_size = 100`).
- **Output**: Exactly **174 text chunks** stored in `kv_store_text_chunks.json` (Mean token length = 1,176.9 tokens, Mean character length = 4,325.3 characters).

### 2. Entity & Relationship Extraction
- **Extraction Model**: `gemini-2.5-flash` (`temperature = 0.1`).
- **Schema & Extraction Process**: The LLM extracts entity names, entity types (`concept`, `data`, `organization`, `location`, `artifact`, etc.), descriptions, and relationships (`src_id`, `tgt_id`, description, weight).
- **Output**: **3,468 entity nodes** and **6,146 relationship edges** stored in `graph_chunk_entity_relation.graphml`.

### 3. Vector Indexing (NanoVectorDB)
- **Model**: Google Cloud Vertex AI `text-embedding-004` (768 dimensions).
- **Stores Created**:
  1. `vdb_chunks.json`: 174 text chunk vectors.
  2. `vdb_entities.json`: 3,468 entity vector representations.
  3. `vdb_relationships.json`: 6,146 relationship vector representations.

### 4. Query Decomposition & `mix` Mode Retrieval
- **Step 4A**: Query $q$ is passed to `gemini-2.5-flash` to extract `high_level_keywords` (e.g. `["operational EBITDA growth", "growth drivers"]`) and `low_level_keywords` (e.g. `["forex losses", "EBITDA", "fiscal year 2024"]`).
- **Step 4B**: Queries and keywords are embedded via `text-embedding-004` and searched across `vdb_entities.json`, `vdb_relationships.json`, and `vdb_chunks.json`.
- **Step 4C**: Matched entity nodes are expanded to their 1-hop neighbors in NetworkX.
- **Step 4D**: Up to **15 raw chunks** (averaging 12.96 chunks per query) are retrieved and merged with the extracted entities and relations.

### 5. Context Assembly & Prompt Construction
- Assembles entities, relationships, and raw text chunks into a massive context window.
- **Context Size**: Mean **14,210.6 context tokens**, Mean **15,038.5 prompt tokens** (`tiktoken cl100k_base`).

### 6. Generation
- **Model**: `gemini-2.5-flash` (`temperature = 0.1`, max output tokens = 2048).
