#!/usr/bin/env python3
"""
build_candidate_requests.py — deterministic (no Gemini). Enrich candidate groups
from candidate_analysis/ with per-member event details, producing request records
consumed identically by direct (pilot) and batch (full). Contains NO benchmark data.

Usage:
  python build_candidate_requests.py --candidates <pilot_candidates.jsonl|accepted_candidates.jsonl> \
    --transcript <..> --ppt <..> --out <requests.jsonl> [--relation H2_TEMPORAL_TRAJECTORY]
"""
import json, argparse, sys, re, hashlib
from pathlib import Path

# reuse the exact conservative normalization from the candidate-analysis stage
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'candidate_analysis'))
from candidate_analysis import canon_metric, canon_entity, canon_dim, norm_unit, parse_value  # noqa

def load_jsonl(fp): return [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]

def index_events(transcript_fp, ppt_fp):
    ev = {}
    for fp, modality in ((transcript_fp, 'transcript'), (ppt_fp, 'presentation')):
        for e in load_jsonl(fp):
            sa = e.get('semantic_annotation', {})
            ev[e['event_id']] = {
                'event_id': e['event_id'], 'modality': modality,
                'quarter': e.get('quarter'), 'year': e.get('year'),
                'source_id': e.get('slide_id') or e.get('chunk_id'),
                'chunk_id': e.get('chunk_id'), 'slide_id': e.get('slide_id'),
                'source_lineage': e.get('source_lineage', []),
                'description': (e.get('description') or e.get('event_title') or '')[:300],
                'raw_entities': sa.get('business_entities', []) or [],
                'raw_dimensions': sa.get('financial_dimensions', []) or [],
                'numerical_facts': sa.get('numerical_facts', []) or [],
                'financial_metrics': sa.get('financial_metrics', []) or [],
            }
    return ev

def member_for(ev_rec, canon_m):
    """Build one member view for a given canonical metric (value/unit from matching nf)."""
    val, unit, raw_metric = None, 'UNKNOWN', None
    for nf in ev_rec['numerical_facts']:
        if canon_metric(nf.get('metric')) == canon_m:
            raw_metric = nf.get('metric'); val = parse_value(nf.get('value')); unit = norm_unit(nf.get('unit'))
            break
    if raw_metric is None:
        for m in ev_rec['financial_metrics']:
            if canon_metric(m) == canon_m: raw_metric = m; break
    return {
        'event_id': ev_rec['event_id'], 'modality': ev_rec['modality'],
        'quarter': ev_rec['quarter'], 'year': ev_rec['year'],
        'raw_metric': raw_metric, 'canonical_metric': canon_m,
        'raw_entities': ev_rec['raw_entities'],
        'dimensions': sorted(set(canon_dim(d) for d in ev_rec['raw_dimensions'] if d)),
        'raw_value': None if val is None else val, 'value_num': val, 'unit': unit,
        'description_snippet': ev_rec['description'], 'source_id': ev_rec['source_id'],
        'chunk_id': ev_rec['chunk_id'], 'slide_id': ev_rec['slide_id'],
        'source_lineage': ev_rec['source_lineage'],
    }

def key_of(cand):
    raw = cand['relation_type'] + '|' + json.dumps(cand.get('key') or
          [cand.get('transcript_event'), cand.get('ppt_event')], sort_keys=True)
    return cand['relation_type'].split('_')[0] + ':' + hashlib.sha256(raw.encode()).hexdigest()[:16]

def build_request(cand, ev):
    rt = cand['relation_type']
    if rt.startswith('H1'):
        t, p = ev[cand['transcript_event']], ev[cand['ppt_event']]
        cm = (cand.get('shared_canon_metrics') or [None])[0]
        members = [member_for(t, cm) if cm else _bare(t), member_for(p, cm) if cm else _bare(p)]
        canon_metric_v, canon_entity_v, dim = cm, (cand.get('shared_canon_entities') or [None])[0], None
    else:
        cm = cand['canon_metric']; canon_entity_v = cand['canon_entity']; dim = cand.get('canon_dimension')
        members = [member_for(ev[eid], cm) for eid in cand['member_event_ids']]
        canon_metric_v = cm
    return {'candidate_key': key_of(cand), 'relation_type': rt,
            'pilot_category': cand.get('pilot_category'),
            'candidate': {'relation_type': rt, 'canonical_metric': canon_metric_v,
                          'canonical_entity': canon_entity_v, 'dimension': dim,
                          'quarters': cand.get('quarters'), 'members': members}}

def _bare(e):
    return {'event_id': e['event_id'], 'modality': e['modality'], 'quarter': e['quarter'],
            'year': e['year'], 'raw_metric': None, 'canonical_metric': None,
            'raw_entities': e['raw_entities'], 'dimensions': [], 'raw_value': None,
            'value_num': None, 'unit': 'UNKNOWN', 'description_snippet': e['description'],
            'source_id': e['source_id'], 'chunk_id': e['chunk_id'], 'slide_id': e['slide_id'],
            'source_lineage': e['source_lineage']}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--candidates', required=True); ap.add_argument('--transcript', required=True)
    ap.add_argument('--ppt', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--relation', default=None)
    a = ap.parse_args()
    ev = index_events(a.transcript, a.ppt)
    cands = load_jsonl(a.candidates)
    if a.relation: cands = [c for c in cands if c['relation_type'] == a.relation]
    reqs = [build_request(c, ev) for c in cands]
    with open(a.out, 'w', encoding='utf-8') as f:
        for r in reqs: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(f'built {len(reqs)} request records -> {a.out}')

if __name__ == '__main__':
    main()
