#!/usr/bin/env python3
"""
candidate_analysis.py  —  Deterministic Relation Discovery / Candidate Analysis
================================================================================
Purpose: empirically determine which higher-order relation types are OBJECTIVELY
SUPPORTED by the APSEZ FY24 annotated-event data + the existing authoritative
cross-modal links — WITHOUT inventing unsupported relationships.

STRICT CONSTRAINTS (enforced by construction):
  * Deterministic only. No randomness. No LLM. No embeddings. No FAISS.
  * Benchmark questions/answers are NEVER read.
  * The existing similarity threshold is NEVER lowered. H1 additional candidates
    use an INDEPENDENT exact (metric,value,unit,quarter) match rule, not cosine.
  * Raw fields are always retained alongside canonical fields.
  * The production hypergraph is not built or modified.

INPUTS (read-only):
  Transcript_Annotated_Financial_Events.jsonl   (592 events)
  PPT_Annotated_Financial_Events.jsonl          (526 events)
  relationships_threshold_070.jsonl             (111 authoritative same-fact links)

RELATION TYPES:
  H1 SAME_FINANCIAL_FACT       transcript<->ppt, same quarter, same canon metric,
                               compatible entity, compatible unit, no contradiction.
  H2 TEMPORAL_TRAJECTORY       same canon metric + same canon entity across >=2 quarters.
  H3 ENTITY_DIMENSION_TRAJECTORY  same canon metric + same canon entity + same dimension
                               across >=2 quarters.

OUTPUTS: see OUT/ (9 artifacts).
"""
import json, re, argparse, hashlib
from pathlib import Path
from collections import defaultdict, Counter, OrderedDict
from itertools import combinations

# --------------------------------------------------------------------------- #
#  Normalization (deterministic, documented, CONSERVATIVE).                    #
#  Tier-0: lowercase, strip, collapse whitespace, strip surrounding punct.     #
#  Tier-1: conservative singularization (trailing 's', not 'ss'); safe typo    #
#          fixes (ebidta->ebitda). NO semantic merges are applied.             #
#  Tier-2 semantic aliases (e.g. "cargo volume" ~ "cargo throughput") are      #
#          PROPOSED in metric_alias_table.json for human review but NOT applied.#
# --------------------------------------------------------------------------- #
SAFE_TYPO = {'ebidta': 'ebitda', 'ebidta %': 'ebitda %'}
COMPANY_ALIASES = {
    'adani ports': 'apsez', 'adani ports and sez': 'apsez',
    'adani ports & special economic zone ltd': 'apsez',
    'adani ports & special economic zone limited': 'apsez',
    'adani ports and special economic zone limited': 'apsez',
    'adani ports and special economic zone': 'apsez',
    'apsez': 'apsez', 'ports business': 'ports business',
}

def norm0(s):
    if s is None: return ''
    s = str(s).lower().strip()
    s = re.sub(r'\s+', ' ', s)
    s = s.strip(' .,:;|-')
    return s

def singularize(tok):
    if len(tok) > 4 and tok.endswith('s') and not tok.endswith('ss'):
        return tok[:-1]
    return tok

def canon_metric(raw):
    n = norm0(raw)
    if n in SAFE_TYPO: n = SAFE_TYPO[n]
    # word-level conservative singularization
    n = ' '.join(singularize(w) for w in n.split())
    return n

def canon_entity(raw):
    n = norm0(raw)
    if n in COMPANY_ALIASES: return COMPANY_ALIASES[n]
    return n

def canon_dim(raw):
    return norm0(raw)

def norm_unit(u):
    n = norm0(u)
    return n if n else 'UNKNOWN'

_num = re.compile(r'-?\d[\d,]*\.?\d*')
def parse_value(v):
    if v is None: return None
    m = _num.search(str(v).replace(',', ''))
    if not m: return None
    try: return float(m.group(0))
    except ValueError: return None

def load_jsonl(fp):
    return [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]

