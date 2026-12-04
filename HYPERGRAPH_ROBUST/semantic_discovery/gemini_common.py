#!/usr/bin/env python3
"""
gemini_common.py — SHARED semantic-validation logic for direct (Mode 1) and
batch (Mode 2). Single source of truth for: model config, frozen prompt, JSON
schema, parser, response validation, deterministic post-validation, provenance,
classification. Direct and batch paths both call these functions — no duplication.

Runs where Google ADC is configured (project project-9f6b3e43-a6e6-4501-9d0,
us-central1). Uses ADC only — no API key, no service-account key.

CORRECTION #1 (this revision): Gemini `confidence` must be a number in [0,1].
Out-of-range or non-numeric confidence => PARSE_ERROR (never ACCEPT/REJECT).
"""
import json, re, hashlib, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = json.load(open(HERE / 'config.json', encoding='utf-8'))
MODEL = CONFIG['model']

# ----------------------------- frozen prompt -------------------------------- #
SYSTEM_INSTRUCTION = (
    "You are a financial data validator. You are given ONE candidate relation between "
    "financial events extracted from Adani Ports & SEZ (APSEZ) FY24 earnings-call transcripts "
    "and investor presentations. Your job is ONLY to decide whether the candidate's member "
    "events genuinely describe the SAME underlying financial relation, using only the "
    "information provided.\n\n"
    "STRICT RULES:\n"
    "- Do NOT invent entities, metrics, values, or units. Do NOT infer a missing unit.\n"
    "- Do NOT map a generic or empty entity (e.g. \"the company\", \"\", \"<none>\") to APSEZ or "
    "any specific entity. If the entity is generic/empty, treat entity identity as NOT established.\n"
    "- Do NOT merge events that refer to different entities or different metrics.\n"
    "- Judge equivalence of metric wording semantically (e.g. \"cargo volumes\" vs \"cargo volume\" "
    "may be the same; \"cargo volume\" vs \"net debt\" are not) but never force a match.\n"
    "- You are validating, not creating. You may flag member events that do not belong.\n"
    "- You have NO access to any benchmark, question set, or answer key, and must not assume one.\n"
    "Return ONLY JSON conforming to the provided schema."
)

USER_TEMPLATE = (
    "Relation type: {relation_type}   (H1 = same financial fact across transcript+presentation; "
    "H2 = same metric+entity across >=2 fiscal quarters; H3 = same metric+entity+dimension across >=2 quarters)\n\n"
    "Candidate:\n{candidate_json}\n\n"
    "Evaluate and answer every field:\n"
    "1 same_underlying_concept  2 same_entity  3 metric_semantically_equivalent\n"
    "4 differences_merely_linguistic  5 values_compatible  6 units_compatible\n"
    "7 temporally_coherent  8 unsupported_relationship_risk  9 decision (ACCEPT/REJECT/UNCERTAIN)\n"
    "Provide confidence (0..1), concise reasoning, and any flagged_non_member_event_ids."
)

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "same_underlying_concept":        {"type": "boolean"},
        "same_entity":                    {"type": "string", "enum": ["YES", "NO", "GENERIC_OR_EMPTY", "UNCERTAIN"]},
        "metric_semantically_equivalent": {"type": "boolean"},
        "differences_merely_linguistic":  {"type": "boolean"},
        "values_compatible":              {"type": "string", "enum": ["COMPATIBLE", "INCOMPATIBLE", "NOT_APPLICABLE"]},
        "units_compatible":               {"type": "string", "enum": ["COMPATIBLE", "INCOMPATIBLE", "UNKNOWN"]},
        "temporally_coherent":            {"type": "boolean"},
        "unsupported_relationship_risk":  {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]},
        "decision":                       {"type": "string", "enum": ["ACCEPT", "REJECT", "UNCERTAIN"]},
        "confidence":                     {"type": "number"},
        "reasoning":                      {"type": "string"},
        "flagged_non_member_event_ids":   {"type": "array", "items": {"type": "string"}},
    },
    "required": ["same_underlying_concept", "same_entity", "metric_semantically_equivalent",
                 "differences_merely_linguistic", "values_compatible", "units_compatible",
                 "temporally_coherent", "unsupported_relationship_risk", "decision",
                 "confidence", "reasoning", "flagged_non_member_event_ids"],
}

def _sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
PROMPT_HASH = _sha(SYSTEM_INSTRUCTION + "\n----\n" + USER_TEMPLATE)
SCHEMA_HASH = _sha(json.dumps(RESPONSE_SCHEMA, sort_keys=True))

def build_prompt(candidate_request: dict) -> str:
    return USER_TEMPLATE.format(relation_type=candidate_request['relation_type'],
                                candidate_json=json.dumps(candidate_request['candidate'], ensure_ascii=False, indent=1))

