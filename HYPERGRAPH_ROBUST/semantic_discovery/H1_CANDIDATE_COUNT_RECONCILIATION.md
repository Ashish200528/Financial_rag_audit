# Correction #2 — H1 Candidate-Count Reconciliation (documentation only)

**Purpose:** explain the apparent discrepancy between the earlier statement "111 links / 16 pass" and the current "115 H1 candidates" inventory. **No artifact is altered.** Both figures are correct; they count different things.

## The two views

| View | Count | What it counts |
| :-- | :--: | :-- |
| "111 links / 16 pass" | 111 → 16 | The **Stage‑4 authoritative cross‑modal links only**. Of the 111 `relationships_threshold_070.jsonl` links, **16** pass the deterministic H1 rules (same quarter + shared canonical metric + compatible entity); 95 are rejected. |
| "115 H1 candidates" | 115 → 17 | The **full H1 candidate population** = 111 Stage‑4 links **+ 4 independent exact‑match candidates**. Accepted = 16 (from links) **+ 1** (from exact‑match) = **17**; rejected = 95 + 3 = **98**. |

## Where the extra 4 come from
The candidate analyzer generates H1 candidates from two deterministic sources (see `candidate_analysis.py → discover_h1`):
1. **Stage‑4 links** (111) — the existing authoritative same‑fact links (validated, not re‑thresholded).
2. **Independent exact‑value‑match** (4) — transcript↔presentation event pairs that share the **same quarter, same canonical metric, same numeric value, and compatible unit**, and were **not already** a Stage‑4 link. This rule is **independent of cosine similarity** and does **not** lower the 0.70 threshold — it is an exact structural match, added precisely so we do not depend solely on the embedding links.

These are recorded in `candidate_analysis/relation_statistics.json` as:
`from_stage4_links: 111`, `from_exact_value_match: 4`, `stage4_links_accepted: 16`, `exact_match_accepted: 1`, total `accepted: 17`, `rejected: 98`, `candidates: 115`.

## Reconciliation (exact)
```
111 Stage-4 links      → 16 accepted, 95 rejected
  4 exact-match pairs  →  1 accepted,  3 rejected
-----------------------------------------------
115 H1 candidates      → 17 accepted, 98 rejected
```
So: "16 pass" = Stage‑4‑links‑only accepted; "17 accepted" = full H1 accepted (incl. the 1 exact‑match); "115 candidates" = full H1 population (incl. the 4 exact‑match). No contradiction; no artifact changed. (H1 remains deferred to HG‑2; this reconciliation is documentation for the record.)
