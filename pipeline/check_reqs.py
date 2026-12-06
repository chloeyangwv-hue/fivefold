import json, sys, re
sys.path.insert(0, 'pipeline')
import reqs
from reqs import parse, apply_overrides
from overrides import OVR
titles = set()
for t in ['FA2025','SP2026','FA2026','SP2027']:
    for s in json.load(open(f'pipeline/hs/{t}.json')):
        titles.add(s['course']['title'].strip().lower()); reqs.DEPTS.add(s['course']['code']['department'])
aff = sys.argv[1]; names = sys.argv[2:]
rows = [p for p in json.load(open(f'pipeline/catalog/{aff}.json')) if 'err' not in p]
for p in rows:
    if names and not any(n.lower() in p['name'].lower() for n in names): continue
    r = apply_overrides(parse(p['text'], aff, titles), OVR.get((aff, p['name'])), aff)
    print('=====', p['name'], 'structured' if r['s'] else 'FLAT')
    for i, g in enumerate(r['g']):
        print(f"  [{i}] {g['t']} need {g['n']}{' pat='+g['p'] if g.get('p') else ''}{' (elective)' if g['e'] else ''}: {', '.join(g['o'])[:300]}{'  RULE: '+g['r'][:150] if g.get('r') else ''}")
    if r['dual']:
        d = r['dual']; print('  DUAL note:', d['note'][:200])
        if d.get('g'): print('  DUAL groups:', [(g['t'], g['n'], len(g['o'])) for g in d['g']])
        else: print('  DUAL waive:', d['w'])
