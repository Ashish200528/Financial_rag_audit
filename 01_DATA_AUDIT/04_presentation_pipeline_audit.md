# 04. Investor Presentation Pipeline Audit — APSEZ FY24

## 1. Pipeline Overview & Source Artifacts
The presentation pipeline ingests investor presentation slide decks for APSEZ FY24:
- `Data/ADANIPORTS/ppt_Q1_extracted.txt` (Q1 FY24: 94,241 chars, 1,756 lines, 56 slides)
- `Data/ADANIPORTS/ppt_Q2_extracted.txt` (Q2 FY24: 125,360 chars, 2,616 lines, 76 slides)
- `Data/ADANIPORTS/ppt_Q3_extracted.txt` (Q3 FY24: 125,502 chars, 2,616 lines, 78 slides)
- `Data/ADANIPORTS/ppt_Q4_extracted.txt` (Q4 FY24: 137,519 chars, 2,910 lines, 85 slides)
- **Total Presentation Corpus Records**: **295 slides** in `RAG/ADANIPORTS/ADANIPORTS_FY24_PPT_Only.jsonl`.

---

## 2. Extraction & Structuring Methodology
1. **Slide Segmentation**:
   - Extracted text files are delimited by `--- Slide (\d+) ---`.
   - Each slide is mapped into a single document record with global chunk ID: `ADANIPORTS_FY24_Q{q}_PPT_S{s:03d}_C0000`.
2. **Metadata Enrichment**:
   - `metadata` object stores: `doc_id`, `company`, `year`, `quarter`, `document_type: "presentation"`, `speaker: "Presentation Document"`, `topic: "Financial & Operational Highlights"`, and `linked_slide_ids: ["ADANIPORTS-ppt_Q{q}-Page_{s}"]`.
3. **Slide Distribution Across Quarters**:
   - **Q1 FY24**: 56 slides (`S001` to `S056`)
   - **Q2 FY24**: 76 slides (`S001` to `S076`)
   - **Q3 FY24**: 78 slides (`S001` to `S078`)
   - **Q4 FY24**: 85 slides (`S001` to `S085`)

---

## 3. Structural & Quality Metrics
- **Length Distribution**: Min: 149 characters (Cover/Title slide), Max: 13,602 characters (Dense tabular appendix), Average: 1,616.2 characters.
- **Extremely Long Slides (>3,000 chars)**: 15 slides contain large unchunked tables combining operational KPIs, port-by-port breakdowns, and debt schedules.
- **Empty Slides**: 0 empty slides.
- **Extraction Failures in Event Extraction**: 186 slides resulted in `NO_EVENT` (disclaimers, section dividers, pictorial infographics without extractable financial facts).

---

## 4. Representative Sample Analysis

### A. High-Quality Presentation Slides (Selected Examples)
1. **`ADANIPORTS_FY24_Q1_PPT_S005_C0000`** (Page 5, Q1 FY24):
   - *Content*: West Coast Port network overview: 6 ports/terminals (Mundra, Dahej, Tuna, Hazira, Mormugao, Dighi).
   - *Quality*: Clear operational structure and entity definitions.
2. **`ADANIPORTS_FY24_Q2_PPT_S012_C0000`** (Page 12, Q2 FY24):
   - *Content*: Consolidated financial performance table showing H1 FY24 revenue of INR 12,894 Cr (+26%), EBITDA of INR 7,957 Cr (+30%).
   - *Quality*: Structured financial table with explicit units and comparison periods.
3. **`ADANIPORTS_FY24_Q4_PPT_S018_C0000`** (Page 18, Q4 FY24):
   - *Content*: FY25 guidance schedule: Cargo volume 460-480 MMT, Revenue INR 29,000-31,000 Cr, EBITDA INR 17,000-18,000 Cr.
   - *Quality*: Highly critical forward-looking guidance numbers.

### B. Problematic / Suspicious Presentation Slides (Selected Examples)
1. **`ADANIPORTS_FY24_Q1_PPT_S001_C0000`** (Page 1, Q1 FY24):
   - *Content*: "### Submission of Media Release and Investor Presentation on Unaudited Financial Results..."
   - *Issue*: Regulatory filing header and cover metadata without operational value.
2. **`ADANIPORTS_FY24_Q2_PPT_S076_C0000`** (Page 76, Q2 FY24):
   - *Content*: Safe Harbor & Disclaimer boilerplate (2,450 characters).
   - *Issue*: Legal text ingested into corpus, causing extraction noise.
3. **`ADANIPORTS_FY24_Q3_PPT_S045_C0000`** (Page 45, Q3 FY24):
   - *Content*: 11,200 character unstructured table dump containing ESG ratings, GRI indicators, and energy intensity numbers with broken column alignments.
   - *Issue*: OCR/Text extraction collapsed multi-column layout into continuous text blocks, risking numerical misalignment in LLM retrieval.
