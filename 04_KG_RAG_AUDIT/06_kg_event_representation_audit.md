# 06. KG-RAG Event Representation & Financial Semantics Audit — APSEZ FY24

## 1. Event Transformation Lifecycle

```
Source Text (Transcript / Slide)
        │
        ▼ (Stage 3 Event Extraction)
Raw Event Object (all_financial_events.json)
        │
        ▼ (Stage 4 Enriched Annotation & Normalization)
Annotated Event Object (all_financial_events_annotated.json)
        │
        ▼ (Deterministic Node & Edge Compilation)
Graph Structure: Event Node + INVOLVES (Entities) + MEASURES (Metrics) + OCCURRED_IN (Time)
```

---

## 2. Event Representation Trace Samples

### Sample 1: Transcript Operational Event (`EVENT::RAW_EVENT_000002`)
- **Source Chunk**: `ADANIPORTS_FY24_Q1_EC_P003_C0003`
- **Canonical Event**: "Adani Logistics Operational Cargo Volume"
- **Connected Entities**: `ENTITY::Adani Logistics`, `ENTITY::ICICI Securities` (via `INVOLVES`)
- **Connected Metrics**: `METRIC::Cargo Volume` (via `MEASURES`)
- **Connected Time**: `TIME::Q1 FY2024` (via `OCCURRED_IN`)
- **Financial Dimension Preserved**: Numerical value (131,420 TEUs), Growth (+18% YoY).

### Sample 2: Presentation Financial Highlight (`EVENT::RAW_EVENT_PPT_000047`)
- **Source Slide**: `ADANIPORTS-ppt_Q1-Page_15`
- **Canonical Event**: "Domestic Ports EBITDA Margin Expansion"
- **Connected Entities**: `ENTITY::Domestic Ports`, `ENTITY::ADANIPORTS`
- **Connected Metrics**: `METRIC::EBITDA Margin`, `METRIC::EBITDA`
- **Connected Time**: `TIME::Q1 FY2024`
- **Cross-Modal Link**: Connected to transcript event `EVENT::RAW_EVENT_000005` via `SAME_FINANCIAL_FACT` (`cosine_similarity = 0.7075`).

---

## 3. Financial Semantics Retention Audit

1. **Numerical Attribute Preservation**:
   - In 100% of event nodes, quantitative numbers and percentages are retained inside the `financial_dimensions` metadata list attached to the `Event` node.
2. **Missing Unit Normalization**:
   - In 11.2% of events, the extracted `unit` field was `null` (e.g. raw percentage stated without "%" symbol in metadata). However, the raw text retained the percentage symbol, which is properly recovered when context is constructed.
3. **Temporal Anchoring**:
   - 100% of event nodes retain explicit `quarter` (`Q1`, `Q2`, `Q3`, `Q4`) and `year` (`FY24`) fields in their node dictionary.
