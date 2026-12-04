#!/usr/bin/env python3
"""
run_pilot_direct.py — Phase B pilot. Runs the 25 pilot candidate requests through
Gemini 2.5 Flash in DIRECT mode (Mode 1) via ADC, then the shared parse/validate/
deterministic-post-validation pipeline. Writes per-candidate results + full 25/25
accounting. REQUIRES Google ADC configured for project project-9f6b3e43-a6e6-4501-9d0.

Run this on the machine where ADC/gcloud is configured:
  python run_pilot_direct.py --requests pilot/pilot_requests.jsonl --out pilot/pilot_direct_results.jsonl
"""
import json, argparse
from collections import Counter
import gemini_common as gc

def load_jsonl(fp): return [json.loads(l) for l in open(fp, encoding='utf-8') if l.strip()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--requests', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    reqs = load_jsonl(a.requests)
    results = []
    for i, r in enumerate(reqs, 1):
        res = gc.generate_direct(r)                 # live Gemini call (ADC)
        res['pilot_category'] = r.get('pilot_category')
        res['candidate'] = r['candidate']           # keep full member details for manual inspection
        results.append(res)
        print(f'[{i}/{len(reqs)}] {r["candidate_key"]} -> {res["final_decision"]}')
    with open(a.out, 'w', encoding='utf-8') as f:
        for res in results: f.write(json.dumps(res, ensure_ascii=False) + '\n')
    # accounting (must total len(reqs))
    dist = Counter(res['final_decision'] for res in results)
    assert sum(dist.values()) == len(reqs), 'ACCOUNTING MISMATCH'
    print('\n=== 25/25 accounting ===')
    for k in ('ACCEPT', 'REJECT', 'UNCERTAIN', 'PARSE_ERROR', 'API_ERROR'):
        print(f'  {k}: {dist.get(k, 0)}')
    print('prompt_hash', gc.PROMPT_HASH[:16], 'schema_hash', gc.SCHEMA_HASH[:16])

if __name__ == '__main__':
    main()
