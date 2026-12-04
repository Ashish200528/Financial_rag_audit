# 12. Representative Failure Case Studies: KG-RAG — APSEZ FY24

## 1. Failure Case 1: Traversal Horizon Limitation (`Q001`)
- **Question**: *"Beyond the significant reduction in forex losses, what were the primary drivers of your underlying operational EBITDA growth in fiscal year 2024?"*
- **Phase A Extracted Seeds**: `METRIC::EBITDA`, `TIME::FY24`.
- **Gold Evidence Requirement**: 11 items across Ports, Logistics, International segments in Q1–Q4.
- **Traversal Behavior**: 1-hop traversal from `METRIC::EBITDA` retrieved top full-year summary events, but failed to traverse multi-hop paths to detailed quarterly segment drivers (e.g. logistics volume TEU growth in Q2/Q3).
- **Result**: Precision@5 = 0.20, Recall@5 = 0.0476, Sufficiency = `Insufficient`.
- **Diagnosis**: Gold events existed in graph, but lay beyond the 1-hop traversal horizon.

---

## 2. Failure Case 2: Lexical Seed Match Failure (`Q065`)
- **Question**: *"Detail the progress and commissioning status of the transshipment port project at Vizhinjam during FY24."*
- **Phase A Extracted**: `entities: ["Vizhinjam transshipment port"]`.
- **Graph State**: Graph contains `ENTITY::Vizhinjam` (without "transshipment port").
- **Traversal Behavior**: Exact string match failed to match `ENTITY::Vizhinjam`, resulting in zero seed anchors and zero retrieved events.
- **Result**: Precision@5 = 0.00, Recall@5 = 0.00, Sufficiency = `Insufficient`.
- **Diagnosis**: Lexical string mismatch between query understanding output and graph canonical node IDs.

---

## 3. Failure Case 3: Evaluation Unit Mismatch (`Q012`)
- **Question**: *"What was the quarterly trend of total cargo volume handled by APSEZ across all four quarters of FY24?"*
- **Retrieved Events**: 4 events representing Q1, Q2, Q3, and Q4 cargo volumes.
- **Answer Generated**: Perfectly accurate 4-quarter numbers (101.4 MMT, 101.2 MMT, 108.6 MMT, 108.8 MMT).
- **Layer 1 Evaluation Result**: Precision@5 = 0.20, Recall@5 = 0.0714 (because 14 gold chunks were required, but only 4 events were retrieved).
- **Layer 3 Evaluation Result**: Faithfulness = 1.00, Correctness = 0.95.
- **Diagnosis**: Evaluation unit mismatch; the answer is complete and factual, but Layer 1 Recall@5 is penalized by chunk-level gold counting.