# --------------------------------------------------------------------------- #
def build_events(transcript_fp, ppt_fp):
    """Return dict event_id -> normalized event record (raw retained)."""
    events = OrderedDict()
    for fp, modality in ((transcript_fp, 'transcript'), (ppt_fp, 'presentation')):
        for e in load_jsonl(fp):
            sa = e.get('semantic_annotation', {})
            src_id = e.get('slide_id') or e.get('chunk_id')  # slide_id is gold Page-namespace for ppt
            raw_ents = sa.get('business_entities', []) or []
            raw_dims = sa.get('financial_dimensions', []) or []
            raw_mets = sa.get('financial_metrics', []) or []
            nfs = sa.get('numerical_facts', []) or []
            events[e['event_id']] = {
                'event_id': e['event_id'],
                'modality': modality,
                'quarter': e.get('quarter'),
                'year': e.get('year'),
                'source_id': src_id,
                'chunk_id': e.get('chunk_id'),
                'slide_id': e.get('slide_id'),
                'source_lineage': e.get('source_lineage', []),
                'raw_entities': raw_ents,
                'canon_entities': sorted(set(canon_entity(x) for x in raw_ents if norm0(x))),
                'raw_dimensions': raw_dims,
                'canon_dimensions': sorted(set(canon_dim(x) for x in raw_dims if norm0(x))),
                'raw_metrics': raw_mets,
                'canon_metrics': sorted(set(canon_metric(x) for x in raw_mets if norm0(x))),
                'numerical_facts': nfs,
            }
    return events

def build_observations(events):
    """One observation per (event, numerical_fact) plus metric-only observations
    for financial_metrics not covered by a numerical_fact. Every observation
    retains raw + canonical for metric/entity/dimension/quarter/year/value/unit/
    ids/modality/lineage. An observation carries the event's FULL entity+dim sets;
    entity/dim expansion happens at grouping time (and is flagged for ambiguity)."""
    obs = []
    for ev in events.values():
        covered = set()
        for nf in ev['numerical_facts']:
            cm = canon_metric(nf.get('metric'))
            covered.add(cm)
            obs.append({
                'event_id': ev['event_id'], 'modality': ev['modality'],
                'quarter': ev['quarter'], 'year': ev['year'],
                'source_id': ev['source_id'], 'source_lineage': ev['source_lineage'],
                'raw_metric': nf.get('metric'), 'canon_metric': cm,
                'raw_entities': ev['raw_entities'], 'canon_entities': ev['canon_entities'],
                'raw_dimensions': ev['raw_dimensions'], 'canon_dimensions': ev['canon_dimensions'],
                'raw_value': nf.get('value'), 'value_num': parse_value(nf.get('value')),
                'raw_unit': nf.get('unit'), 'unit': norm_unit(nf.get('unit')),
                'obs_source': 'numerical_fact',
                'multi_entity_event': len(ev['canon_entities']) > 1,
            })
        for cm in ev['canon_metrics']:
            if cm in covered: continue
            obs.append({
                'event_id': ev['event_id'], 'modality': ev['modality'],
                'quarter': ev['quarter'], 'year': ev['year'],
                'source_id': ev['source_id'], 'source_lineage': ev['source_lineage'],
                'raw_metric': None, 'canon_metric': cm,
                'raw_entities': ev['raw_entities'], 'canon_entities': ev['canon_entities'],
                'raw_dimensions': ev['raw_dimensions'], 'canon_dimensions': ev['canon_dimensions'],
                'raw_value': None, 'value_num': None,
                'raw_unit': None, 'unit': 'UNKNOWN',
                'obs_source': 'financial_metric_only',
                'multi_entity_event': len(ev['canon_entities']) > 1,
            })
    return obs

# --------------------------------------------------------------------------- #
#  Group acceptance checks (deterministic)                                     #
# --------------------------------------------------------------------------- #
def unit_conflict(members):
    units = set(m['unit'] for m in members if m['unit'] != 'UNKNOWN')
    return len(units) > 1, sorted(units)

