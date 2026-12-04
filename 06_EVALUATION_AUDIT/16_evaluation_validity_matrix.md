# 16. Final Evaluation Validity Matrix — APSEZ FY24

| Evaluation Component | Mathematically Correct? | Cross-Arch Comparable? | Risk / Bias Level | Forensic Evidence & Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Benchmark Suite ($N=115$)** | **YES** | **YES** | **LOW** | 100% identical 115 questions across all systems. |
| **Gold Answer References** | **YES** | **YES** | **LOW** | 100% identical expert financial ground truth. |
| **Gold Evidence Pointers** | **YES** | **PARTIALLY** | **MEDIUM** | Annotated at chunk level; causes granularity mismatch for KG & HyperGraph. |
| **Precision@5 / Recall@5** | **YES** | **PARTIALLY** | **MEDIUM** | Statistically valid, but affected by retrieval unit granularity. |
| **Hit Rate@5 / MRR@5** | **YES** | **YES** | **LOW** | Robust measure of first relevant evidence reachability. |
| **Context Useful / Noise** | **YES** | **YES** | **LOW** | Cleanly separates focused context from irrelevant noise. |
| **Evidence Sufficiency** | **YES** | **YES** | **LOW** | Consistently evaluates Complete vs Partial evidence support. |
| **RAGAS Faithfulness** | **YES** | **YES** | **LOW** | Highly reliable measure of factual context adherence. |
| **RAGAS Answer Relevancy** | **YES** | **NO** | **HIGH** | Distorted by 0.00 scores on faithful abstention answers. |
| **RAGAS Correctness** | **YES** | **YES** | **LOW** | Reliable metric for multi-entity numerical financial QA. |
| **BERTScore / BGE Cosine** | **YES** | **YES** | **MEDIUM** | Lexically robust, but insensitive to fine numerical changes. |
| **Standardized Latency** | **YES** | **YES** | **LOW** | Retrieval-only timing is cleanly benchmarked. |
| **Token Accounting** | **YES** | **YES** | **LOW** | Tiktoken `cl100k_base` consistently applied across all systems. |