# ----------------------------- parsing / validation ------------------------- #
_REQUIRED = set(RESPONSE_SCHEMA['required'])
_ENUMS = {k: set(v['enum']) for k, v in RESPONSE_SCHEMA['properties'].items() if 'enum' in v}

def parse_response(raw_text: str):
    """Return (parsed_dict, error_or_None). Robust to code fences."""
    if raw_text is None:
        return None, 'EMPTY_RESPONSE'
    t = re.sub(r'```json|```', '', raw_text).strip()
    try:
        return json.loads(t), None
    except Exception as e:
        return None, f'JSON_DECODE_ERROR:{type(e).__name__}'

def validate_semantic_response(parsed: dict):
    """Schema validation. Returns list of errors ([] = valid).
    CORRECTION #1: confidence must be a real number in [0,1]; else it is an error
    that routes the candidate to PARSE_ERROR."""
    errs = []
    if not isinstance(parsed, dict):
        return ['NOT_AN_OBJECT']
    for k in _REQUIRED:
        if k not in parsed:
            errs.append(f'MISSING_FIELD:{k}')
    for k, allowed in _ENUMS.items():
        if k in parsed and parsed[k] not in allowed:
            errs.append(f'BAD_ENUM:{k}={parsed.get(k)!r}')
    for k in ('same_underlying_concept', 'metric_semantically_equivalent',
              'differences_merely_linguistic', 'temporally_coherent'):
        if k in parsed and not isinstance(parsed[k], bool):
            errs.append(f'BAD_BOOL:{k}')
    # --- confidence in [0,1] (CORRECTION #1) ---
    c = parsed.get('confidence', None)
    if isinstance(c, bool) or not isinstance(c, (int, float)):
        errs.append(f'CONFIDENCE_NOT_NUMERIC:{c!r}')
    elif not (0.0 <= float(c) <= 1.0):
        errs.append(f'CONFIDENCE_OUT_OF_RANGE:{c!r}')
    if 'flagged_non_member_event_ids' in parsed and not isinstance(parsed['flagged_non_member_event_ids'], list):
        errs.append('BAD_TYPE:flagged_non_member_event_ids')
    return errs

# ----------------------------- deterministic post-validation ---------------- #
def deterministic_postvalidate(candidate_request: dict, parsed: dict):
    """Re-check structure AFTER a Gemini ACCEPT. Returns (passed: bool, errors: list).
    Independent of Gemini; an ACCEPT is not sufficient."""
    c = candidate_request['candidate']
    rt = candidate_request['relation_type']
    members = c.get('members', [])
    errs = []
    # fiscal year
    years = set(m.get('year') for m in members)
    if years - {'FY24'}:
        errs.append(f'FISCAL_YEAR_NOT_ALL_FY24:{sorted(years)}')
    quarters = sorted(set(m.get('quarter') for m in members if m.get('quarter')))
    if rt in ('H2_TEMPORAL_TRAJECTORY', 'H3_ENTITY_DIMENSION_TRAJECTORY'):
        if len(quarters) < 2:
            errs.append(f'QUARTER_SPAN_LT_2:{quarters}')
    elif rt == 'H1_SAME_FINANCIAL_FACT':
        if len(quarters) != 1:
            errs.append(f'H1_NOT_SINGLE_QUARTER:{quarters}')
        mods = set(m.get('modality') for m in members)
        if mods != {'transcript', 'presentation'}:
            errs.append(f'H1_NOT_CROSS_MODAL:{sorted(mods)}')
    # compatible metric key (conservative canonical must agree within the candidate)
    metrics = set(m.get('canonical_metric') for m in members)
    if len(metrics) != 1:
        errs.append(f'CANON_METRIC_NOT_UNIQUE:{sorted(metrics)}')
    # unit compatibility (no conflicting KNOWN units)
    units = set(m.get('unit') for m in members if m.get('unit') and m.get('unit') != 'UNKNOWN')
    if len(units) > 1:
        errs.append(f'UNIT_CONFLICT:{sorted(units)}')
    # duplicate member
    ids = [m.get('event_id') for m in members]
    if len(ids) != len(set(ids)):
        errs.append('DUPLICATE_MEMBER_EVENT')
    # provenance present
    if not all(m.get('source_id') for m in members):
        errs.append('MISSING_PROVENANCE')
    # same-quarter value contradiction (distinct events, distinct single values)
    from collections import defaultdict
    byq = defaultdict(dict)
    for m in members:
        v = m.get('value_num')
        if v is None: continue
        byq[m.get('quarter')].setdefault(m.get('event_id'), set()).add(round(float(v), 4))
    for q, evmap in byq.items():
        singles = {e: next(iter(vs)) for e, vs in evmap.items() if len(vs) == 1}
        if len(set(singles.values())) > 1:
            errs.append(f'SAME_QUARTER_VALUE_CONTRADICTION:{q}')
    # conservative flagged-member policy: any Gemini-flagged non-member => reject whole group
    if parsed.get('flagged_non_member_event_ids'):
        errs.append(f"GEMINI_FLAGGED_NON_MEMBERS:{parsed['flagged_non_member_event_ids']}")
    return (len(errs) == 0), errs

