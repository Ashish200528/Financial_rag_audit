# 04. Deterministic Knowledge Graph Schema Audit — APSEZ FY24

## 1. Graph Node Schema

The Knowledge Graph enforces a strict 4-type node ontology:

| Node Type | Prefix ID Pattern | Total Nodes | Attributes / Schema Fields | Description |
| :--- | :--- | :--- | :--- | :--- |
| **`Event`** | `EVENT::RAW_EVENT_XXXXXX` | **1,118** | `id`, `node_type`, `raw_event_id`, `source_type` (`transcript`/`presentation`), `chunk_id`, `slide_id`, `canonical_event_name`, `event_type`, `company`, `quarter`, `year`, `financial_dimensions` | Discrete financial facts extracted from earnings calls and slide decks |
| **`Entity`** | `ENTITY::<Canonical_Name>` | **761** | `id`, `node_type`, `name` | Canonical companies, ports, operating terminals, joint ventures, counterparties |
| **`Metric`** | `METRIC::<Metric_Name>` | **565** | `id`, `node_type`, `name` | Financial KPIs (EBITDA, Revenue, Net Profit, Margin) and operational metrics (Cargo Volume, TEUs) |
| **`Time`** | `TIME::<Quarter_Year>` | **66** | `id`, `node_type`, `name` | Normalized fiscal quarters and reporting periods (`Q1 FY2024`, `FY2024`, `Q4 FY2024`) |
| **Total** | — | **2,510** | — | **Strict 4-Node Closed Ontology** |

---

## 2. Graph Edge Schema

The Knowledge Graph enforces 4 directed relationship types:

| Relation Type | Source Node Type | Target Node Type | Total Edges | Properties | Semantic Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`INVOLVES`** | `Event` | `Entity` | **1,900** | `relation="INVOLVES"` | Connects an event to the corporate entity or port asset involved |
| **`MEASURES`** | `Event` | `Metric` | **1,399** | `relation="MEASURES"` | Connects an event to the quantitative metric reported |
| **`OCCURRED_IN`** | `Event` | `Time` | **531** | `relation="OCCURRED_IN"` | Connects an event to its fiscal reporting period |
| **`SAME_FINANCIAL_FACT`** | `Event` | `Event` | **111** | `relation="SAME_FINANCIAL_FACT"`, `cosine_similarity` | Cross-modal bidirectional equivalence link between transcript and slide events |
| **Total** | — | — | **3,941** | — | **Deterministic Multi-Relation Topology** |
