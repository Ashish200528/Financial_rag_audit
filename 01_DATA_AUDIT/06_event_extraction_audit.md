# 06. Financial Event Extraction Audit — APSEZ FY24

## 1. Execution Architecture & Parameters
- **Notebooks & Scripts**:
  - `RAG/Hypergraph/Financial_Event_Extraction_Pipeline.ipynb` (Synchronous prototype)
  - `RAG/Hypergraph/Financial_Event_Extraction_Batch_Pipeline.ipynb` (Vertex AI batch production engine)
  - `RAG/Hypergraph/combine_and_deduplicate_ppt_events.py` (Consolidation post-processor)
- **Model Used**: `gemini-2.5-flash` via Vertex AI Batch Prediction API.
- **Inference Configuration**:
  - `temperature = 0.1`
  - `max_output_tokens = 2048`
  - `response_mime_type = "application/json"`
- **System Prompt Extraction Rules**:
  - Strict instruction to extract explicit financial facts without hallucination, extrapolation, or normalization.
  - Required output JSON schema: `status` ("SUCCESS" / "NO_EVENT"), `events` list containing `event_type`, `event_title`, `description`, `entities`, `financial_attributes`, `time`, `extraction.confidence`.

---

## 2. Event Extraction Counts & Yields

| Modality | Input Records | Chunks Yielding Events | Raw Events Extracted | Failed / No Event Records | Event Yield per Chunk |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Transcripts** | 679 | 353 (52.0%) | **592** | 1 (Parse error / empty) | 1.68 events / active chunk |
| **Presentations** | 295 | 137 (46.4%) | **526** | 186 (No event / disclaimers) | 3.84 events / active slide |
| **Combined** | **974** | **490 (50.3%)** | **1,118** | **187** | **2.28 events / active item** |

---

## 3. Event Classification Breakdown

### A. Transcript Event Types (592 events):
- `Operational Performance`: 153 (25.8%)
- `Business Update`: 114 (19.3%)
- `Guidance`: 81 (13.7%)
- `Financial Metric`: 74 (12.5%)
- `Strategic Initiative`: 52 (8.8%)
- `Business Outlook`: 29 (4.9%)
- `Investment`: 23 (3.9%)
- `Capital Expenditure`: 15 (2.5%)
- `Risk`: 12 (2.0%)
- `Other / Governance / ESG / Leadership / Acquisition`: 39 (6.6%)

### B. Presentation Event Types (526 events):
- `Operational Performance`: 230 (43.7%)
- `Financial Metric`: 161 (30.6%)
- `Business Update`: 55 (10.5%)
- `ESG`: 22 (4.2%)
- `Guidance`: 15 (2.9%)
- `Partnership`: 11 (2.1%)
- `Strategic Initiative`: 9 (1.7%)
- `Capital Expenditure`: 8 (1.5%)
- `Other / Risk / Acquisition / Investment`: 15 (2.9%)

---

## 4. Quality Findings & Extraction Failure Modes

1. **Schema Inconsistency in `financial_attributes`**:
   - In 100% of raw events, `financial_attributes` was generated as a JSON **array of objects** (`[{metric: ..., value: ..., unit: ...}]`), while some downstream consumers in early prototype scripts expected a dict, causing downstream type-casting handling.
2. **Under-Extraction of Financial Attributes (Numerical Fact Dropping)**:
   - In 84 transcript events (14.2%) and 31 presentation events (5.9%), the `description` explicitly cites specific numerical metrics (e.g. "revenue of 6,646 crores", "cargo volume grew 11.5%"), but the `financial_attributes` array was left empty (`[]`).
3. **Entity Role Generalization**:
   - Entities are frequently assigned generic roles like `Company` or `Asset` rather than specific functional roles (`Port Operator`, `Lender`, `Target Acquisition`).
4. **Slide Failure Rate (186 NO_EVENT Slides)**:
   - 63.1% of presentation slides produced no raw events. While many are legitimately disclaimers or title cards, 28 slides with infographics and complex visual charts were skipped due to pure text-based ingestion lacking OCR/visual chart interpretation.
