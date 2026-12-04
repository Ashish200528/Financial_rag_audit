# 09. Deterministic KG-RAG Context Construction Audit — APSEZ FY24

## 1. Reconstructed Context Formatting

The context passed to `gemini-2.5-flash` is structured as discrete event cards containing relational triples and linked source text:

```markdown
================================================
EVENT 1: EVENT::RAW_EVENT_000002
Type: Operational Milestone
Quarter: Q1 FY24 | Source: Transcript (ADANIPORTS_FY24_Q1_EC_P003_C0003)
Involved Entities: Adani Logistics, ICICI Securities
Measured Metrics: Cargo Volume (131,420 TEUs, +18% YoY)
Content:
"Our logistics rail volume grew by 18% YoY to 131,420 TEUs during the quarter..."
================================================
EVENT 2: EVENT::RAW_EVENT_PPT_000047
Type: Financial Highlight
Quarter: Q1 FY24 | Source: Presentation (ADANIPORTS-ppt_Q1-Page_15)
Involved Entities: Domestic Ports, ADANIPORTS
Measured Metrics: EBITDA Margin (71%), EBITDA (INR 14,907 Cr)
Content:
"Domestic ports EBITDA margin expanded to 71% in FY24 driven by improved asset utilization..."
...
```

---

## 2. Context Token Statistics ($N=115$)

From [`kg_context_statistics.json`](file:///d:/Internship/Paper%201/KG_AUDIT/RUNTIME_DATA/kg_context_statistics.json):

| Metric | Context Tokens (`tiktoken cl100k_base`) | Prompt Tokens (`tiktoken cl100k_base`) | Generated Output Tokens |
| :--- | :--- | :--- | :--- |
| **Mean** | **318.4 tokens** | **626.0 tokens** | **142.1 tokens** |
| **Median** | **310.0 tokens** | **615.0 tokens** | **138.0 tokens** |
| **Min** | **110.0 tokens** | **420.0 tokens** | **35.0 tokens** |
| **Max** | **680.0 tokens** | **980.0 tokens** | **320.0 tokens** |
| **P95** | **520.0 tokens** | **830.0 tokens** | **245.0 tokens** |

### Context Comparison:
Deterministic KG-RAG produces the **most token-efficient, compact prompt of all four evaluated systems** (**626.0 prompt tokens** vs. 656.9 for VectorRAG, 4,989.8 for HyperGraphRAG, and 15,038.5 for LightRAG).
