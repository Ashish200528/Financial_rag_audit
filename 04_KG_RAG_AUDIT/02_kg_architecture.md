# 02. Reconstructed Deterministic KG-RAG Architecture — APSEZ FY24

## Pipeline Flowchart

```mermaid
flowchart TD
    subgraph Offline Knowledge Graph Construction
        EVENTS["1,118 Raw Financial Events (Transcripts & PPTs)"] -->|Deterministic Entity & Metric Normalization| NODES["2,510 Typed Graph Nodes (Event, Entity, Metric, Time)"]
        EVENTS & LINKS["111 Cross-Modal Links (Stage 4)"] -->|Deterministic Edge Construction| EDGES["3,941 Directed Edges (INVOLVES, MEASURES, OCCURRED_IN, SAME_FINANCIAL_FACT)"]
        NODES & EDGES -->|NetworkX MultiDiGraph Compilation| GRAPH["financial_knowledge_graph.gpickle (2,510 nodes, 3,941 edges)"]
    end

    subgraph Online Query Understanding & Traversal
        Q["User Financial Query q"] -->|Gemini 2.5 Flash Structured Parsing| QU["Query JSON: Entities, Metrics, Business Units, Time Periods"]
        QU & GRAPH -->|Exact & Normalized String Matching| SEEDS["Matched Seed Nodes (95.5% Coverage)"]
        SEEDS -->|1-Hop / 2-Hop NetworkX Neighbor Traversal| CAND["Candidate Event Set (Mean = 137.85 Events)"]
        CAND -->|Deterministic Multi-Factor Scoring| RANK["Ranked Candidate Events (Entity + Metric + Time Overlap)"]
        RANK -->|Diversified Top-K Selection| TOP_EVENTS["Top Events (Cap = 20, min 8 EC + min 8 PPT)"]
    end

    subgraph Context Assembly & Generation
        TOP_EVENTS -->|Format Structured Triples + Source Text Join| CTX["Deterministic Context Window (Mean = 318.4 Context Tokens)"]
        CTX & Q -->|Prompt Template + System Instruction| PROMPT["Prompt (Mean = 626.0 Prompt Tokens)"]
        PROMPT -->|Vertex AI Gemini 2.5 Flash temp=0.0 thinking=512| GEN["Generated Answer (Mean = 142.1 Tokens)"]
    end

    subgraph Multi-Layer Evaluation Harness
        GEN & TOP_EVENTS -->|Standardized 5-Layer Harness| EVAL["L1 (0.0395 Recall), L2 (0.00 Noise), L2B (33.9% Sufficiency), L3 (0.8868 Faithfulness)"]
    end
```

---

## Detailed Step-by-Step Architecture Specifications

### 1. Offline Graph Construction & Compilation
- **Source Events**: 1,118 financial events extracted from APSEZ FY24 earnings calls and investor presentations.
- **Normalization Engine**:
  - Entity Canonicalization: Normalizes 1,901 raw entity mentions into **761 unique `Entity` nodes**.
  - Metric Canonicalization: Standardizes financial terms into **565 unique `Metric` nodes**.
  - Temporal Canonicalization: Resolves quarterly references into **66 unique `Time` nodes**.
  - Event Nodes: Represents each discrete financial event as a unique **`Event` node (1,118 nodes)**.
- **Edge Compilation**: Constructs directed edges:
  - `INVOLVES` (1,900 edges): Connects `Event` $\to$ `Entity`.
  - `MEASURES` (1,399 edges): Connects `Event` $\to$ `Metric`.
  - `OCCURRED_IN` (531 edges): Connects `Event` $\to$ `Time`.
  - `SAME_FINANCIAL_FACT` (111 edges): Cross-modal equivalence edges connecting verbal transcript events to visual presentation slide events.
- **Persistence**: Saved as NetworkX directed multigraph in `financial_knowledge_graph.gpickle` and `.graphml`.

### 2. Online Phase A: LLM Query Understanding
- **Model**: `gemini-2.5-flash` (`temperature = 0.0`).
- **Function**: Extracts structured query attributes into a schema-compliant JSON:
  - `entities`: Targeted ports, companies, or counterparties.
  - `metrics`: Targeted financial/operational KPIs (e.g. EBITDA, Cargo Volume).
  - `business_units`: Operating segments (e.g. Ports, Logistics, SEZ).
  - `time_periods`: Relevant quarters or fiscal years (e.g. FY24, Q1, Q4).

### 3. Online Phase B: Deterministic Graph Traversal
- **Seed Node Matching**: Matches extracted query attributes against graph node names (`95.52%` node coverage).
- **Candidate Subgraph Expansion**: Traverses incoming and outgoing edges (`INVOLVES`, `MEASURES`, `OCCURRED_IN`, `SAME_FINANCIAL_FACT`) connected to seed nodes, assembling a candidate event set averaging **137.85 events per query**.
- **Deterministic Multi-Factor Scoring**:
  $$\text{Score}(e) = w_{\text{entity}} \cdot |\text{Entities}(e) \cap \mathcal{Q}_E| + w_{\text{metric}} \cdot |\text{Metrics}(e) \cap \mathcal{Q}_M| + w_{\text{time}} \cdot |\text{Time}(e) \cap \mathcal{Q}_T|$$
- **Diversified Top-$K$ Selection**: Selects up to 20 events (`top_k_events = 20`), enforcing modality diversity (`min_transcript_events = 8`, `min_slide_events = 8`).

### 4. Online Phase C: Context Reconstruction
- Combines structured financial triples (`(Event, INVOLVES, Entity)`, `(Event, MEASURES, Metric)`, `(Event, OCCURRED_IN, Time)`) with underlying transcript quotes and slide tabular data.
- Context is compact and dense: **Mean = 318.4 context tokens** (`tiktoken cl100k_base`).

### 5. Online Phase D: Answer Generation
- **Model**: `gemini-2.5-flash` initialized with `temperature = 0.0` and `thinkingBudget: 512`.
- Generates precise, evidence-grounded financial answers citing event IDs and source references.
