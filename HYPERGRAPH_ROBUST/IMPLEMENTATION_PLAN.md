# Semantic Discovery — Implementation Plan (Phase A)

Concrete engineering for the Gemini‑assisted semantic validation. **Nothing here is executed in Phase A.** GCP is already configured (project `project-9f6b3e43-a6e6-4501-9d0`, location `us-central1`, bucket `financial-rag-gemini-2026`, ADC). We use **ADC** — no API keys, no service‑account keys, no project change.

## 1. File plan (all under `HYPERGRAPH_ROBUST/`)
```
semantic_discovery/
├── config.json                     # project/location/bucket/model/versions/hashes (ADC; no keys)
├── gemini_common.py                # SHARED: model cfg, prompt builder, schema, parser, validators, provenance
│                                   #   generate_direct(candidate) -> result        (Mode 1)
│                                   #   build_batch_request(candidate) -> dict       (Mode 2 line)
│                                   #   submit_batch(jsonl_path,...) -> job_id        (Mode 2)
│                                   #   poll_batch(job_id) / download_batch_outputs(prefix)
│                                   #   parse_response(raw,candidate) -> parsed       (shared)
│                                   #   validate_semantic_response(parsed) -> errors  (shared)
│                                   #   deterministic_postvalidate(candidate,parsed) -> final (shared)
│                                   #   classify(final) -> ACCEPT|REJECT|UNCERTAIN|PARSE_ERROR
├── build_candidate_requests.py     # candidate_analysis/*.jsonl (+event descriptions) -> request records
├── run_pilot_direct.py             # Phase B: 25 pilot candidates via generate_direct  (NOT run in A)
├── run_full_batch.py               # Phase C: full H2 population via submit_batch       (NOT run in A)
├── deterministic_postvalidation.py # thin wrapper re-using gemini_common validators
├── pilot/
│   ├── pilot_candidates.jsonl       # DONE (25 cases, deterministic selection)
│   ├── pilot_direct_results.jsonl   # Phase B output
│   └── SEMANTIC_DISCOVERY_PILOT_REPORT.md
├── batch/
│   ├── batch_requests_h2.jsonl / batch_outputs_h2.jsonl / batch_job.json
├── accepted_relations.jsonl / rejected_relations.jsonl / uncertain_candidates.jsonl / parse_failures.jsonl
qa/
├── SEMANTIC_DISCOVERY_QA.md / relation_statistics.json / accepted_candidates.jsonl
├── rejected_candidates.jsonl / uncertain_candidates.jsonl / construction_statistics.json
construction/
└── build_hg1.py                     # additive HG-1 build (LATER, after QA)
```
Direct and batch share ALL semantic logic via `gemini_common.py` (single prompt, schema, parser, validators, provenance) — no duplication.

## 2. `config.json` (exact)
```json
{
  "gcp_project": "project-9f6b3e43-a6e6-4501-9d0",
  "location": "us-central1",
  "gcs_bucket": "financial-rag-gemini-2026",
  "auth": "application_default_credentials",
  "model": "gemini-2.5-flash",
  "generation": {"temperature": 0.0, "top_p": 1.0, "max_output_tokens": 1024,
                 "response_mime_type": "application/json"},
  "normalization_version": "v1_conservative_tier0_tier1",
  "candidate_generation_version": "v1",
  "construction_version": "HG1_v1",
  "prompt_hash": "<sha256 of frozen prompt template, filled at freeze time>",
  "schema_hash": "<sha256 of response schema>",
  "input_data_sha256": {
    "transcript": "748f2ea1c0c6ffbd019e434a4eed36de47ca113f537448b72f9929dfce3ba55f",
    "ppt": "2bea6eae0e51028f5b1f12fc887ba1b0813b0f7c786fe531b5ba4b77fee7d9cd",
    "links": "f314e83861d811211b832cf06f76fb689305e01487908b25bc08151faa618304"
  }
}
```

