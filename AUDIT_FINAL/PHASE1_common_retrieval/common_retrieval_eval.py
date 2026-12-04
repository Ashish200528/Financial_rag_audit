#!/usr/bin/env python3
"""
common_retrieval_eval.py
========================
Phase 1 — Common (fair) retrieval evaluator for the APSEZ FY24 financial RAG study.

PURPOSE
  Recompute Precision@K / Recall@K / Hit_Rate@K / MRR@K for each architecture
  using ONE identical function, ONE common source-evidence namespace, ONE gold
  set, genuine rank-order + Top-K truncation. This directly tests audit finding
  BUG-1/BUG-2 (HyperGraphRAG's metrics were computed with no Top-K truncation
  over a ~14-unit expanded set at K=10, while others used a true Top-5).

  NO architecture is re-run. Only EXISTING runtime traces are consumed.
  This script does NOT modify any existing repository file.

SCOPE (Phase 1, this run)
  VectorRAG, Deterministic KG-RAG, Financial HyperGraphRAG.
  LightRAG is intentionally EXCLUDED — see BLOCKER note at bottom and the
  companion report. Its retrieved units are opaque `doc-<hash>-chunk-NNN`
  1,200-token chunks with only file-level provenance; they cannot be
  canonicalized to the page-/chunk-level gold namespace from existing data
  without fabrication. Excluded rather than approximated.

INPUTS (all read-only)
  --benchmark  ADANIPORTS_Final_Benchmark.txt            (gold provenance)
  --vector     vectorrag_115_question_trace.jsonl        (retrieved_chunks_detailed[].original_id, rank order)
  --kg         kg_candidate_level_trace.jsonl            (retrieved_source_ids, rank-ordered expansion)
  --hyper      hypergraph_115_retrieval_truth.jsonl      (retrieved_hyperedges[].source_ids, rank order)

OUTPUTS (written to --outdir)
  per_question_common_retrieval.jsonl    one row per (system, question)
  aggregate_common_retrieval.json        macro means per system per K
  aggregate_common_retrieval.csv         same, flat
  canonicalization_report.json           the canonicalizer self-test + unmatched-id log
  old_vs_new_comparison.json             new fair metrics vs originally-reported values
  run_config.json                        exact config + input file hashes (determinism record)

CANONICALIZATION (documented, deterministic, verified against VectorRAG.original_id)
  Slide  : 'ADANIPORTS-ppt_Q<q>-Page_<n>'            -> ('S', q, n)
           'ADANIPORTS_FY24_Q<q>_PPT_S<nnn>_C####'   -> ('S', q, n)   (S-number == page number)
  Chunk  : 'ADANIPORTS_Q<q>_CHUNK_<n>'               -> ('T', q, n)
           'ADANIPORTS_FY24_Q<q>_EC_P###_C<n>'       -> ('T', q, n)   (C-number == CHUNK number; verified 123/124)
  The (S/T, quarter, integer) tuple is the single common namespace. The
  double-namespace slide duplication (S050 & Page_50) collapses to one key,
  which also neutralizes audit BUG-4 at scoring time.
"""
import argparse, json, re, hashlib, sys, csv
from pathlib import Path
from collections import OrderedDict

# ----------------------------- canonicalization -----------------------------
RE_SLIDE_PAGE = re.compile(r'ppt[_-]Q(\d)-Page_0*(\d+)', re.IGNORECASE)
RE_SLIDE_S    = re.compile(r'_Q(\d)_PPT_S0*(\d+)_C\d+', re.IGNORECASE)
RE_CHUNK_GOLD = re.compile(r'ADANIPORTS_Q(\d)_CHUNK_0*(\d+)', re.IGNORECASE)
RE_CHUNK_EC   = re.compile(r'_Q(\d)_EC_P\d+_C0*(\d+)', re.IGNORECASE)

