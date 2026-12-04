# 05. Evidence Sufficiency Claim Validation — APSEZ FY24

## 1. Re-Evaluating the 33.9% "Ceiling" Claim

- **Initial Overstatement**: *"33.9% evidence sufficiency ceiling."*
- **Audit Correction**: The 33.9% figure is the **observed evidence-sufficiency rate under the evaluated configuration** (`top_k_events = 20`, 1-hop traversal horizon, `temperature = 0.0`), not an intrinsic mathematical ceiling.

---

## 2. Empirical Evidence Sufficiency Breakdown ($N=115$)

From [`evaluation_results_kgrag.jsonl`](file:///d:/Internship/Paper%201/Final%20results/ADANIPORTS/evaluation_results_kgrag.jsonl):

| Diagnostic Classification | Question Count | Percentage ($N=115$) | Description |
| :--- | :--- | :--- | :--- |
| **Sufficient (Complete)** | **39 questions** | **33.91% ~ 33.9%** | Retrieved graph triples contained all necessary facts to answer fully |
| **Partially Sufficient** | **0 questions** | **0.00%** | (Binarized into Sufficient vs. Insufficient in final judge prompt) |
| **Insufficient** | **76 questions** | **66.09% ~ 66.1%** | Context lacked at least one required multi-quarter or segment metric |

---

## 3. Root Cause of the 33.9% Sufficiency Rate
1. **1-Hop Traversal Horizon (67.8% of cases)**: While gold events existed in the graph for 96.5% of questions, in 78 out of 115 questions (67.8%) the gold events lay beyond the 1-hop horizon from the matched seed nodes.
2. **Multi-Quarter Trajectory Requirements**: When a benchmark question asks for a full-year progression across all 4 quarters, 1-hop traversal from a single metric seed often retrieves only 1 or 2 quarters.

### Validated Claim:
> **"Deterministic KG-RAG achieved an observed Evidence Sufficiency rate of 33.9% under its evaluated 1-hop retrieval configuration, primarily constrained by traversal horizon limitations across multi-quarter queries."**
