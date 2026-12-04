# 05. Master Corpus Audit & Multimodal Evidence Mapping — APSEZ FY24

## 1. Corpus Structure & Inventory Comparison

| Corpus Artifact | Total Records | Transcript Records | Presentation Records | Purpose / Status |
| :--- | :--- | :--- | :--- | :--- |
| `Data/ADANIPORTS/ADANIPORTS_FY24_Master_Corpus.jsonl` | 869 | 679 | 190 (Orphans only) | Initial merged corpus; superseded |
| `RAG/ADANIPORTS/ADANIPORTS_FY24_Master_Corpus_Structured.jsonl` | 869 | 679 | 190 (Orphans only) | Structured intermediate; superseded |
| `RAG/ADANIPORTS/ADANIPORTS_FY24_Transcript_Only.jsonl` | 679 | 679 | 0 | **Active Production Transcript Corpus** |
| `RAG/ADANIPORTS/ADANIPORTS_FY24_PPT_Only.jsonl` | 295 | 0 | 295 | **Active Production Presentation Corpus** |
| **Combined Active Production Corpus** | **974** | **679** | **295** | **Full Ground-Truth Scope** |

---

## 2. Forensic Resolution of Corpus Discrepancies (The 869 vs. 974 Record Resolution)

A critical question in the forensic audit is why earlier corpus files contained **869 records**, whereas the actual active corpus contains **974 records** (679 transcript chunks + 295 presentation slides).

### Forensic Finding:
1. In `Transcript_PPT_Merger.ipynb`, alignment was performed between transcript chunks and candidate slides.
2. For any presentation slide that was **matched** to a transcript chunk, the slide ID was added to the transcript chunk's `linked_slide_ids` field.
3. In Step 6 ("Orphaned Slide Recovery"), only slides that were **never matched to any transcript chunk** (190 slides) were appended as synthetic chunks (`Document Viewer / Unspoken Reference Material`).
4. As a result, the **105 slides that were linked to transcripts were omitted as standalone records** in `ADANIPORTS_FY24_Master_Corpus.jsonl`, producing:
   $$\text{Total Records} = 679 \text{ (Transcripts)} + 190 \text{ (Orphan Slides)} = 869 \text{ records}$$
5. In `Master_data_preprocess.ipynb`, the researchers recognized this omission and generated `ADANIPORTS_FY24_PPT_Only.jsonl` directly from the raw extracted slide texts, capturing all **295 slides**.
6. Therefore, the true, complete production corpus consists of **679 transcript chunks + 295 presentation slides = 974 total records**.

---

## 3. Multimodal Evidence Map

- **Transcript Chunks with >= 1 Linked Slide**: 124 chunks (18.3% of transcript corpus).
- **Transcript Chunks with 0 Linked Slides**: 555 chunks (81.7% of transcript corpus).
- **Presentation Slides Linked to >= 1 Transcript Chunk**: 105 slides (35.6% of presentation corpus).
- **Unlinked Presentation Slides (Orphans)**: 190 slides (64.4% of presentation corpus).
- **Mapping Granularity**:
  - One-to-one mappings: 84 instances.
  - One-to-many mappings (1 transcript chunk -> multiple slides): 40 instances.
  - Many-to-one mappings (multiple transcript chunks -> same slide): 62 instances.
