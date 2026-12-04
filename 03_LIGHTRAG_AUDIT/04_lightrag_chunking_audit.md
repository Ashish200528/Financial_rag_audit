# 04. LightRAG Chunking Strategy Audit — APSEZ FY24

## 1. Native LightRAG Chunking Parameters

LightRAG applies fixed token-based sliding-window chunking via its internal `legacy_chunking_func`:
- **`chunk_token_size`**: **1,200 tokens**
- **`chunk_overlap_token_size`**: **100 tokens**
- **Total Produced Chunks**: Exactly **174 chunks**

---

## 2. Statistical Comparison: Upstream Corpus vs. LightRAG Chunks

| Metric | Upstream Transcripts | Upstream Presentations | Upstream Total | LightRAG Chunks |
| :--- | :--- | :--- | :--- | :--- |
| **Unit Count** | 679 chunks | 295 slides | **974 units** | **174 chunks** |
| **Mean Character Length** | 205.3 chars | 1,616.2 chars | **632.1 chars** | **4,325.3 chars** |
| **Mean Token Length** | ~45 tokens | ~350 tokens | **~137 tokens** | **1,176.9 tokens** |
| **Min Token Length** | 1 token | 32 tokens | 1 token | **440 tokens** |
| **Max Token Length** | 248 tokens | 2,980 tokens | 2,980 tokens | **1,201 tokens** |
| **Chunking Boundary** | Speaker turn & topic | Individual Slide (`C0000`) | Semantic boundary | Fixed 1,200-token window |

---

## 3. Structural & Semantic Implications of 1,200-Token Chunking

1. **Loss of Speaker Isolation**: A single 1,200-token transcript chunk spans across 5 to 15 consecutive speaker turns (Moderator, Analyst, Management Q&A), blurring speaker attribution.
2. **Slide Boundary Concatenation**: A single 1,200-token presentation chunk concatenates 3 to 5 separate presentation slides into a single text block, combining operational highlights with unrelated balance sheet tables.
3. **Retrieval Over-Delivery**: When LightRAG retrieves 1 chunk, it injects ~1,200 tokens of text. Retrieving 15 chunks injects ~16,000 tokens, explaining the massive context token budget.
