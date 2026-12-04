# 14. Query Processing Truth & Sample Traces — APSEZ FY24

## 1. Query Processing Workflow

```
Natural Language Question
        │
        ▼ (Stage 6C Pass 1: Gemini 2.5 Flash QU)
Structured Query JSON (entities, metrics, time_period, intent)
        │
        ▼
Dense Retrieval Representation String
        │
        ▼ (BAAI/bge-large-en-v1.5 Encoding)
1024-dim Query Vector
```

---

## 2. Representative Sample Traces

### Sample 1: `Q001`
- **Question**: *"Beyond the significant reduction in forex losses, what were the primary drivers of your underlying operational EBITDA growth in fiscal year 2024?"*
- **Pass 1 Extraction**: `entities: ["ports business", "logistics business"]`, `metrics: ["EBITDA", "forex losses"]`, `time_period: ["FY2024"]`.
- **Top-1 Retrieved**: `HYPEREDGE_000124` (Score = 0.7572).

### Sample 2: `Q042`
- **Question**: *"How did the domestic port cargo volume compare between H1 FY24 and the full fiscal year 2024?"*
- **Pass 1 Extraction**: `entities: ["Domestic Ports"]`, `metrics: ["cargo volume"]`, `time_period: ["H1 FY24", "FY24"]`.
- **Top-1 Retrieved**: `HYPEREDGE_000160` (Score = 0.7681).

### Sample 3: `Q065`
- **Question**: *"Detail the progress and commissioning status of the transshipment port project at Vizhinjam during FY24."*
- **Pass 1 Extraction**: `entities: ["Vizhinjam transshipment port"]`, `metrics: ["commissioning status"]`, `time_period: ["FY24"]`.
- **Top-1 Retrieved**: `HYPEREDGE_000424` (Score = 0.7412).
