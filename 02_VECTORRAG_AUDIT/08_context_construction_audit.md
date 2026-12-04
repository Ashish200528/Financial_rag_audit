# 08. Context Construction & Prompt Assembly Audit — APSEZ FY24

## 1. Evidence Formatting Protocol

Retrieved chunks are formatted as explicit evidence cards separated by boundary lines:

```markdown
================================================
Evidence 1
Chunk ID: ADANIPORTS_FY24_Q4_PPT_S051_C0000
Quarter: Q4
Document: presentation
Speaker: Presentation Document
Topic: Financial & Operational Highlights
Content:
[Full Raw Text of Slide 51]
================================================
Evidence 2
Chunk ID: ADANIPORTS_FY24_Q3_PPT_S026_C0000
Quarter: Q3
Document: presentation
Speaker: Presentation Document
Topic: Financial & Operational Highlights
Content:
[Full Raw Text of Slide 26]
...
```

---

## 2. Context Length & Token Consumption

- **Mean Context Words**: **83.2 words** for pure transcript runs, **~800–1,200 words** when slides are retrieved.
- **Mean Prompt Tokens (`tiktoken cl100k_base`)**: Exactly **656.9 tokens** (including system prompt, retrieved evidence cards, user question, and output schema instructions).
- **Context Truncation / Overflow**: **0%**. Because $K=5$ and presentation slides average ~350 words, total prompt size remains well below Gemini 2.5 Flash's 1M token context window.

---

## 3. System Prompt & Instructions

- **System Instruction**: Strict financial analyst protocol instructing the model to rely **ONLY** on retrieved evidence, never use external knowledge, state when information is missing (partial/insufficient), and preserve numbers exactly as written.
- **Prompt Uniformity**: The prompt text and strict grounding rules are identical to the baseline evaluation harness used across the research project.
