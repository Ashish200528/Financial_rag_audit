# 03. Deterministic KG-RAG Upstream Input Audit — APSEZ FY24

## 1. Upstream Data Inventory Consumed

Deterministic KG-RAG operates directly on the structured event layer produced by Stage 3 (Event Extraction) and Stage 4 (Event Linking):

| Upstream Layer Component | Consumed File / Source | Record Count | Description |
| :--- | :--- | :--- | :--- |
| **Raw Financial Events** | `Data/ADANIPORTS/Events/all_financial_events.json` | **1,118 events** | 682 transcript events + 436 presentation events |
| **Annotated Financial Events** | `Data/ADANIPORTS/Events/all_financial_events_annotated.json` | **1,117 events** | Enriched financial events with normalized entities, metrics, and quarters |
| **Cross-Modal Event Links** | `Data/ADANIPORTS/Events/cross_modal_links.json` | **111 links** | Stage 4 BGE-Large cosine links connecting transcript events to slide events |
| **Source Transcripts** | `ADANIPORTS_FY24_Transcript_Only.jsonl` | **679 chunks** | 4 Quarters (Q1, Q2, Q3, Q4) audio earnings call transcripts |
| **Source Presentations** | `ADANIPORTS_FY24_PPT_Only.jsonl` | **295 slides** | 4 Quarters (Q1: 56, Q2: 76, Q3: 78, Q4: 85) investor slide decks |

---

## 2. Upstream vs. Graph Ingestion Alignment

- **Event Count Alignment**: Exactly 1,118 events were ingested into the graph, matching the 1,118 raw events in `all_financial_events.json` with zero data dropout.
- **Cross-Modal Link Alignment**: Exactly 111 `SAME_FINANCIAL_FACT` edges were constructed, matching the 111 validated Stage 4 cross-modal links.
- **No Secondary Chunking**: KG-RAG does not re-chunk text; it references the exact 974 upstream source chunks and slides via event provenance pointers.
