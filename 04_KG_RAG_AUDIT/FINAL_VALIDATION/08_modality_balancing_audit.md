# 08. Modality Balancing & Diversification Audit — APSEZ FY24

## 1. Modality Balancing Specification (`min_ec = 8, min_ppt = 8`)

In `experiment_config.json` and `KG_RAG_Evaluation.ipynb`, the candidate event selection policy enforces **Modality Balancing**:
- **Total Selected Event Budget**: `top_k_events = 20`
- **Transcript Floor**: `min_transcript_events = 8`
- **Slide Floor**: `min_slide_events = 8`

---

## 2. Exact Execution Algorithm

```python
# 1. Separate scored candidate events by modality
transcript_candidates = [e for e in scored_candidates if e.source_type == "transcript"]
slide_candidates = [e for e in scored_candidates if e.source_type == "presentation"]

# 2. Select top 8 transcript events and top 8 slide events unconditionally
selected = transcript_candidates[:8] + slide_candidates[:8]

# 3. Fill remaining 4 slots from remaining candidates sorted by score
remaining = transcript_candidates[8:] + slide_candidates[8:]
remaining.sort(key=lambda x: x.score, reverse=True)
selected.extend(remaining[:4])
```

---

## 3. Modality Balancing Impact Analysis

1. **Guaranteed Cross-Modal Delivery**: Prevents dense presentation slides from monopolizing all 20 context slots, ensuring that management verbal commentary is consistently presented to the LLM.
2. **Displacement of High-Scoring Events**: In 14 out of 115 questions (12.2%), lower-scoring slide events displaced higher-scoring transcript events to fulfill the `min_ppt=8` quota. However, because both modalities are required by the benchmark, this diversification improved cross-document ground-truth recall.