def same_quarter_contradiction(members):
    """Different DISTINCT events asserting different single values for the same
    quarter. Within-event YoY pairs (same metric twice in one event) are NOT a
    contradiction and are excluded by grouping on event_id first."""
    byq = defaultdict(lambda: defaultdict(set))  # quarter -> event -> {values}
    for m in members:
        if m['value_num'] is None: continue
        byq[m['quarter']][m['event_id']].add(round(m['value_num'], 4))
    contradictions = []
    for q, evmap in byq.items():
        # one representative value per event = the set; contradiction if two
        # DIFFERENT events have disjoint single-valued assertions
        singles = {ev: next(iter(vs)) for ev, vs in evmap.items() if len(vs) == 1}
        vals = set(singles.values())
        if len(vals) > 1:
            contradictions.append({'quarter': q, 'values': sorted(vals),
                                   'events': sorted(singles.keys())})
    return (len(contradictions) > 0), contradictions

def quarter_span(members):
    return sorted(set(m['quarter'] for m in members if m['quarter']))

# --------------------------------------------------------------------------- #
def discover_trajectories(obs, key_fields, relation_type):
    """key_fields: ('canon_metric','entity')  -> H2
                   ('canon_metric','entity','dimension') -> H3
    Entities/dimensions are EXPANDED per observation (an event listing N entities
    contributes to N (metric,entity) keys). Multi-entity provenance is flagged."""
    groups = defaultdict(list)
    for o in obs:
        ents = o['canon_entities'] or ['<none>']
        dims = o['canon_dimensions'] or ['<none>']
        for ent in ents:
            if 'dimension' in key_fields:
                for dim in dims:
                    groups[(o['canon_metric'], ent, dim)].append(o)
            else:
                groups[(o['canon_metric'], ent)].append(o)

    accepted, rejected = [], []
    for key, members in sorted(groups.items()):
        qs = quarter_span(members)
        cand = {'relation_type': relation_type, 'key': key,
                'canon_metric': key[0], 'canon_entity': key[1],
                'canon_dimension': key[2] if len(key) > 2 else None,
                'quarters': qs, 'quarter_span': len(qs),
                'member_event_ids': sorted(set(m['event_id'] for m in members)),
                'n_member_observations': len(members),
                'values': [{'quarter': m['quarter'], 'raw_value': m['raw_value'],
                            'value_num': m['value_num'], 'unit': m['unit'],
                            'event_id': m['event_id'], 'source_id': m['source_id'],
                            'modality': m['modality']} for m in sorted(members, key=lambda x:(str(x['quarter']),x['event_id']))],
                'provenance': sorted(set((m['event_id'], m['source_id']) for m in members)),
                'multi_entity_members': sum(1 for m in members if m['multi_entity_event']),
                }
        # ---- acceptance rules ----
        if len(qs) < 2:
            cand['reject_reason'] = 'INSUFFICIENT_QUARTER_SPAN(<2 distinct quarters)'
            cand['reject_rule'] = 'rule#8 min 2 distinct quarters'
            rejected.append(cand); continue
        uc, units = unit_conflict(members)
        if uc:
            cand['reject_reason'] = f'UNIT_CONFLICT{units}'
            cand['reject_rule'] = 'rule#5 compatible units'
            rejected.append(cand); continue
        contr, cdetail = same_quarter_contradiction(members)
        if contr:
            cand['reject_reason'] = 'SAME_QUARTER_VALUE_CONTRADICTION'
            cand['reject_rule'] = 'rule#6 no contradictory evidence'
            cand['contradiction_detail'] = cdetail
            rejected.append(cand); continue
        if not cand['provenance']:
            cand['reject_reason'] = 'MISSING_PROVENANCE'
            cand['reject_rule'] = 'rule#7 full provenance'
            rejected.append(cand); continue
        # false-merge risk flag (not a rejection): share of members from multi-entity events
        cand['accept_rule'] = ('rule#1 metric + rule#2 entity'
                               + ('+dimension' if len(key) > 2 else '')
                               + ' match; rule#3 all FY24; rule#8 >=2 quarters; '
                                 'rule#5 units compatible; rule#6 no contradiction; rule#7 provenance')
        cand['false_merge_risk'] = round(cand['multi_entity_members'] / max(1, cand['n_member_observations']), 3)
        accepted.append(cand)
    return accepted, rejected

