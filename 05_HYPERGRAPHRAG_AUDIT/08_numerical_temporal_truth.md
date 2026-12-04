# 08. Numerical & Temporal Information Preservation Truth — APSEZ FY24

## 1. Quantitative Preservation Metrics ($N=1,029$)

| Field / Attribute | Preservation Mechanism | Percentage ($N=1,029$) | Evaluation |
| :--- | :--- | :---: | :--- |
| **Fiscal Quarter / Period** | Structurally stored in `semantic.time_periods` | **92.32%** | Explicit quarter/period string |
| **Fiscal Year (FY23/FY24)** | Structurally stored in `semantic.time_periods` | **98.64%** | Explicit fiscal year anchor |
| **Numerical Values (Values, Margins)** | Preserved in `numerical_facts` & event descriptions | **89.41%** | Quantitative figures preserved |
| **Units & Currencies** | Preserved in `numerical_facts` & joined source prose | **100.0%** | Full unit recovery during context join |

---

## 2. Verification of the Claim
- **Correction**: While 100% of hyperedges preserve temporal and numerical facts in their joined context text, **92.3% of hyperedges preserve explicit quarter strings structurally** in `semantic.time_periods`, and **89.4% preserve explicit numerical facts structurally** in `numerical_facts`.