## 3. Exact Gemini prompt (frozen template; `{CANDIDATE_JSON}` is the only substitution)
**System instruction:**
```
You are a financial data validator. You are given ONE candidate relation between financial
events extracted from Adani Ports & SEZ (APSEZ) FY24 earnings-call transcripts and investor
presentations. Your job is ONLY to decide whether the candidate's member events genuinely
describe the SAME underlying financial relation, using only the information provided.

STRICT RULES:
- Do NOT invent entities, metrics, values, or units. Do NOT infer a missing unit.
- Do NOT map a generic or empty entity (e.g. "the company", "", "<none>") to APSEZ or any
  specific entity. If the entity is generic/empty, treat entity identity as NOT established.
- Do NOT merge events that refer to different entities or different metrics.
- Judge equivalence of metric wording semantically (e.g. "cargo volumes" vs "cargo volume"
  may be the same; "cargo volume" vs "net debt" are not) but never force a match.
- You are validating, not creating. You may flag member events that do not belong.
- You have NO access to any benchmark, question set, or answer key, and must not assume one.
Return ONLY JSON conforming to the provided schema.
```
**User content:**
```
Relation type: {relation_type}   (H1 = same financial fact across transcript+presentation;
  H2 = same metric+entity across >=2 fiscal quarters; H3 = same metric+entity+dimension across >=2 quarters)

Candidate:
{CANDIDATE_JSON}

Evaluate and answer every field:
1 same_underlying_concept  2 same_entity  3 metric_semantically_equivalent
4 differences_merely_linguistic  5 values_compatible  6 units_compatible
7 temporally_coherent  8 unsupported_relationship_risk  9 decision (ACCEPT/REJECT/UNCERTAIN)
Provide confidence (0..1), concise reasoning, and any flagged_non_member_event_ids.
```
`{CANDIDATE_JSON}` per member carries: `event_id, modality, quarter, raw_metric, canonical_metric,
raw_entities, canonical_entity, dimensions, raw_value, unit, description_snippet(≤300 chars),
source_id`. It contains **no** benchmark/gold/eval fields.

## 4. Exact response JSON schema (Vertex `response_schema`, OpenAPI subset)
```json
{
  "type": "object",
  "properties": {
    "same_underlying_concept":        {"type": "boolean"},
    "same_entity":                    {"type": "string", "enum": ["YES","NO","GENERIC_OR_EMPTY","UNCERTAIN"]},
    "metric_semantically_equivalent": {"type": "boolean"},
    "differences_merely_linguistic":  {"type": "boolean"},
    "values_compatible":              {"type": "string", "enum": ["COMPATIBLE","INCOMPATIBLE","NOT_APPLICABLE"]},
    "units_compatible":               {"type": "string", "enum": ["COMPATIBLE","INCOMPATIBLE","UNKNOWN"]},
    "temporally_coherent":            {"type": "boolean"},
    "unsupported_relationship_risk":  {"type": "string", "enum": ["LOW","MEDIUM","HIGH"]},
    "decision":                       {"type": "string", "enum": ["ACCEPT","REJECT","UNCERTAIN"]},
    "confidence":                     {"type": "number"},
    "reasoning":                      {"type": "string"},
    "flagged_non_member_event_ids":   {"type": "array", "items": {"type": "string"}}
  },
  "required": ["same_underlying_concept","same_entity","metric_semantically_equivalent",
    "differences_merely_linguistic","values_compatible","units_compatible","temporally_coherent",
    "unsupported_relationship_risk","decision","confidence","reasoning","flagged_non_member_event_ids"]
}
```

## 5. Direct interface (Mode 1) — exact signature & flow
```python
def generate_direct(candidate: dict) -> dict:
    # vertexai.init(project, location) via ADC; GenerativeModel("gemini-2.5-flash")
    # model.generate_content(build_prompt(candidate),
    #   generation_config={temperature:0, response_mime_type:"application/json",
    #                      response_schema: RESPONSE_SCHEMA, max_output_tokens:1024})
    # -> parse_response -> validate_semantic_response -> deterministic_postvalidate
    # returns {candidate_key, gemini_raw, gemini_parsed, gemini_decision, gemini_confidence,
    #          deterministic_pass, deterministic_errors, final_decision, provenance...}
```
Used for the pilot (25) and for one‑off debugging of ambiguous cases.