# ----------------------------- classification ------------------------------- #
def classify(candidate_request, raw_text):
    """Full shared pipeline: parse -> validate -> (if ACCEPT) deterministic post-validate.
    Returns a result dict with SEPARATE gemini + deterministic decisions and a final bucket."""
    prov = {'candidate_key': candidate_request.get('candidate_key'),
            'relation_type': candidate_request['relation_type'],
            'prompt_hash': PROMPT_HASH, 'schema_hash': SCHEMA_HASH,
            'model': MODEL,
            'normalization_version': CONFIG['normalization_version'],
            'candidate_generation_version': CONFIG['candidate_generation_version'],
            'construction_version': CONFIG['construction_version'],
            'input_data_sha256': CONFIG['input_data_sha256']}
    parsed, perr = parse_response(raw_text)
    if perr:
        return {**prov, 'final_decision': 'PARSE_ERROR', 'parse_error': perr,
                'gemini_raw': raw_text, 'gemini_parsed': None,
                'gemini_decision': None, 'gemini_confidence': None,
                'deterministic_pass': None, 'deterministic_errors': None}
    verrs = validate_semantic_response(parsed)
    if verrs:
        return {**prov, 'final_decision': 'PARSE_ERROR', 'schema_errors': verrs,
                'gemini_raw': raw_text, 'gemini_parsed': parsed,
                'gemini_decision': parsed.get('decision'), 'gemini_confidence': parsed.get('confidence'),
                'deterministic_pass': None, 'deterministic_errors': None}
    gdec, gconf = parsed['decision'], float(parsed['confidence'])
    if gdec == 'UNCERTAIN':
        final = 'UNCERTAIN'; dpass, derrs = None, None
    elif gdec == 'REJECT':
        final = 'REJECT'; dpass, derrs = None, None
    else:  # ACCEPT -> deterministic gate
        dpass, derrs = deterministic_postvalidate(candidate_request, parsed)
        final = 'ACCEPT' if dpass else 'REJECT'
    return {**prov, 'final_decision': final,
            'gemini_raw': raw_text, 'gemini_parsed': parsed,
            'gemini_decision': gdec, 'gemini_confidence': gconf,
            'deterministic_pass': dpass, 'deterministic_errors': derrs}

# ----------------------------- Mode 1: DIRECT ------------------------------- #
def generate_direct(candidate_request: dict, max_retries=3):
    """Live Gemini 2.5 Flash direct call via ADC. Requires google-cloud-aiplatform."""
    import vertexai
    from vertexai.generative_models import GenerativeModel, GenerationConfig
    vertexai.init(project=CONFIG['gcp_project'], location=CONFIG['location'])
    model = GenerativeModel(MODEL, system_instruction=SYSTEM_INSTRUCTION)
    gc = GenerationConfig(temperature=CONFIG['generation']['temperature'],
                          max_output_tokens=CONFIG['generation']['max_output_tokens'],
                          response_mime_type='application/json', response_schema=RESPONSE_SCHEMA)
    delay = 1.0
    for attempt in range(max_retries + 1):
        try:
            resp = model.generate_content(build_prompt(candidate_request), generation_config=gc)
            raw = resp.candidates[0].content.parts[0].text
            return classify(candidate_request, raw)
        except Exception as e:
            if attempt >= max_retries:
                return {'candidate_key': candidate_request.get('candidate_key'),
                        'relation_type': candidate_request['relation_type'],
                        'final_decision': 'API_ERROR', 'api_error': f'{type(e).__name__}:{str(e)[:200]}',
                        'prompt_hash': PROMPT_HASH}
            time.sleep(delay); delay *= 2

# ----------------------------- Mode 2: BATCH -------------------------------- #
def build_batch_request(candidate_request: dict) -> dict:
    return {"custom_id": candidate_request['candidate_key'],
            "request": {"contents": [{"role": "user",
                          "parts": [{"text": build_prompt(candidate_request)}]}],
                        "systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
                        "generationConfig": {"temperature": CONFIG['generation']['temperature'],
                                             "maxOutputTokens": CONFIG['generation']['max_output_tokens'],
                                             "responseMimeType": "application/json",
                                             "responseSchema": RESPONSE_SCHEMA}}}
# submit_batch / poll_batch / download_batch_outputs are used only in Phase C.