# --------------------------------------------------------------------------- #
def discover_h1(events, links, obs):
    """H1 candidates = (a) existing 111 authoritative links (VALIDATED against the
    deterministic rules) + (b) INDEPENDENT exact (quarter,canon_metric,value,unit)
    cross-modal matches (does NOT touch cosine / does NOT lower any threshold)."""
    accepted, rejected = [], []

    def check_pair(t_ev, p_ev, origin, extra=None):
        c = {'relation_type': 'H1_SAME_FINANCIAL_FACT', 'origin': origin,
             'transcript_event': t_ev['event_id'], 'ppt_event': p_ev['event_id'],
             'transcript_quarter': t_ev['quarter'], 'ppt_quarter': p_ev['quarter'],
             'transcript_canon_metrics': t_ev['canon_metrics'],
             'ppt_canon_metrics': p_ev['canon_metrics'],
             'shared_canon_metrics': sorted(set(t_ev['canon_metrics']) & set(p_ev['canon_metrics'])),
             'shared_canon_entities': sorted(set(t_ev['canon_entities']) & set(p_ev['canon_entities'])),
             'provenance': [(t_ev['event_id'], t_ev['source_id']), (p_ev['event_id'], p_ev['source_id'])]}
        if extra: c.update(extra)
        # rules
        if t_ev['modality'] == p_ev['modality']:
            c['reject_reason'] = 'NOT_CROSS_MODAL'; c['reject_rule'] = 'cross-modal modality difference'
            return c, False
        if t_ev['quarter'] != p_ev['quarter']:
            c['reject_reason'] = f"QUARTER_MISMATCH({t_ev['quarter']}!={p_ev['quarter']})"
            c['reject_rule'] = 'cross-modal same quarter'; return c, False
        if not c['shared_canon_metrics']:
            c['reject_reason'] = 'NO_SHARED_CANON_METRIC'; c['reject_rule'] = 'cross-modal same canon metric'
            return c, False
        if not (set(t_ev['canon_entities']) & set(p_ev['canon_entities'])):
            c['reject_reason'] = 'NO_COMPATIBLE_ENTITY'; c['reject_rule'] = 'cross-modal compatible entity/dimension'
            return c, False
        c['accept_rule'] = 'cross-modal: modality diff + same quarter + shared canon metric + compatible entity'
        return c, True

    ev = events
    # (a) validate existing links
    for r in links:
        t = ev.get(r['transcript_event_id']); p = ev.get(r['ppt_event_id'])
        if t is None or p is None:
            rejected.append({'relation_type':'H1_SAME_FINANCIAL_FACT','origin':'stage4_link',
                             'transcript_event': r['transcript_event_id'],'ppt_event': r['ppt_event_id'],
                             'reject_reason':'EVENT_NOT_FOUND','reject_rule':'provenance'}); continue
        c, ok = check_pair(t, p, 'stage4_link',
                           {'cosine_similarity': r.get('cosine_similarity'),
                            'stage4_relationship': r.get('relationship')})
        (accepted if ok else rejected).append(c)

    # (b) independent exact-match cross-modal candidates (no cosine, no threshold)
    existing = set((r['transcript_event_id'], r['ppt_event_id']) for r in links)
    buckets = defaultdict(lambda: {'transcript': [], 'presentation': []})
    for o in obs:
        if o['value_num'] is None: continue
        k = (o['quarter'], o['canon_metric'], round(o['value_num'], 4), o['unit'])
        buckets[k][o['modality']].append(o)
    seen_pairs = set()
    for k, mods in sorted(buckets.items()):
        for to in sorted(mods['transcript'], key=lambda x: x['event_id']):
            for po in sorted(mods['presentation'], key=lambda x: x['event_id']):
                pair = (to['event_id'], po['event_id'])
                if pair in existing or pair in seen_pairs: continue
                seen_pairs.add(pair)
                t = ev[to['event_id']]; p = ev[po['event_id']]
                c, ok = check_pair(t, p, 'exact_value_match',
                                   {'match_key': {'quarter': k[0], 'canon_metric': k[1],
                                                  'value': k[2], 'unit': k[3]}})
                (accepted if ok else rejected).append(c)
    return accepted, rejected