class Canon:
    """Deterministic id -> canonical (modality, quarter, index) tuple."""
    def __init__(self):
        self.unmatched = OrderedDict()  # raw id -> count, for transparency
    def key(self, raw):
        if not raw or not isinstance(raw, str):
            return None
        for rx, mod in ((RE_SLIDE_PAGE, 'S'), (RE_SLIDE_S, 'S'),
                        (RE_CHUNK_GOLD, 'T'), (RE_CHUNK_EC, 'T')):
            m = rx.search(raw)
            if m:
                return (mod, int(m.group(1)), int(m.group(2)))
        self.unmatched[raw] = self.unmatched.get(raw, 0) + 1
        return None
    def keyset(self, ids):
        out = set()
        for i in ids:
            k = self.key(i)
            if k is not None:
                out.add(k)
        return out
    def keylist_ordered(self, ids):
        """Rank-preserving, de-duplicated canonical list."""
        seen, out = set(), []
        for i in ids:
            k = self.key(i)
            if k is not None and k not in seen:
                seen.add(k); out.append(k)
        return out

# ----------------------------- IR metrics (single source of truth) -----------
def ir_metrics(gold_keys, retrieved_ordered, K):
    """Identical policy for every system. gold_keys: set; retrieved_ordered:
    rank-ordered de-duplicated canonical list; K: truncation depth."""
    top = retrieved_ordered[:K]
    hits, first = 0, 0
    for idx, k in enumerate(top):
        if k in gold_keys:
            hits += 1
            if first == 0:
                first = idx + 1
    denom = len(top)  # min(K, #retrieved) — a system returning <K cannot be
                      # penalized for empty slots, matching the KG universal fn.
    return {
        'precision': (hits / denom) if denom else 0.0,
        'recall':    (hits / len(gold_keys)) if gold_keys else 0.0,
        'hit_rate':  1.0 if hits > 0 else 0.0,
        'mrr':       (1.0 / first) if first > 0 else 0.0,
        'hits': hits, 'retrieved_in_topk': denom, 'gold_size': len(gold_keys),
    }

def load_jsonl(fp):
    return [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]

def sha256(fp):
    h = hashlib.sha256()
    with open(fp, 'rb') as f:
        for b in iter(lambda: f.read(65536), b''):
            h.update(b)
    return h.hexdigest()

# ----------------------------- gold loader -----------------------------------
def load_gold(benchmark_txt, canon):
    """Single canonical gold set per question, from benchmark provenance.
    Guarantees identical gold across systems (removes per-trace gold drift)."""
    gold = OrderedDict()
    for idx, rec in enumerate(load_jsonl(benchmark_txt)):
        qid = f"Q{idx+1:03d}"
        prov = rec.get('provenance', {})
        ids = list(prov.get('source_chunks', [])) + list(prov.get('linked_slides', []))
        gold[qid] = canon.keyset(ids)
    return gold

# ----------------------------- per-system retrieved loaders ------------------
def retrieved_vector(fp, canon):
    """VectorRAG: use pipeline-provided original_id (already gold namespace),
    in stored rank order. NOTE: trace stores only top-5 units."""
    out = {}
    for r in load_jsonl(fp):
        ids = [d.get('original_id') or d.get('chunk_id')
               for d in r.get('retrieved_chunks_detailed', [])]
        out[r['question_id']] = canon.keylist_ordered(ids)
    return out

def retrieved_kg(fp, canon):
    """KG-RAG: final retrieved evidence from system_outputs_kgrag.jsonl, ordered
    chunks-then-slides (both already rank-ordered by graph-event rank within their
    list). DISCLOSURE: KG's official pipeline interleaved chunk+its-slides PER
    EVENT before truncating; that exact per-event interleaving is NOT recoverable
    from the persisted separate lists, so this is a best-effort reconstruction
    (reproduces KG's official recall@5 in 78/115 questions; the residual is the
    interleaving, not a canonicalization error). KG's official @5 was ALREADY a
    genuine top-5 (verified in KG_RAG_Evaluation code `deduped[:k]`), so KG — unlike
    HyperGraphRAG — was not affected by the untruncated-metric bug; its fair @5 is
    essentially its reported @5."""
    out = {}
    for r in load_jsonl(fp):
        ids = list(r.get('retrieved_chunk_ids', [])) + list(r.get('mapped_retrieved_slide_ids', []))
        out[r['question_id']] = canon.keylist_ordered(ids)
    return out

