# 04. Hyperedge Construction Truth & Cardinality — APSEZ FY24

## 1. Hyperedge Breakdown

From [`05_hyperedge_cardinality_truth.json`](file:///d:/Internship/Paper%201/FINAL_TRUTH_AUDIT/05_hyperedge_cardinality_truth.json):

| Hyperedge Category | Construction Rule | Hyperedge Count | Ingested Event Count | Mean Events / Hyperedge |
| :--- | :--- | :---: | :---: | :---: |
| **Matched Multimodal** | Connected component size $>1$ on Stage 4 links ($\ge 0.70$) | **33** | **122** | **3.70** |
| **Transcript-Only** | Unlinked transcript events | **539** | **539** | **1.00** |
| **PPT-Only** | Unlinked presentation events | **457** | **457** | **1.00** |
| **Total Production Hyperedges** | — | **1,029** | **1,118** | **1.0865** |

---

## 2. Hyperedge Member Event Distribution
- **1-Event Singletons**: **996 hyperedges** (96.79%)
- **2-Event Pairs**: **17 hyperedges** (1.65%)
- **3-Event Triads**: **6 hyperedges** (0.58%)
- **4-Event Quads**: **3 hyperedges** (0.29%)
- **5–11 Member Events**: **7 hyperedges** (0.68%)
- **Maximum Event Cardinality**: **11 member events** (`HYPEREDGE_000008`).
