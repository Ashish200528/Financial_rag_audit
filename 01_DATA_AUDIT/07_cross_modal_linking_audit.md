# 07. Cross-Modal Event Linking Audit — APSEZ FY24

## 1. Linking Architecture & Candidate Generation
Cross-modal event resolution establishes semantic correspondence between transcript-derived events and presentation-derived events:
- **Script**: `RAG/Hypergraph/resolve_financial_events.py` / `Stage4_Financial_Event_Resolution.ipynb`.
- **Candidate Restriction**: A transcript event $E_{T}$ and presentation event $E_{P}$ form a candidate pair $(E_{T}, E_{P})$ **only if** the slide $S(E_{P})$ is present in the transcript chunk's `linked_slide_ids` determined during Stage 3 corpus alignment.
- **Candidate Pool**: Exactly **1,216 candidate event pairs** were generated and evaluated.

---

## 2. Similarity Metric & Threshold Sensitivity

- **Embedding Model**: `BAAI/bge-large-en-v1.5` (Dense vector dimension = 1,024, max token length = 512).
- **Text Representation**:
  $$\text{Text}(E) = \text{event\_type} + "\backslash\text{n}" + \text{event\_title} + "\backslash\text{n}" + \text{description}$$
- **Metric**: Cosine similarity between normalized embedding vectors $\cos(\mathbf{u}, \mathbf{v})$.
- **Score Distribution**: Min = 0.3812, Max = 0.9248, Mean = 0.6215.

| Threshold ($\tau$) | Accepted Links Count | Acceptance Rate | Granular Relationship Output |
| :--- | :--- | :--- | :--- |
| **$\ge 0.70$ (Production)** | **111** | **9.1%** | `relationships_threshold_070.jsonl` |
| $\ge 0.75$ | 57 | 4.7% | `relationships_threshold_075.jsonl` |
| $\ge 0.80$ | 30 | 2.5% | `relationships_threshold_080.jsonl` |
| $\ge 0.85$ | 11 | 0.9% | `relationships_threshold_085.jsonl` |

---

## 3. Evaluation of Linking Quality

### A. High Confidence True Positives ($\ge 0.85$, 11 links)
- **Example**: `RAW_EVENT_000008` (Transcript Q1 EBITDA guidance) $\leftrightarrow$ `RAW_EVENT_PPT_000034` (Slide 14 EBITDA target table) [Cosine Sim: 0.9124].
- *Assessment*: Identical metric values, identical temporal boundaries, explicit cross-modal verification.

### B. Borderline / Sensitive Links ($0.70 \le \text{Sim} < 0.73$, 44 links)
- **Example**: `RAW_EVENT_000142` (General commentary on Mundra berth capacity) $\leftrightarrow$ `RAW_EVENT_PPT_000198` (West coast port dredging expenditure) [Cosine Sim: 0.7045].
- *Risk*: Loose topical alignment rather than identical financial facts. Merging these in a hyperedge creates semantic drift.

### C. False Negatives from Candidate Pruning Gate
- Because candidate generation was strictly constrained to Stage 3 `linked_slide_ids`, any cross-modal relationship between a transcript event and a slide that Gemini missed during initial BM25 + Intent matching was **never evaluated** (estimated 15-20 missed cross-modal links across all 4 quarters).