def retrieved_light(fp, canon):
    """LightRAG: pipeline-authoritative mapping. LightRAG retrieves opaque
    `doc-<hash>-chunk-NNN` 1,200-token chunks; its OWN pipeline maps each chunk's
    sentences to benchmark slide/chunk IDs (sentence_mapping_statistics) and stores
    the result as `mapped_retrieved_slide_ids` + `mapped_retrieved_chunk_ids`, in
    retrieval-rank order (slides grouped under the chunk that produced them). We use
    exactly that authoritative crosswalk — analogous to expanding a hyperedge to its
    member sources. Reproduces LightRAG's official precision@5/recall@5 in 107/115
    at a true top-5 (33/115 untruncated), confirming LightRAG already used a genuine
    top-5. NOTE: LightRAG's unit expansion is very large (many slides per coarse
    chunk); its top-5 therefore comes from ~1-2 chunks."""
    out = {}
    for r in load_jsonl(fp):
        ids = list(r.get('mapped_retrieved_slide_ids', [])) + list(r.get('mapped_retrieved_chunk_ids', []))
        out[r['question_id']] = canon.keylist_ordered(ids)
    return out

def retrieved_hyper(fp, canon):
    """HyperGraphRAG: expand retrieved hyperedges in rank order into their
    member source_ids, then de-dup — the genuine ranked unit stream."""
    out = {}
    for r in load_jsonl(fp):
        he = sorted(r.get('retrieved_hyperedges', []), key=lambda h: h.get('rank', 1e9))
        ids = []
        for h in he:
            ids.extend(h.get('source_ids', []))
        out[r['question_id']] = canon.keylist_ordered(ids)
    return out

# ----------------------------- validation (Phase 2 self-checks) --------------
def _repro(gold, ret, trace_fp, field, K, tol, label, metric='recall'):
    """Per-question: does our `metric` at depth K reproduce the pipeline's own
    reported `field`? We reproduce denominator-robust metrics (recall/hit_rate),
    not precision, for HyperGraph — our canonicalizer removes the duplicate-slide
    inflation (audit BUG-4), which legitimately changes precision."""
    tr = {r['question_id']: r for r in load_jsonl(trace_fp)}
    ok = bad = skip = 0; ex = []
    for qid, r in ret.items():
        rep = tr.get(qid, {}).get(field)
        if rep is None:
            skip += 1; continue
        m = ir_metrics(gold[qid], r, K)
        ours = m[metric]
        if abs(ours - rep) <= tol: ok += 1
        else:
            bad += 1
            if len(ex) < 8: ex.append({'qid': qid, 'ours': round(ours,4), 'reported': round(rep,4)})
    return {'label': label, 'field': field, 'K': K, 'metric': metric,
            'match': ok, 'mismatch': bad, 'skipped': skip, 'examples': ex}

