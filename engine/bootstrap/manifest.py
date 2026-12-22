"""Fingerprint every raw input the build reads (bytes, SHA-256, record count) so a later rebuild can tell whether the
source data changed since a published build. The manifest is committed; the raw files are not (CollegeFootballData.com
terms, section 5: no publishing API data as a standalone dataset or bulk download).
Usage: python3 engine/bootstrap/manifest.py write|check [manifest path]   (default engine/bootstrap/inputs_manifest.json)"""
import glob, hashlib, json, os, sys, time

ROOTS = {'ENG': '/home/claude/vetted-cfb/engine/data/', 'RAW': '/root/cfbd_pull/', 'BOX': '/home/claude/foundation/raw_box/', 'NFL': '/home/claude/nfl/'}
PATTERNS = {'ENG': ['recruits.json', 'draft.json', 'coaches.json', 'portal.json'], 'RAW': ['ros_*.json', 'stats_*.json', 'box_*.json', 'r2027.json',
            'records_2026.json', 'fbs_2026.json', 'team_rec.json'], 'BOX': ['gp_*.json'], 'NFL': ['draft_picks.csv']}


def fp(path):
    b = open(path, 'rb').read()
    try: n = len(json.loads(b))
    except Exception: n = b.count(b'\n')
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), records=n)


def scan():
    out = {}
    for k, pats in PATTERNS.items():
        for p in pats:
            for f in sorted(glob.glob(ROOTS[k] + p)): out[f'{k}/{os.path.basename(f)}'] = fp(f)
    return out


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    M = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs_manifest.json')
    cur = scan()
    if mode == 'write':
        json.dump(dict(written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), files=cur), open(M, 'w'), indent=0, sort_keys=True)
        print('manifest written:', len(cur), 'files')
    else:
        old = json.load(open(M))['files']
        changed = [f for f in old if f in cur and old[f]['sha256'] != cur[f]['sha256']]
        missing = [f for f in old if f not in cur]; added = [f for f in cur if f not in old]
        for f in changed: print(f"changed  {f}: records {old[f]['records']} -> {cur[f]['records']}")
        for f in missing: print('missing ', f)
        for f in added: print('new      ', f)
        print(f'{len(old) - len(changed) - len(missing)} of {len(old)} inputs identical to the manifest')
        sys.exit(1 if changed or missing else 0)
