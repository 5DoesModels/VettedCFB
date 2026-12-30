"""Restore every raw College Football Data (CFBD) input the Vetted CFB build reads, in a fresh workspace.

Usage:  python3 engine/bootstrap/pull_all.py [step ...]      (no steps = all; re-running skips files already saved)
Key:    ~/cfbd_key.txt, the CFBD_KEY environment variable, or a network secret for api.collegefootballdata.com. Never commit it.
Layout: the engine still reads these fixed paths (see engine/bootstrap/README.md):
          /home/claude/vetted-cfb/engine/data/   recruits, draft, coaches, portal          (ENG)
          /root/cfbd_pull/                       rosters, season stats, box scores, 2027 commits, records (RAW)
          /home/claude/foundation/raw_box/       game-level player stats, raw responses   (BOX)
Every response is saved unchanged except where a step says it combines years into one file (same order the original
pulls used: year ascending, then classification HighSchool, JUCO, PrepSchool). A call log with the remaining monthly
calls goes to RAW/pull_log.jsonl.
"""
import json, os, sys, time, urllib.request

KF = os.path.expanduser('~/cfbd_key.txt')
KEY = (os.environ.get('CFBD_KEY') or (open(KF).read() if os.path.exists(KF) else '')).strip()   # empty = the cloud environment's network secret adds the header
ENG = '/home/claude/vetted-cfb/engine/data/'
RAW = '/root/cfbd_pull/'
BOX = '/home/claude/foundation/raw_box/'
for d in (ENG, RAW, BOX): os.makedirs(d, exist_ok=True)
LOG = RAW + 'pull_log.jsonl'
API = 'https://api.collegefootballdata.com'


def get(path):
    err = None
    for a in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(API + path, headers={**({'Authorization': 'Bearer ' + KEY} if KEY else {}), 'Accept': 'application/json'}), timeout=180)
            b = r.read(); json.loads(b)
            open(LOG, 'a').write(json.dumps(dict(path=path, remaining=r.headers.get('x-calllimit-remaining'), t=time.strftime('%Y-%m-%d %H:%M:%S'))) + '\n')
            time.sleep(0.3)
            return b
        except Exception as e:
            err = e; time.sleep(4 * (a + 1))
    raise SystemExit(f'failed {path}: {err}')


def save(path, b):
    tmp = path + '.part'; open(tmp, 'wb').write(b); os.replace(tmp, path)


def combine(path, paths):
    if os.path.exists(path): return
    out = []
    for p in paths: out += json.loads(get(p))
    json.dump(out, open(path + '.part', 'w')); os.replace(path + '.part', path)
    print(os.path.basename(path), len(out), flush=True)


def one(path, p):
    if os.path.exists(path): return
    save(path, get(p)); print(os.path.basename(path), flush=True)


STEPS = {
    # recruiting classes 2002-2026, HS + JUCO + prep
    # order matters (record numbers): the original pull was 2008-2026, with 2002-2007 appended later
    'recruits': lambda: combine(ENG + 'recruits.json', [f'/recruiting/players?year={y}&classification={c}' for y in list(range(2008, 2027)) + list(range(2002, 2008)) for c in ('HighSchool', 'JUCO', 'PrepSchool')]),
    'draft': lambda: combine(ENG + 'draft.json', [f'/draft/picks?year={y}' for y in range(2003, 2027)]),
    'coaches': lambda: one(ENG + 'coaches.json', '/coaches?minYear=2000&maxYear=2026'),
    'portal': lambda: combine(ENG + 'portal.json', [f'/player/portal?year={y}' for y in range(2021, 2027)]),
    'rosters': lambda: [one(f'{RAW}ros_{y}.json', f'/roster?year={y}') for y in range(2004, 2027)],
    'stats': lambda: [one(f'{RAW}stats_{y}.json', f'/stats/player/season?year={y}') for y in range(2009, 2026)],
    'games': lambda: [one(f'{BOX}gp_{y}_{st}_{w}.json', f'/games/players?year={y}&week={w}&seasonType={st}')
                      for y in range(2009, 2026) for st, ws in (('regular', range(1, 17)), ('postseason', (1, 2))) for w in ws],
    # current season (2026): regular-season weeks only; the playoff page reads these
    'games2026': lambda: [one(f'{BOX}gp_2026_regular_{w}.json', f'/games/players?year=2026&week={w}&seasonType=regular') for w in range(1, 17)],
    'commits': lambda: one(RAW + 'r2027.json', '/recruiting/players?year=2027&classification=HighSchool'),
    'rising': lambda: (one(RAW + 'records_2026.json', '/records?year=2026'), one(RAW + 'fbs_2026.json', '/teams/fbs?year=2026'),
                       None if os.path.exists(RAW + 'team_rec.json') else json.dump({y: json.loads(get(f'/recruiting/teams?year={y}')) for y in range(2016, 2028)}, open(RAW + 'team_rec.json', 'w'))),
}

if __name__ == '__main__':
    for s in sys.argv[1:] or list(STEPS):
        print('==', s, flush=True); STEPS[s]()
    print('PULL OK')