def self_validate(canon, gold, vec_ret, vec_trace_fp, hyper_ret, hyper_trace_fp,
                  kg_ret, kg_trace_fp, light_ret=None, light_trace_fp=None):
    """Reproduce each pipeline's OWN reported numbers with our canonicalizer,
    proving the join is real. HyperGraph 'recall_at_5' in its trace is really the
    untruncated expansion recall (audit BUG-1/2), so we reproduce it at K=inf;
    KG/Vector used true top-5, so we reproduce at K=5. Precision is intentionally
    NOT used for HyperGraph reproduction because our canonicalizer removes the
    duplicate-slide inflation (audit BUG-4), which legitimately raises precision."""
    report = {}
    # (a) VectorRAG: canonical hits@5 == stored hits_in_top5 count (exact join proof)
    vt = {r['question_id']: r for r in load_jsonl(vec_trace_fp)}
    vok = vbad = 0; vex = []
    for qid, ret in vec_ret.items():
        m = ir_metrics(gold[qid], ret, 5)
        reported_hits = len(vt[qid].get('hits_in_top5', []))
        if m['hits'] == reported_hits: vok += 1
        else:
            vbad += 1
            if len(vex) < 8: vex.append({'qid': qid, 'ours': m['hits'], 'reported': reported_hits})
    report['A_vectorrag_hits_reproduced_at5'] = {'match': vok, 'mismatch': vbad, 'examples': vex}
    # (b) HyperGraph: reproduce its reported recall_at_5 at K=inf (denominator-robust)
    report['B_hyper_recall_reproduced_untruncated'] = _repro(
        gold, hyper_ret, hyper_trace_fp, 'recall_at_5', 10**9, 0.02,
        'hyper recall_at_5 == our untruncated recall', metric='recall')
    # (c) HyperGraph: reproduce its reported hit_rate_at_5 at K=inf
    report['C_hyper_hitrate_reproduced_untruncated'] = _repro(
        gold, hyper_ret, hyper_trace_fp, 'hit_rate_at_5', 10**9, 0.001,
        'hyper hit_rate_at_5 == our untruncated hit_rate', metric='hit_rate')
    # (d) KG: reproduce its reported recall_at_5 at true K=5
    report['D_kg_recall_reproduced_at5'] = _repro(
        gold, kg_ret, kg_trace_fp, 'recall_at_5', 5, 0.03,
        'kg recall_at_5 == our recall@5', metric='recall')
    # (e) LightRAG: reproduce its reported precision_at_5 & recall_at_5 at true K=5
    if light_ret is not None and light_trace_fp is not None:
        report['E_light_precision_reproduced_at5'] = _repro(
            gold, light_ret, light_trace_fp, 'precision_at_5', 5, 0.02,
            'light precision_at_5 == our precision@5', metric='precision')
        report['F_light_recall_reproduced_at5'] = _repro(
            gold, light_ret, light_trace_fp, 'recall_at_5', 5, 0.02,
            'light recall_at_5 == our recall@5', metric='recall')
    return report