## 6. Batch interface (Mode 2) — exact signatures & flow
```python
def build_batch_request(candidate) -> dict          # {"custom_id","request":{contents,systemInstruction,generationConfig(+response_schema)}}
def submit_batch(requests_jsonl, gcs_input_uri, gcs_output_prefix) -> job_id
    # upload requests_jsonl to gs://financial-rag-gemini-2026/...; BatchPredictionJob.submit(
    #   source_model="gemini-2.5-flash", input_dataset=gcs_input_uri, output_uri_prefix=...)
def poll_batch(job_id) -> state                     # loop until SUCCEEDED/FAILED/CANCELLED
def download_batch_outputs(gcs_output_prefix) -> list
# each output -> parse_response -> validate_semantic_response -> deterministic_postvalidate  (SAME funcs as direct)
```
Same model, prompt, schema, validators, provenance as Mode 1.

## 7. Retry policy
- **Direct:** on 429/500/503/deadline → exponential backoff (1,2,4 s + jitter), max 3 retries; then record as `PARSE_ERROR`/`API_ERROR` (never dropped).
- **Batch:** after job completion, any missing/failed `custom_id` → collected and re‑submitted once as a small follow‑up batch; still‑failing → `parse_failures.jsonl`. Batch job IDs recorded in `batch/batch_job.json`.

## 8. Error handling & classification
Every candidate ends in exactly one bucket, nothing silently discarded:
`ACCEPT` (Gemini ACCEPT ∧ deterministic PASS) · `REJECT` (Gemini REJECT, or Gemini ACCEPT ∧ deterministic FAIL, or flagged non‑members) · `UNCERTAIN` (Gemini UNCERTAIN) · `PARSE_ERROR` (invalid/absent JSON or schema‑invalid) · `API_ERROR` (exhausted retries). Counts reconcile to the input population (asserted).

## 9. Validation rules (deterministic post‑validation, shared)
same FY (all FY24) · ≥2 distinct quarters (H2/H3) or same quarter (H1 cross‑modal) · compatible entity/dimension · compatible canonical metric · units not conflicting · no same‑quarter value contradiction · no duplicate member event · provenance present · relation‑specific structural constraints. Failure ⇒ FINAL=REJECT, with the failing rule recorded.

## 10. Provenance recording
Every result row and every constructed hyperedge stamps the full provenance list from `SEMANTIC_DISCOVERY_DESIGN.md §8` (member/source ids, metric/entity/dimension raw+canonical, numerical facts, Gemini decision+confidence+batch_id, prompt_hash, candidate_generation_version, normalization_version, construction_version, input_data_sha256).

## 11–14. Uncertainty / dedup / normalization‑versioning / hashes
As specified in the design (§7, §10, §9). Prompt and schema are frozen and hashed **before** any run; the hashes are written into `config.json` and every output row.

## 15–18. Expected workload (computed)
- **Requests:** pilot **25** (direct). First full run **H2 = 191** (batch). Later: H3 272, H1 115.
- **Tokens:** H2 ≈ 168K input / 67K output; all three ≈ 490K / 200K; pilot ≈ 25K / 9K.
- **Batch workload:** one job of 191 lines for H2 (single GCS input file, single output prefix).
- **Cost (illustrative, rates to confirm):** H2 ≈ $0.11–0.22; all three ≈ $0.27–0.55; pilot < $0.02. Token counts are firm; per‑token rates are assumptions to verify against current Vertex pricing. Not a cost‑stop trigger.

## Pilot candidate selection (Phase B input, already built — no Gemini)
`semantic_discovery/pilot/pilot_candidates.jsonl` — **25 cases**: H2 full‑year 4q (3), H2 multi‑entity high‑risk (4), H2 generic/empty entity (3), H2 clean 2q (2), H3 (3), H1 accepted (3), H1 semantic‑variant rejected (6), H2 metric‑semantic‑variant context (1). Covers all failure modes you listed.

## STOP — awaiting your decisions before Phase B
1. Approve this design + `config.json`.
2. **D‑1:** HG‑1 build unit = **H2** (recommended) or H3?
3. **D‑2:** candidate breadth = **(a) conservative** (recommended) or **(b) Tier‑2‑broadened** (needs your Tier‑2 approval)?
4. Confirm ADC/project/bucket as stated (no changes).
On approval I will run **Phase B (25‑case direct pilot)** only, then produce `SEMANTIC_DISCOVERY_PILOT_REPORT.md` and stop again before the full batch.
