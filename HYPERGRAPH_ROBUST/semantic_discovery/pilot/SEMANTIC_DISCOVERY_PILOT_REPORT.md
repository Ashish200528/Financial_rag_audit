# Semantic Discovery — Pilot Report (Phase B)

**Outcome: the pilot HARNESS is built and fully validated; the LIVE 25‑case Gemini pilot COULD NOT be executed from this session because Google ADC is not available in this cloud sandbox.** Per your execution/credential rules I stopped rather than switching anything or fabricating outputs. Both requested corrections are implemented. Nothing was built for HG‑1; no batch submitted; HG‑0 untouched.

## 0. The exact blocker (verbatim)
This session runs in an Anthropic cloud container, separate from the machine ("ashish") where your GCP/ADC was configured, and I have no shell on that machine (only file staging). Attempting ADC here:
```
google.auth.exceptions.DefaultCredentialsError:
Your default credentials were not found. To set up Application Default Credentials,
see https://cloud.google.com/docs/authentication/external/set-up-adc for more information.
```
`GOOGLE_APPLICATION_CREDENTIALS` unset · `~/.config/gcloud` absent · no GCE metadata · `google-cloud-aiplatform` not installed. The 25 live Gemini calls therefore cannot be issued from here. **You said you will resolve credentials/access yourself** — see §7 for the exact one‑line command to run the pilot on your configured machine and stage the results back.

## 1. Corrections implemented (both requested)
- **Correction #1 — confidence ∈ [0,1].** `gemini_common.validate_semantic_response` now rejects any `confidence` that is non‑numeric or outside [0,1]; such a response is routed to **PARSE_ERROR**, never ACCEPT/REJECT. Proven below.
- **Correction #2 — H1 count reconciliation.** Documented in `H1_CANDIDATE_COUNT_RECONCILIATION.md` (111 links/16‑pass = Stage‑4‑only view; 115 candidates/17‑accepted = full population incl. 4 independent exact‑match). No artifact altered.

## 2. Harness validation (executed here, no Gemini) — the deterministic half is proven
Synthetic responses were run through the **shared** `classify()` pipeline (the exact code the live pilot and full batch will use):
| Synthetic Gemini response | Final decision | Why |
| :-- | :-- | :-- |
| clean ACCEPT | **ACCEPT** | Gemini ACCEPT ∧ deterministic PASS |
| Gemini REJECT | **REJECT** | — |
| Gemini UNCERTAIN | **UNCERTAIN** | never auto‑accepted |
| confidence = 1.5 | **PARSE_ERROR** | Correction #1 (out of range) |
| confidence = −0.2 | **PARSE_ERROR** | Correction #1 |
| confidence = "high" | **PARSE_ERROR** | Correction #1 (non‑numeric) |
| decision = "MAYBE" | **PARSE_ERROR** | bad enum |
| malformed JSON | **PARSE_ERROR** | decode error |
| ACCEPT + flagged non‑member | **REJECT** | conservative deterministic gate |

This exercises: JSON parser, schema/enum validation, **confidence‑range correction**, ACCEPT/REJECT/UNCERTAIN/PARSE_ERROR routing, deterministic post‑validation (fiscal year, quarter span, cross‑modal, unique canonical metric, unit conflict, duplicate member, same‑quarter contradiction, provenance, flagged‑member policy), and 1:1 accounting.

## 3. Pilot input prepared (25/25, deterministic, no Gemini)
`pilot/pilot_requests.jsonl` — 25 enriched requests, categories: H2_full_year_4q (3), H2_multi_entity_high_risk (4), H2_generic_or_empty_entity (3), H2_clean_2q (2), H3 (3), H1_accepted (3), H1_semantic_variant_rejected (6), H2_metric_semantic_variant_context (1). Each member carries: event_id, modality, quarter, year, raw+canonical metric, raw entities, dimensions, value, unit, description snippet, source_id, chunk/slide id, lineage. No benchmark data is present in any request.

## 4. Ten manually inspectable candidates (full details) — `pilot/ten_inspectable_cases.json`
Representative rows (for your eyeball QA of the *candidates*, ahead of Gemini's decisions):
- **H2 full‑year 4q** — a `revenue @ apsez` Q1–Q4 series (clean trajectory; expected ACCEPT).
- **H2 multi‑entity high‑risk** — `agrisilo capacity @ apsez` Q3–Q4, members list entities `[APSEZ, Samstipur Agrisilos, Darbangha Agrisilos]` / `[APSEZ, Samastipur, Darbhanga]`, both value 1.2 mmt. Tests whether Gemini treats the shared `apsez` key as legitimate vs a multi‑entity false‑merge.
- **H2 generic/empty entity** — trajectory keyed on `<none>`/"the company"; tests that Gemini returns `same_entity = GENERIC_OR_EMPTY` (must not map to APSEZ) → expected not‑ACCEPT.
- **H1 semantic‑variant rejected** — `cargo throughput` ↔ `dry cargo volume` (Stage‑4 link, det‑rejected for metric mismatch); tests Gemini's semantic‑equivalence judgment (H1 is deferred, included only to validate prompt behavior).
The full 10 with all member descriptions are in the JSON file.

## 5. Live‑pilot sections — PENDING execution (cannot be produced without the live run)
The following require the 25 real Gemini calls and are intentionally **not** fabricated: decision distribution, confidence distribution, representative *Gemini‑accepted*/*Gemini‑rejected* cases, uncertain/parse‑error cases from real responses, and the semantic‑consistency / false‑merge / generic‑entity / multi‑entity behavioral findings. These will be filled the moment the 25 results are available.

## 6. Is the prompt/rules safe for the 191‑case batch? — preliminary
The **structural** safety is established: schema is strict, confidence is range‑guarded, UNCERTAIN never auto‑accepts, deterministic post‑validation independently guards every ACCEPT, and provenance/versioning/hashing are stamped on every row. **Semantic** safety (does Gemini follow the "no generic→APSEZ", "no invented entities/metrics", "judge don't force" rules?) **cannot be certified until the 25‑case live pilot is inspected.** Recommendation: do not launch the 191 batch until the pilot's real decisions pass review.

## 7. To run the live pilot on your configured machine (exact command)
On "ashish" (where ADC + `google-cloud-aiplatform` are set up), from `HYPERGRAPH_ROBUST/semantic_discovery/`:
```
pip install google-cloud-aiplatform            # if not already present
python run_pilot_direct.py \
    --requests pilot/pilot_requests.jsonl \
    --out      pilot/pilot_direct_results.jsonl
```
It prints the 25/25 accounting and writes `pilot/pilot_direct_results.jsonl` (each row: gemini_raw, gemini_parsed, gemini_decision, gemini_confidence, deterministic_pass/errors, final_decision, full provenance + the candidate members). **Stage that file back to me** and I will complete §5/§6 of this report (real distributions, representative cases, safety verdict) and only then propose the 191‑case batch.

*(Alternative, only if you prefer: tell me how you want this session to reach the project — but I will not create an API key or a service‑account key unless you explicitly decide to, per your instruction.)*

## 8. State
Corrections: done. Harness: validated. Pilot input: ready. Live Gemini decisions: **blocked on ADC (your action)**. HG‑1: not built. Batch: not submitted. Embeddings/FAISS: none. HG‑0: untouched.