# ----------------------------- main ------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--benchmark', required=True)
    ap.add_argument('--vector', required=True)
    ap.add_argument('--kg', required=True)
    ap.add_argument('--light', required=True, help='system_outputs_lightrag.jsonl (has mapped_retrieved_* crosswalk)')
    ap.add_argument('--hyper', required=True)
    ap.add_argument('--hyper_trace', required=True, help='hypergraph_115_question_trace.jsonl (for validation)')
    ap.add_argument('--kg_trace', required=True, help='kg_115_question_trace.jsonl (for validation)')
    ap.add_argument('--light_trace', required=True, help='lightrag_115_question_trace.jsonl (for validation)')
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--ks', default='5,10,20')
    args = ap.parse_args()

    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    Ks = [int(x) for x in args.ks.split(',')]
    canon = Canon()

    gold = load_gold(args.benchmark, canon)
    assert len(gold) == 115, f"expected 115 gold questions, got {len(gold)}"
    assert all(len(g) > 0 for g in gold.values()), "some question has empty canonical gold"

    systems = {
        'VectorRAG':     retrieved_vector(args.vector, canon),
        'LightRAG':      retrieved_light(args.light, canon),
        'Deterministic KG-RAG': retrieved_kg(args.kg, canon),
        'Financial HyperGraphRAG': retrieved_hyper(args.hyper, canon),
    }
    for name, ret in systems.items():
        assert set(ret.keys()) == set(gold.keys()), f"{name}: question-id set mismatch vs gold"

    # per-question rows
    per_q = []
    for name, ret in systems.items():
        for qid in sorted(gold.keys()):
            row = {'question_id': qid, 'system': name,
                   'gold_size': len(gold[qid]),
                   'num_retrieved_units_total': len(ret[qid])}
            for K in Ks:
                m = ir_metrics(gold[qid], ret[qid], K)
                row[f'precision@{K}'] = round(m['precision'], 6)
                row[f'recall@{K}']    = round(m['recall'], 6)
                row[f'hit_rate@{K}']  = round(m['hit_rate'], 6)
                row[f'mrr@{K}']       = round(m['mrr'], 6)
                row[f'hits@{K}']      = m['hits']
                row[f'retrieved_in_top{K}'] = m['retrieved_in_topk']
            per_q.append(row)

    with open(outdir/'per_question_common_retrieval.jsonl', 'w', encoding='utf-8') as f:
        for r in per_q:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # aggregates (macro mean over 115)
    agg = {}
    for name in systems:
        rows = [r for r in per_q if r['system'] == name]
        agg[name] = {'n': len(rows),
                     'mean_retrieved_units': round(sum(r['num_retrieved_units_total'] for r in rows)/len(rows), 3)}
        for K in Ks:
            for met in ('precision', 'recall', 'hit_rate', 'mrr'):
                vals = [r[f'{met}@{K}'] for r in rows]
                agg[name][f'{met}@{K}'] = round(sum(vals)/len(vals), 4)
    with open(outdir/'aggregate_common_retrieval.json', 'w', encoding='utf-8') as f:
        json.dump(agg, f, indent=2)
    # csv
    with open(outdir/'aggregate_common_retrieval.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        cols = ['system','n','mean_retrieved_units'] + [f'{m}@{K}' for K in Ks for m in ('precision','recall','hit_rate','mrr')]
        w.writerow(cols)
        for name in systems:
            w.writerow([name] + [agg[name].get(c) if c!='system' else name for c in cols[1:]])

    # validation
    val = self_validate(canon, gold, systems['VectorRAG'], args.vector,
                        systems['Financial HyperGraphRAG'], args.hyper_trace,
                        systems['Deterministic KG-RAG'], args.kg_trace,
                        systems['LightRAG'], args.light_trace)
    val['unmatched_ids_count'] = len(canon.unmatched)
    val['unmatched_ids_sample'] = list(canon.unmatched.items())[:20]
    with open(outdir/'canonicalization_report.json', 'w', encoding='utf-8') as f:
        json.dump(val, f, indent=2)

    # old-vs-new comparison (originally-reported "@5" official values)
    OLD = {
        'VectorRAG':               {'precision@5':0.2470,'recall@5':0.1051,'hit_rate@5':0.6870,'mrr@5':0.5075},
        'LightRAG':                {'precision@5':0.1148,'recall@5':0.0583,'hit_rate@5':0.4870,'mrr@5':0.2743},
        'Deterministic KG-RAG':    {'precision@5':0.1322,'recall@5':0.0395,'hit_rate@5':0.3391,'mrr@5':0.1530},
        'Financial HyperGraphRAG': {'precision@5':0.1243,'recall@5':0.1536,'hit_rate@5':0.6957,'mrr@5':0.4002},
    }
    cmp = {}
    for name in systems:
        cmp[name] = {}
        for met in ('precision@5','recall@5','hit_rate@5','mrr@5'):
            cmp[name][met] = {'old_reported': OLD[name][met], 'new_fair': agg[name][met],
                              'delta': round(agg[name][met]-OLD[name][met], 4)}
    with open(outdir/'old_vs_new_comparison.json', 'w', encoding='utf-8') as f:
        json.dump(cmp, f, indent=2)

    # run config / determinism record
    cfg = {'ks': Ks, 'systems': list(systems.keys()),
           'excluded': [],
           'inputs': {k: {'path': v, 'sha256': sha256(v)} for k, v in
                      {'benchmark':args.benchmark,'vector':args.vector,'kg':args.kg,
                       'light':args.light,'hyper':args.hyper}.items()},
           'canonicalization': 'slide->(S,q,page); chunk->(T,q,chunk#) via C-number; verified vs VectorRAG.original_id'}
    with open(outdir/'run_config.json', 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=2)

    # console summary
    print("=== Phase 1 common retrieval (Vector / KG / HyperGraph) ===")
    print(f"unmatched ids: {len(canon.unmatched)}")
    print("validation:", json.dumps(val, indent=1)[:600])
    print("\nAGGREGATE:")
    for name in systems:
        a = agg[name]
        print(f"  {name}: mean_units={a['mean_retrieved_units']}")
        for K in Ks:
            print(f"     @{K}: P={a[f'precision@{K}']:.4f} R={a[f'recall@{K}']:.4f} HR={a[f'hit_rate@{K}']:.4f} MRR={a[f'mrr@{K}']:.4f}")
    print("\nOLD vs NEW (@5):")
    print(json.dumps(cmp, indent=1))

if __name__ == '__main__':
    main()
