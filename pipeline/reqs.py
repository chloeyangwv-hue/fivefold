"""Turn scraped catalog text into structured requirement groups.

A program becomes a list of groups. Each group is
  {t: title, n: how many slots needed, o: [slot, ...], e: 1 if elective, r: rule text}
where a slot is "CODE AFF|CODE AFF" (any one of the alternatives fills it).
Dual-major rules live in {dual: {g: groups or None, w: {group index: slots waived}, note}}.
"""
import re

NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
       'both': 2, 'a': 1, 'an': 1}
NUMW = r'(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)'
CAMP = r'(?:CM|PO|PZ|SC|HM|KS|CG|AF|JT|JP|JM|CH|AS|AA|CL|AR)'
CODE = re.compile(r'(?<![A-Z0-9])([A-Z]{2,7}) ?(\d{2,3})([A-Z]{0,2})(?: ?(' + CAMP + r'))?(?![A-Za-z0-9])')
DEPTS = set()  # filled by the caller with real department prefixes
STOP = re.compile(r'Notes?:\s|Senior Thesis|Special Options|Suggestions for|Suggested Sequenc|Learning Goals|Honors in |'
                  r'Study Abroad|Back to Top|Dual Major|Double Major|Combined Major|General Education Requirement')
SEC = re.compile(r'(?<!\d)(\d{1,2})\.\s*([A-Z\d](?:[^.():]|\([^()]{1,40}\)(?=\s*\())+?)\s*\((?:[^()]*?)(\d+)(?:\s*-\s*\d+)?(?:\.\d)?\s*(?:full\s*)?(?:courses?|credits?|units?|years?)[^()]*\)')
SEC_BARE = re.compile(r'(?<!\d)(\d{1,2})\.\s*([A-Z][a-z]+(?: [A-Z][a-z]+){0,3})(?=[A-Z])()')
PICK = re.compile(r'(?:^|(?<=[\s.:)a-z]))(?:And\s+|and\s+)?(?:Select\s+|Choose\s+|Take\s+|At least\s+|Any\s+|A minimum of\s+)?'
                  r'(' + NUMW + r')\s+(?![a-z]*\s*(?:CM|PO|PZ|SC|HM)\b)[^:.]{0,90}?\b(?:from|of|among)\b[^:.]{0,60}?:', re.I)


def norm_code(m, home):
    dept, num, suf, camp = m.group(1), m.group(2), m.group(3), m.group(4)
    return f"{dept}{int(num):03d}{suf} {camp or home}"


def codes_with_gaps(s, home):
    """[(code, text_before)] for each code in s."""
    out, last = [], 0
    for m in CODE.finditer(s):
        letters = m.group(1)
        dept = next((letters[i:] for i in range(len(letters) - 1) if letters[i:] in DEPTS), None)
        if not dept:
            continue
        num, suf, camp = m.group(2), m.group(3), m.group(4)
        out.append((f"{dept}{int(num):03d}{suf} {camp or home}", s[last:m.start() + len(letters) - len(dept)]))
        last = m.end()
    return out


def is_or(gap, titles):
    g = gap.strip()
    if re.search(r'also listed as\s*$', g, re.I):
        return True
    if re.search(r'(?:^|[\s)*,;/])or$', g) or g.endswith('/') or re.search(r'Policy Lab\s*/$', g):
        return True
    if g.endswith('or'):  # glued, e.g. "Discrete Structuresor"
        t = re.sub(r'^[-\s]+', '', g[:-2]).strip(' *').lower()
        t = re.sub(r'\s*\([^)]*\)\s*$', '', t)
        return t in titles
    return False


def slots(s, home, titles):
    out = []
    for code, gap in codes_with_gaps(s, home):
        if out and is_or(gap, titles):
            if code not in out[-1]:
                out[-1].append(code)
        elif not any(code in sl for sl in out):
            out.append([code])
    return ['|'.join(sl) for sl in out]


def num(w):
    w = w.lower()
    return int(w) if w.isdigit() else NUM.get(w, 1)


def parse_section(title, count, body, home, titles):
    """Return groups for one numbered section."""
    groups = []
    el = 1 if re.search(r'elective', title, re.I) else 0
    picks = list(PICK.finditer(body))
    pre = body[:picks[0].start()] if picks else body
    pre_slots = slots(pre, home, titles)
    if pre_slots:
        n = len(pre_slots)
        if not picks and count and count < n:
            n = count  # e.g. "(1 course)" followed by a bare list
        groups.append({'t': title, 'n': n, 'o': pre_slots, 'e': el})
    for i, pm in enumerate(picks):
        seg = body[pm.end(): picks[i + 1].start() if i + 1 < len(picks) else len(body)]
        k = num(pm.group(1))
        if re.search(r'from each of', pm.group(0), re.I):
            parts = re.split(r'(?:Cluster|Group|Area)\s+[IVX\dA-D]+\b', seg)
            parts = [p for p in parts if CODE.search(p)]
            for j, p in enumerate(parts):
                groups.append({'t': f"{title}: cluster {j + 1}", 'n': 1, 'o': slots(p, home, titles), 'e': el})
            continue
        sl = slots(seg, home, titles)
        if not sl:
            continue
        groups.append({'t': title if not groups else f"{title}: pick {k}", 'n': min(k, len(sl)), 'o': sl, 'e': el})
    if not groups:
        txt = re.sub(r'\s+', ' ', body).strip()
        groups.append({'t': title, 'n': count or 1, 'o': [], 'e': el, 'r': txt[:220]})
    elif count:
        have = sum(g['n'] for g in groups)
        if have > count and len(groups) == 1:
            groups[0]['n'] = count
    return groups


