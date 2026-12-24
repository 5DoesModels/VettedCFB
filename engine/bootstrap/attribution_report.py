"""Plain-language release comparison: grades, scores and player credit, coach by coach.
Usage: python3 engine/bootstrap/attribution_report.py OLD_SITE NEW_SITE [--md out.md] [--csv out.csv] [--label NAME]
Unlike compare_site.py (raw file diff), this ignores tied players swapping places in a list and reports only
real changes: letters (overall and each part), overall scores, and players whose credit share moved by 1 point or more."""
import csv, json, os, re, sys

old, new = sys.argv[1], sys.argv[2]
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
PARTS = ['all', 'dev', 'win', 'lift', 'rec', 'port', 'ret']


def load(site):
    d = json.load(open(f'{site}/data.json'))
    return d, {c['name']: c for c in d['coaches']}, {c['name']: c for c in d.get('pcoaches', [])}


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import privatize


def cp_lists(site, name):
    """A coach's position player lists: the public cp/ file of an older site, or the encrypted _private copy (Dec. 23 on)."""
    f = f'{site}/cp/{slug(name)}.json'
    if os.path.exists(f): return json.load(open(f))
    if os.path.exists(f'{site}/_private/cp/{slug(name)}.json'): return privatize.read_json(site, f'cp/{slug(name)}.json')
    return None


def credit(site, name):
    lists = cp_lists(site, name)
    if lists is None: return {}
    out = {}
    for g, rows in lists.items():
        for x in rows:
            k = (x[0], x[1], x[3]); out[k] = out.get(k, 0) + x[9]    # player, class, school -> share of credit
    return out


def g(c, p):
    v = (c.get('g') or {}).get(p) if isinstance(c.get('g'), dict) else None
    return (v[0], v[1]) if isinstance(v, list) else (None, None)


D0, C0, P0 = load(old); D1, C1, P1 = load(new)
rows = []; letters = []; credits = []
for kind, a, b in (('coach', C0, C1), ('provisional coach', P0, P1)):
    for n in sorted(set(a) | set(b)):
        x, y = a.get(n), b.get(n)
        if not x or not y: rows.append(dict(kind=kind, coach=n, note='only in ' + ('new' if y else 'old'))); continue
        l0, s0 = g(x, 'all'); l1, s1 = g(y, 'all')
        lch = [f'{p} {g(x, p)[0]}→{g(y, p)[0]}' for p in PARTS if g(x, p)[0] != g(y, p)[0]]
        cr0, cr1 = credit(old, n), credit(new, n)
        moved = []
        for k in set(cr0) | set(cr1):
            v0, v1 = cr0.get(k, 0), cr1.get(k, 0)
            if abs(v1 - v0) >= .01: moved.append((k, round(v0, 2), round(v1, 2)))
        if s0 == s1 and not lch and not moved: continue
        rows.append(dict(kind=kind, coach=n, letter_old=l0, letter_new=l1, score_old=s0, score_new=s1,
                         score_change=None if s0 is None or s1 is None else round(s1 - s0, 1),
                         part_letters_changed='; '.join(lch), players_credit_changed=len(moved),
                         examples='; '.join(f'{k[0]} ({k[2]} {k[1]}) {a_}→{b_}' for k, a_, b_ in sorted(moved, key=lambda m: -abs(m[2] - m[1]))[:4])))
progs = []
P_0 = {p['name']: p for p in D0['progs']}; P_1 = {p['name']: p for p in D1['progs']}
for n in sorted(set(P_0) & set(P_1)):
    if P_0[n].get('g') != P_1[n].get('g') or abs((P_0[n].get('dpp') or 0) - (P_1[n].get('dpp') or 0)) >= .001:
        progs.append(dict(program=n, letter_old=P_0[n].get('g'), letter_new=P_1[n].get('g'), dpp_old=P_0[n].get('dpp'), dpp_new=P_1[n].get('dpp')))

nl = sum(1 for r in rows if r.get('letter_old') != r.get('letter_new') and 'note' not in r)
npart = sum(1 for r in rows if r.get('part_letters_changed'))
nprog = sum(1 for p in progs if p['letter_old'] != p['letter_new'])
summary = (f"{arg('--label') or 'Comparison'}: {len(rows)} coaches changed · overall letter changes {nl} · coaches with a part letter "
           f"changed {npart} · program letter changes {nprog} · programs with score changes {len(progs)}")
print(summary)
for r in sorted(rows, key=lambda r: -abs(r.get('score_change') or 0))[:15]: print(' ', r)
if arg('--csv'):
    with open(arg('--csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['kind', 'coach', 'letter_old', 'letter_new', 'score_old', 'score_new', 'score_change',
                                          'part_letters_changed', 'players_credit_changed', 'examples', 'note'])
        w.writeheader(); [w.writerow(r) for r in rows]
if arg('--md'):
    L = [f'**{summary}**', '', '| Coach | Letter | Score | Part letters changed | Players with credit moved | Examples |', '|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: -abs(r.get('score_change') or 0)):
        if 'note' in r: L.append(f"| {r['coach']} | | | | | {r['note']} |"); continue
        lt = r['letter_old'] if r['letter_old'] == r['letter_new'] else f"{r['letter_old']} → {r['letter_new']}"
        L.append(f"| {r['coach']} | {lt} | {r['score_old']} → {r['score_new']} | {r['part_letters_changed'] or '–'} | {r['players_credit_changed']} | {r['examples'] or '–'} |")
    if progs:
        L += ['', '| Program | Letter | Draft points per player |', '|---|---|---|']
        L += [f"| {p['program']} | {p['letter_old']}{'' if p['letter_old'] == p['letter_new'] else ' → ' + str(p['letter_new'])} | {p['dpp_old']} → {p['dpp_new']} |" for p in progs]
    open(arg('--md'), 'w').write('\n'.join(L) + '\n')
