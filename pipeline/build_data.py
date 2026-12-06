"""Build the compact data file for Fivefold from Hyperschedule, RMP and catalog scrapes.
usage: build_data.py HS_DIR RMP_JSON RAW_DIR OUT_JSON
"""
import json, re, sys, unicodedata, collections

HS, RMPF, RAW, OUT = sys.argv[1:5]

def ccode(c):
    return f"{c['department']}{c['courseNumber']:03d}{c.get('suffix') or ''}"

# ---------- RMP ----------
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z ]', ' ', s).split()

rmp = json.load(open(RMPF))
by_full, by_last = collections.defaultdict(list), collections.defaultdict(list)
for t in rmp:
    if not t['numRatings']:
        continue
    f, l = norm(t['firstName']), norm(t['lastName'])
    if not f or not l:
        continue
    by_full[(f[0], l[-1])].append(t)
    by_last[(f[0][0], l[-1])].append(t)

def match(name, aff):
    p = norm(name)
    if len(p) < 2:
        return None
    cands = by_full.get((p[0], p[-1])) or []
    if not cands:
        c2 = by_last.get((p[0][0], p[-1])) or []
        if len({x['legacyId'] for x in c2}) == 1:
            cands = c2
    if not cands:
        return None
    same = [c for c in cands if c['school'] == aff]
    pick = max(same or cands, key=lambda x: x['numRatings'])
    return pick

# ---------- sections ----------
secs = json.load(open(f"{HS}/SP2027.json"))
profs, prof_idx = [], {}
def prof_id(name, aff):
    if name in prof_idx:
        return prof_idx[name]
    m = match(name, aff)
    row = [name]
    if m:
        row += [m['legacyId'], round(m['avgRating'], 1), round(m['avgDifficulty'], 1), m['numRatings'],
                (round(m['wouldTakeAgainPercent']) if m['wouldTakeAgainPercent'] and m['wouldTakeAgainPercent'] >= 0 else None)]
    prof_idx[name] = len(profs)
    profs.append(row)
    return prof_idx[name]

descs, desc_idx = [], {}
courses = {}
out_secs = []
for s in secs:
    c = s['course']['code']
    if 'courseNumber' not in c:
        continue
    code, aff = ccode(c), c['affiliation']
    ident = s['identifier']
    sched = []
    for m in s['schedules']:
        if not m['days']:
            continue
        sched.append(["".join(m['days']), m['startTime'] // 60, m['endTime'] // 60, ", ".join(m['locations'])[:60]])
    d = s['course']['description'] or ''
    key = code + aff
    if key not in desc_idx:
        desc_idx[key] = len(descs)
        descs.append(d)
    elif d and not descs[desc_idx[key]]:
        descs[desc_idx[key]] = d
    insts = [prof_id(i['name'], aff) for i in s['instructors'] if i['name'] and i['name'].lower() != 'staff']
    out_secs.append([
        code, aff, ident['sectionNumber'], s['course']['title'], desc_idx[key], insts, sched,
        s['seatsFilled'], s['seatsTotal'], s['status'], s['permCount'], s['credits'], s['courseAreas']
    ])

# ---------- past-course area lookup (code -> areas) from earlier terms ----------
past = {}
for t in ['FA2026', 'SP2026', 'FA2025', 'SP2027']:
    try:
        for s in json.load(open(f"{HS}/{t}.json")):
            c = s['course']['code']
            if 'courseNumber' not in c:
                continue
            k = ccode(c)
            past.setdefault(k, [s['course']['title'], c['affiliation'], set()])
            past[k][2].update(s['courseAreas'])
    except FileNotFoundError:
        pass
past = {k: [v[0], v[1], sorted(v[2])] for k, v in past.items()}

# ---------- programs ----------
CODE = re.compile(r'^([A-Z]{2,5}) (\d{2,3}[A-Z]{0,2})$')
def clean_codes(codes):
    out = []
    for c in codes:
        m = CODE.match(c)
        if not m:
            continue
        num = re.match(r'(\d+)(.*)', m.group(2))
        k = f"{m.group(1)}{int(num.group(1)):03d}{num.group(2)}"
        if k not in out:
            out.append(k)
    return out

def kind(name, heading):
    n = (name + ' ' + heading).lower()
    if 'combined' in n: return 'Combined major'
    if 'dual' in n: return 'Dual major'
    if 'joint' in n: return 'Joint major'
    if 'sequence' in n: return 'Sequence'
    if 'minor' in n: return 'Minor'
    if 'emphasis' in n: return 'Emphasis'
    if 'track' in n: return 'Track'
    return 'Major'

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqs
from reqs import parse, apply_overrides
from overrides import OVR
titles = set()
for t in ['FA2025', 'SP2026', 'FA2026', 'SP2027']:
    try:
        for s in json.load(open(f"{HS}/{t}.json")):
            titles.add(s['course']['title'].strip().lower()); reqs.DEPTS.add(s['course']['code']['department'])
    except FileNotFoundError:
        pass

def build_prog(p, aff, k):
    r = apply_overrides(parse(p.get('text', ''), aff, titles), OVR.get((aff, p['name'])), aff)
    codes = []
    for g in r['g']:
        for sl in g['o']:
            for c in sl.split('|'):
                if c not in codes:
                    codes.append(c)
    row = {'n': p['name'], 'k': k, 'u': p['url'], 'c': codes, 'g': r['g'], 's': r['s']}
    if (aff, p['name']) in OVR:
        row['h'] = 1
    if r['dual'] and (r['dual'].get('g') or r['dual'].get('w') or r['dual'].get('note')):
        row['dual'] = r['dual']
    bad = [c for c in codes if not re.match(r'[A-Z]+\d', c)]
    if bad: print('BAD', aff, p['name'], bad)
    pre = collections.Counter(re.match(r'[A-Z]+?(?=\d)', c).group(0) for c in codes if re.match(r'[A-Z]+\d', c))
    row['p'] = [d for d, _ in pre.most_common(2)]
    return row

programs = {}
for aff in ['CM', 'PZ', 'SC', 'HM']:
    rows, seen = [], set()
    for p in json.load(open(f"{RAW}/{aff}.json")):
        if 'err' in p or p['name'] in seen:
            continue
        if re.search(r'claremont scholars|3-2 program|3\+2', p['name'], re.I):
            continue
        seen.add(p['name'])
        rows.append(build_prog(p, aff, kind(p['name'], p.get('heading', ''))))
    programs[aff] = rows
po = json.load(open(f"{RAW}/PO_a.json")) + json.load(open(f"{RAW}/PO_b.json"))
programs['PO'] = [build_prog(p, 'PO', kind(p['name'], '')) for p in po]

data = {'term': 'Spring 2027', 'secs': out_secs, 'profs': profs, 'descs': descs, 'past': past, 'programs': programs}
json.dump(data, open(OUT, 'w'), separators=(',', ':'))
matched = sum(1 for p in profs if len(p) > 1)
print('sections', len(out_secs), 'profs', len(profs), 'rmp matched', matched, 'descs', len(descs), 'past codes', len(past))
print({k: len(v) for k, v in programs.items()})