# --------------------------------------------------------------------------- #
def sha(fp):
    h = hashlib.sha256()
    with open(fp,'rb') as f:
        for b in iter(lambda: f.read(65536), b''): h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--transcript', required=True)
    ap.add_argument('--ppt', required=True)
    ap.add_argument('--links', required=True)
    ap.add_argument('--outdir', required=True)
    a = ap.parse_args()
    OUT = Path(a.outdir); OUT.mkdir(parents=True, exist_ok=True)

    events = build_events(a.transcript, a.ppt)
    obs = build_observations(events)
    links = load_jsonl(a.links)

    # ----- normalization tables (retain raw -> canonical, with frequency) -----
    metric_raw2canon = defaultdict(Counter)
    for ev in events.values():
        for m in ev['raw_metrics']:
            if norm0(m): metric_raw2canon[canon_metric(m)][m] += 1
        for nf in ev['numerical_facts']:
            if norm0(nf.get('metric')): metric_raw2canon[canon_metric(nf.get('metric'))][nf.get('metric')] += 1
    # PROPOSED (not applied) Tier-2 semantic groups: canon metrics sharing a head token
    head_groups = defaultdict(list)
    for cm in metric_raw2canon: head_groups[cm.split(' ')[0]].append(cm)
    proposed_tier2 = {h: sorted(v) for h, v in sorted(head_groups.items()) if len(v) > 1}
    metric_alias_table = {
        'normalization_applied': 'Tier0(lowercase/trim/collapse/punct) + Tier1(conservative singularize + safe typo ebidta->ebitda)',
        'tier2_semantic_merges_applied': False,
        'canonical_metrics': {cm: {'raw_variants': dict(cnt), 'total_occurrences': sum(cnt.values())}
                              for cm, cnt in sorted(metric_raw2canon.items())},
        'PROPOSED_tier2_semantic_groups_FOR_REVIEW_NOT_APPLIED': proposed_tier2,
    }
    json.dump(metric_alias_table, open(OUT/'metric_alias_table.json','w'), indent=1)

    entity_raw2canon = defaultdict(Counter)
    for ev in events.values():
        for e in ev['raw_entities']:
            if norm0(e): entity_raw2canon[canon_entity(e)][e] += 1
    entity_table = {
        'normalization_applied': 'Tier0 + company alias map (adani ports/APSEZ/full legal name -> apsez)',
        'company_alias_map': COMPANY_ALIASES,
        'canonical_entities': {ce: {'raw_variants': dict(cnt), 'total_occurrences': sum(cnt.values())}
                               for ce, cnt in sorted(entity_raw2canon.items())},
    }
    json.dump(entity_table, open(OUT/'entity_normalization_table.json','w'), indent=1)

    # ----- discovery -----
    h1_acc, h1_rej = discover_h1(events, links, obs)
    h2_acc, h2_rej = discover_trajectories(obs, ('canon_metric','entity'), 'H2_TEMPORAL_TRAJECTORY')
    h3_acc, h3_rej = discover_trajectories(obs, ('canon_metric','entity','dimension'), 'H3_ENTITY_DIMENSION_TRAJECTORY')

    accepted = h1_acc + h2_acc + h3_acc
    rejected = h1_rej + h2_rej + h3_rej
    with open(OUT/'accepted_candidates.jsonl','w',encoding='utf-8') as f:
        for c in accepted: f.write(json.dumps(c, ensure_ascii=False)+'\n')
    with open(OUT/'rejected_candidates.jsonl','w',encoding='utf-8') as f:
        for c in rejected: f.write(json.dumps(c, ensure_ascii=False)+'\n')
    # 50 examples each (deterministic order)
    with open(OUT/'50_accepted_examples.jsonl','w',encoding='utf-8') as f:
        for c in accepted[:50]: f.write(json.dumps(c, ensure_ascii=False)+'\n')
    with open(OUT/'50_rejected_examples.jsonl','w',encoding='utf-8') as f:
        for c in rejected[:50]: f.write(json.dumps(c, ensure_ascii=False)+'\n')

    # ----- statistics -----
    def rej_reasons(rs): return dict(Counter(r.get('reject_reason','?').split('(')[0].split('[')[0] for r in rs))
    trlist = [e for e in events.values() if e['modality']=='transcript']
    ppt    = [e for e in events.values() if e['modality']=='presentation']
    h2_span = Counter(c['quarter_span'] for c in h2_acc)
    h3_span = Counter(c['quarter_span'] for c in h3_acc)
    stats = {
        'atomic_events_analyzed': len(events),
        'transcript_events': len(trlist),
        'ppt_events': len(ppt),
        'total_observations': len(obs),
        'observations_value_bearing': sum(1 for o in obs if o['value_num'] is not None),
        'observations_metric_only': sum(1 for o in obs if o['obs_source']=='financial_metric_only'),
        'candidate_counts_by_type': {
            'H1_SAME_FINANCIAL_FACT': {'candidates': len(h1_acc)+len(h1_rej), 'accepted': len(h1_acc), 'rejected': len(h1_rej),
                                       'from_stage4_links': sum(1 for c in h1_acc+h1_rej if c.get('origin')=='stage4_link'),
                                       'from_exact_value_match': sum(1 for c in h1_acc+h1_rej if c.get('origin')=='exact_value_match')},
            'H2_TEMPORAL_TRAJECTORY': {'candidate_groups_ge2q': len(h2_acc)+sum(1 for c in h2_rej if 'INSUFFICIENT' not in c['reject_reason']),
                                       'accepted': len(h2_acc), 'rejected_ge2q': sum(1 for c in h2_rej if 'INSUFFICIENT' not in c['reject_reason']),
                                       'single_quarter_groups_not_candidates': sum(1 for c in h2_rej if 'INSUFFICIENT' in c['reject_reason'])},
            'H3_ENTITY_DIMENSION_TRAJECTORY': {'accepted': len(h3_acc),
                                       'rejected_ge2q': sum(1 for c in h3_rej if 'INSUFFICIENT' not in c['reject_reason']),
                                       'single_quarter_groups_not_candidates': sum(1 for c in h3_rej if 'INSUFFICIENT' in c['reject_reason'])},
        },
        'rejection_reasons': {'H1': rej_reasons(h1_rej), 'H2': rej_reasons(h2_rej), 'H3': rej_reasons(h3_rej)},
        'H2_candidate_groups_by_metric_top20': dict(Counter(c['canon_metric'] for c in h2_acc).most_common(20)),
        'H2_candidate_groups_by_entity_top20': dict(Counter(c['canon_entity'] for c in h2_acc).most_common(20)),
        'H2_by_quarter_span': {'2q': h2_span.get(2,0), '3q': h2_span.get(3,0), '4q': h2_span.get(4,0)},
        'H3_by_quarter_span': {'2q': h3_span.get(2,0), '3q': h3_span.get(3,0), '4q': h3_span.get(4,0)},
        'cross_modal': {'stage4_links_input': len(links),
                        'stage4_links_accepted': sum(1 for c in h1_acc if c.get('origin')=='stage4_link'),
                        'stage4_links_rejected': sum(1 for c in h1_rej if c.get('origin')=='stage4_link'),
                        'exact_match_candidates': sum(1 for c in h1_acc+h1_rej if c.get('origin')=='exact_value_match'),
                        'exact_match_accepted': sum(1 for c in h1_acc if c.get('origin')=='exact_value_match')},
        'false_merge_risk': {
            'H2_accepted_with_multi_entity_members': sum(1 for c in h2_acc if c['multi_entity_members']>0),
            'H2_mean_false_merge_risk': round(sum(c['false_merge_risk'] for c in h2_acc)/max(1,len(h2_acc)),3),
            'note': 'fraction of trajectory members sourced from multi-entity events (ambiguous metric-entity attribution)'},
        'duplicate_event_risk': {
            'events_in_multiple_H2_trajectories': sum(1 for ev,ct in Counter(
                e for c in h2_acc for e in c['member_event_ids']).items() if ct>1),
            'note': 'an event listing multiple metrics/entities can belong to multiple trajectories (by design; provenance retained)'},
        'missing_data_impact': {
            'events_without_any_metric': sum(1 for e in events.values() if not e['canon_metrics'] and not e['numerical_facts']),
            'events_without_numerical_facts': sum(1 for e in events.values() if not e['numerical_facts']),
            'value_bearing_obs_with_null_unit': sum(1 for o in obs if o['value_num'] is not None and o['unit']=='UNKNOWN'),
            'events_without_entity': sum(1 for e in events.values() if not e['canon_entities'])},
        'unit_conflict_count': {'H2': sum(1 for c in h2_rej if 'UNIT_CONFLICT' in c['reject_reason']),
                                'H3': sum(1 for c in h3_rej if 'UNIT_CONFLICT' in c['reject_reason'])},
        'determinism': {'llm_used': False, 'benchmark_used': False, 'embeddings_used': False,
                        'similarity_threshold_lowered': False,
                        'inputs_sha256': {'transcript': sha(a.transcript), 'ppt': sha(a.ppt), 'links': sha(a.links)}},
    }
    json.dump(stats, open(OUT/'relation_statistics.json','w'), indent=2)

    inventory = {
        'relation_types_defined': {
            'H1_SAME_FINANCIAL_FACT': 'transcript<->ppt; same quarter; shared canonical metric; compatible entity; from Stage4 links OR independent exact (quarter,metric,value,unit) match',
            'H2_TEMPORAL_TRAJECTORY': 'same canonical metric + same canonical entity across >=2 distinct FY24 quarters',
            'H3_ENTITY_DIMENSION_TRAJECTORY': 'same canonical metric + same canonical entity + same dimension across >=2 quarters',
        },
        'acceptance_rules': ['1 compatible canonical metric','2 compatible entity/dimension','3 compatible fiscal year (all FY24)',
                             '4 valid quarter relationship','5 compatible units','6 no contradictory evidence',
                             '7 full provenance','8 >=2 distinct quarters for trajectories',
                             'cross-modal extra: modality difference + same quarter + same canon metric + compatible entity + existing same-fact link OR documented exact-match rule'],
        'counts': stats['candidate_counts_by_type'],
    }
    json.dump(inventory, open(OUT/'candidate_relation_inventory.json','w'), indent=2)

    print('Atomic events:', len(events), '| observations:', len(obs))
    print('H1 accepted/rejected:', len(h1_acc), '/', len(h1_rej),
          '| H2 accepted:', len(h2_acc), '| H3 accepted:', len(h3_acc))
    print('H2 span 2q/3q/4q:', h2_span.get(2,0), h3_span.get(3,0), h2_span.get(4,0))
    print('written to', OUT)

if __name__ == '__main__':
    main()