def numbered(text, home, titles):
    secs = list(SEC.finditer(text))
    have = {m.start() for m in secs}
    secs += [m for m in SEC_BARE.finditer(text) if not any(abs(m.start() - h) < 3 for h in have)]
    secs.sort(key=lambda m: m.start())
    # keep only an increasing 1,2,3... run
    run, want = [], 1
    for m in secs:
        if int(m.group(1)) == want:
            run.append(m); want += 1
        elif int(m.group(1)) == 1 and run:
            break
    if len(run) < 2:
        return None
    out = []
    for i, m in enumerate(run):
        body = text[m.end(): run[i + 1].start() if i + 1 < len(run) else len(text)]
        title = m.group(2).strip(' :-')
        count = int(m.group(3)) if m.group(3) else None
        if re.search(r'years?\)', text[m.start():m.end()]):
            count = None
        out += parse_section(title, count, body, home, titles)
    return out


def main_block(text):
    i = text.find('Requirements')
    if i < 0:
        i = 0
    t = text[i:]
    pos = 20
    while True:
        m = STOP.search(t, pos)
        if not m:
            return t
        nxt = SEC.search(t, m.end())
        later = STOP.search(t, m.end())
        if m.group(0).startswith('Note') and nxt and (not later or nxt.start() < later.start()):
            t = t[:m.start()] + ' ' + t[nxt.start():]  # drop a notes paragraph that sits between sections
            pos = m.start() + 1
            continue
        return t[:m.start()]


def dual_block(text):
    m = re.search(r'Dual Majors?(?![a-z])', text)
    if not m:
        return None
    t = text[m.end():]
    e = re.search(r'Honors in|Honors\b|Double Major|Study Abroad|General Education|Learning Goals|Back to Top|Senior Thesis|Notes?:', t)
    return t[:e.start()] if e else t[:1500]


def waivers(dual_txt, groups):
    """Map group index -> slots waived, from sentences like 'may waive 1 Level II elective and 1 Level I elective'."""
    w = {}
    for sent in re.findall(r'[^.]*\bwaive[^.]*\.', dual_txt, re.I):
        target = [i for i, g in enumerate(groups) if g['e']]
        named = [i for i, g in enumerate(groups) if g['e'] and len(g['t']) > 9 and g['t'].split(':')[0].lower().rstrip('s') in sent.lower()]
        if named:
            target = named
        if not target:
            continue
        tail = sent[re.search(r'waive', sent, re.I).end():]
        if re.match(r'\s*(both|all)\b', tail, re.I):
            for i in target:
                w[i] = groups[i]['n']
            continue
        k = sum(num(x) for x in re.findall(r'\b(' + NUMW + r')\b[^,.;]*?elective', tail, re.I)) or 0
        for i in reversed(target):  # take from the last elective group first
            take = min(k, groups[i]['n'] - w.get(i, 0))
            if take > 0:
                w[i] = w.get(i, 0) + take; k -= take
    return w


def parse(text, home, titles):
    main = main_block(text)
    groups = numbered(main, home, titles)
    structured = groups is not None
    if not structured:
        sl = slots(main, home, titles)
        groups = [{'t': 'Courses named in the requirements', 'n': None, 'o': sl, 'e': 0}] if sl else []
    dual = None
    dt = dual_block(text)
    if dt and structured:
        dg = numbered(dt, home, titles)
        note = re.sub(r'\s+', ' ', re.split(r'(?<![\d.])1\.\s', dt)[0]).strip()[:300]
        if dg:
            dual = {'g': dg, 'note': note}
        else:
            w = waivers(dt, groups)
            dual = {'w': {str(k): v for k, v in w.items()}, 'note': note}
    return {'g': groups, 's': 1 if structured else 0, 'dual': dual}


def expand(slot, home):
    return '|'.join(x if ' ' in x else f"{x} {home}" for x in slot.replace(' |', '|').split('|'))


def fix_home(g, home):
    g['o'] = [expand(sl, home) for sl in g['o']]
    return g


def apply_overrides(res, ov, home):
    """Merge a hand-checked override into a parsed program."""
    if not ov:
        return res
    if 'g' in ov:
        res['g'] = [fix_home(dict(g), home) for g in ov['g']]
        res['s'] = 1
    groups = res['g']
    for i, extra in ov.get('append', {}).items():
        groups[i]['o'].append(expand(extra, home))
    if 'patch' in ov:
        out = []
        for i, g in enumerate(groups):
            if i in ov['patch']:
                rep = ov['patch'][i]
                if rep is None:
                    continue
                out += [fix_home(dict(x), home) for x in (rep if isinstance(rep, list) else [rep])]
            else:
                out.append(g)
        res['g'] = out
    if 'dual' in ov:
        d = dict(ov['dual'])
        if 'g' in d:
            d['g'] = [fix_home(dict(g), home) for g in d['g']]
        res['dual'] = d
    return res
