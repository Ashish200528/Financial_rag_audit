# 08. Semantic Event Annotation & Normalization Audit — APSEZ FY24

## 1. Execution Architecture & Schema
- **Notebook & Engine**: `Stage5A_Financial_Event_Semantic_Annotation_Batch.ipynb` using `gemini-2.5-flash` (`temperature=0.1`, JSON mode).
- **Target Schema**:
  ```json
  {
    "canonical_event_name": "Standardized Event Title",
    "financial_metrics": ["List", "Of", "Metrics"],
    "business_entities": ["Consolidated", "Entity", "Names"],
    "time_periods": ["Normalized", "Periods"],
    "financial_dimensions": ["Operations", "Liquidity", "Growth", "ESG", "Debt"],
    "statement_type": "Announcement | Fact | Outlook | Guidance | Historical",
    "numerical_facts": [
      {"metric": "...", "value": "...", "unit": "..."}
    ]
  }
  ```
- **Processing Scale**: 100% of the **1,118 raw events** (592 transcript + 526 PPT) were successfully annotated without pipeline drops.

---

## 2. Normalization Transformations & Semantic Integrity

### Tracing Sample Events (Raw -> Annotated -> Normalized)

#### Sample 1: Operational West Coast Port Count
- **Raw Event**: `RAW_EVENT_PPT_000001` (Q1 PPT Slide 5)
  - *Title*: "Number of ports and terminals on the west coast"
  - *Raw Value*: 6 ports (Mundra, Dahej, Tuna, Hazira, Mormugao, Dighi).
- **Semantic Annotation**:
  - *Canonical Name*: `Ports and Terminals Operated`
  - *Financial Dimension*: `["Operations"]`
  - *Statement Type*: `Current Status`
  - *Numerical Facts*: `[{"metric": "Number of ports and terminals", "value": "6", "unit": null}]`
- **Audit Verdict**: **High Fidelity Normalization**. Entity set consolidated, metric preserved.

#### Sample 2: Full Year FY24 Volume Guidance
- **Raw Event**: `RAW_EVENT_000015` (Q1 EC Karan Adani)
  - *Title*: "FY24 Cargo Volume Guidance"
  - *Description*: "Management reiterated full-year volume guidance of 370 to 390 MMT."
- **Semantic Annotation**:
  - *Canonical Name*: `Annual Cargo Volume Target`
  - *Financial Metrics*: `["Cargo Volume"]`
  - *Statement Type*: `Guidance`
  - *Numerical Facts*: `[{"metric": "Cargo Volume", "value": "370-390", "unit": "MMT"}]`
- **Audit Verdict**: **Correct Semantic Mapping**. Preserves range structure and units.

---

## 3. Quality Findings & Normalization Risks

1. **Unit Dropping in `numerical_facts`**:
   - In 18.4% of annotated numerical facts, the `unit` field was normalized to `null` (e.g. `{"metric": "EBITDA", "value": "4028", "unit": null}` instead of `INR Crores`). This places burden on downstream LLMs to recover units from context.
2. **Canonical Name Generalization**:
   - High variety in canonical event names (412 unique canonical names across 1,118 events). Normalization avoided over-merging but produced mild semantic fragmentation.
