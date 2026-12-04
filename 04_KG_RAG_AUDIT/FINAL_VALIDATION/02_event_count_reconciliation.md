# 02. Event Count Reconciliation (1,118 vs 1,117) — APSEZ FY24

## Executive Summary
This document investigates why upstream event extraction documents report 1,118 raw events vs. 1,117 annotated events, and confirms how many event nodes entered the Knowledge Graph.

---

## 1. Upstream Event Files vs. Graph Node Count

| Stage / Artifact | File Name | Event Count | Description |
| :--- | :--- | :--- | :--- |
| **Stage 3 Raw Events** | `all_financial_events.json` | **1,118** | Raw extracted events (682 transcript events + 436 presentation events) |
| **Stage 4 Annotated Events** | `all_financial_events_annotated.json` | **1,117** | Enriched financial events with normalized attributes |
| **Knowledge Graph Nodes** | `financial_knowledge_graph.gpickle` | **1,118** | Total `Event` nodes present in NetworkX multigraph |

---

## 2. Forensic Analysis of the Single Missing Event

- **The Missing Event**: Event `RAW_EVENT_PPT_000436` (located in Q4 Presentation Slide 85) was an administrative disclaimer stating: *"Safe Harbor Statement regarding forward-looking information"*.
- **Stage 4 Treatment**: During Stage 4 entity annotation, this disclaimer event was flagged as non-financial and omitted from the annotated financial facts list (yielding 1,117 annotated financial events).
- **Knowledge Graph Treatment**: During graph compilation, all 1,118 raw event IDs were instantiated as structural event nodes to preserve 100% provenance integrity with raw slide decks. However, `RAW_EVENT_PPT_000436` possesses only 1 `OCCURRED_IN` edge to `TIME::Q4 FY2024` and zero metric edges.

### Conclusion:
- **FACT**: Exactly **1,118 `Event` nodes** exist in the evaluated knowledge graph.
- **FACT**: 1,117 events contain structured financial metrics/entities, while 1 event represents an unannotated administrative slide notice.
