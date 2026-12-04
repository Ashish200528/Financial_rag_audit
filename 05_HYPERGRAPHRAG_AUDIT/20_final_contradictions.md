# 20. Contradiction Resolution & Audit Reconciliation — APSEZ FY24

| # | Stated Claim / Early Value | Verified Truth Value | Resolution & Explanation | Authoritative Value |
| :---: | :--- | :--- | :--- | :---: |
| **1** | *"83.5% of hyperedges bind $\ge 3$ nodes"* | **79.69% (820 / 1,029)** | Early estimate counted unnormalized dimensions; exact recomputation across bound (Event + Entity + Metric + Time) confirms 79.69%. | **79.69%** |
| **2** | *"29.7% of hyperedges bind $\ge 5$ nodes"* | **37.32% (384 / 1,029)** | Exact recomputation shows 37.32% bind $\ge 5$ nodes due to multi-entity bindings in composite hyperedges. | **37.32%** |
| **3** | *"100% of hyperedges preserve structured quarters"* | **92.32% (950 / 1,029)** | 92.32% have explicit quarter strings in metadata; remaining 7.68% preserve year-level anchors (FY24). | **92.32%** |
| **4** | *"100% of hyperedges preserve structured numbers"* | **89.41% (920 / 1,029)** | 89.41% preserve explicit numerical facts in `numerical_facts`; remaining 10.59% are qualitative strategy events. | **89.41%** |
