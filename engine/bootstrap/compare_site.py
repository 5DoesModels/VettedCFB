"""Compare two builds of the site (e.g. published site/ vs a rebuild) and report what changed.
Usage: python3 engine/bootstrap/compare_site.py OLD_SITE NEW_SITE [--json out.json]
  1. Official grades: every program, coach and provisional-coach letter and score (what JC approves before a push).
  2. Every JSON file: identical bytes / same content in a different order / content differences (count + examples).
Exit code 1 if any official letter grade changed, so it can gate a release."""
import json, os, sys, glob


def L(x):
    g = x.get('g')
    if isinstance(g, dict): g = g.get('all')
    return (g[0], g[1]) if isinstance(g, list) else (g, None)


def canon(x):
    if isinstance(x, dict): return {k: canon(v) for k, v in sorted(x.items())}
    if isinstance(x, list): return [canon(v) for v in x]
    return x


def leaves(a, b, p='', out=None, cap=8):
    out = out if out is not None else [0, []]
    if type(a) != type(b) or not isinstance(a, (dict, list)):
        if a != b:
            out[0] += 1
            if len(out[1]) < cap: out[1].append(f'{p}: {str(a)[:70]} -> {str(b)[:70]}')
        return out
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)): leaves(a.get(k), b.get(k), f'{p}/{k}', out, cap)
    else:
        if len(a) != len(b):
            out[0] += 1
            if len(out[1]) < cap: out[1].append(f'{p}: length {len(a)} -> {len(b)}')
        for i, (u, v) in enumerate(zip(a, b)): leaves(u, v, f'{p}[{i}]', out, cap)
    return out


def main(old, new):
    rep = dict(grades={}, files={})
    A, B = json.load(open(f'{old}/data.json')), json.load(open(f'{new}/data.json'))
    letters_changed = 0
    for k in ('progs', 'coaches', 'pcoaches'):
        a = {x['name']: x for x in A.get(k, [])}; b = {x['name']: x for x in B.get(k, [])}
        ch = [(n, L(a[n]), L(b[n])) for n in a if n in b and L(a[n])[0] != L(b[n])[0]]
        sc = [(n, L(a[n])[1], L(b[n])[1]) for n in a if n in b and L(a[n])[0] == L(b[n])[0] and L(a[n])[1] != L(b[n])[1]]
        letters_changed += len(ch) + len(set(a) ^ set(b))
        rep['grades'][k] = dict(n_old=len(a), n_new=len(b), only_old=sorted(set(a) - set(b)), only_new=sorted(set(b) - set(a)),
                                letter_changes=ch, score_only_changes=len(sc), score_examples=sc[:6])
    files = sorted({os.path.relpath(f, old) for f in glob.glob(f'{old}/**/*.json', recursive=True)} |
                   {os.path.relpath(f, new) for f in glob.glob(f'{new}/**/*.json', recursive=True)})
    for f in files:
        po, pn = f'{old}/{f}', f'{new}/{f}'
        if not os.path.exists(po) or not os.path.exists(pn): rep['files'][f] = 'only in ' + ('new' if os.path.exists(pn) else 'old'); continue
        if open(po, 'rb').read() == open(pn, 'rb').read(): continue
        a, b = canon(json.load(open(po))), canon(json.load(open(pn)))
        if a == b: rep['files'][f] = 'same content, different order'; continue
        n, ex = leaves(a, b)
        rep['files'][f] = dict(values_changed=n, examples=ex)
    return rep, letters_changed


if __name__ == '__main__':
    rep, lc = main(sys.argv[1], sys.argv[2])
    for k, v in rep['grades'].items():
        print(f"{k}: {v['n_old']} -> {v['n_new']} | letter changes {len(v['letter_changes'])} | score-only changes {v['score_only_changes']}"
              + (f" | only old {v['only_old']} only new {v['only_new']}" if v['only_old'] or v['only_new'] else ''))
        for c in v['letter_changes'][:30]: print('   ', c)
    same = 0
    for f, v in rep['files'].items():
        if isinstance(v, str): print(f'{f}: {v}')
        else: print(f"{f}: {v['values_changed']} values changed; e.g. " + ' | '.join(v['examples'][:3]))
    if '--json' in sys.argv: json.dump(rep, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    sys.exit(1 if lc else 0)
