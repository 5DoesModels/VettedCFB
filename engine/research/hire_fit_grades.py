"""Descriptive hire-fit rubric; not the Vetted career grade or a predictive model.

Run after hire_evidence.py: python engine/research/hire_fit_grades.py site
Uses frozen public snapshots and writes only hires.json (or designated output).
"""
import json
import math
import sys
from pathlib import Path

WEIGHTS = {'impact': 35, 'recruiting': 25, 'geography': 25, 'winning': 15}
MIN_GAMES = 24
MIN_REFERENCE = 20

def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def pctile(v, refs):
    if not number(v) or len(refs) < MIN_REFERENCE:
        return None
    return 100 * (sum(x < v for x in refs) + 0.5 * sum(x == v for x in refs)) / len(refs)

def score_from_pct(p):
    return 40 + .6 * p

def letter(score):
    for cutoff, grade in ((95,'A+'),(90,'A'),(85,'A-'),(80,'B+'),(75,'B'),(70,'B-'),(65,'C+'),(60,'C'),(55,'C-'),(45,'D')):
        if score >= cutoff:
            return grade
    return 'F'

def wins(r):
    w,l=r.get('w'),r.get('l')
    if number(w) and number(l) and w >= 0 and l >= 0 and w+l >= MIN_GAMES:
        return 100*w/(w+l)
    return None

def movement(r):
    w,b=wins(r),r.get('before')
    return w-100*b if number(w) and number(b) and 0 <= b <= 1 else None

def recruiting(r):
    a,b=r.get('prior'),r.get('rank')
    return a-b if number(a) and number(b) and a>0 and b>0 else None

def wat(c):
    v=c.get('wat')
    return v[0] if isinstance(v,list) and len(v)>=2 and number(v[0]) and number(v[1]) and v[1]>=MIN_GAMES else None

def g5_eligible(r):
    return number(r.get('yrs')) and r['yrs']>=2 and wins(r) is not None

def career_eligible(c):
    # At least two distinct recorded school-season years (st may include multiple
    # noncontiguous stints; use the career games, never infer a single long stint).
    return wins(c) is not None and any(len(s)>=5 and number(s[1]) and number(s[2]) and s[2]>s[1] for s in c.get('st',[]))

def compute(h, rows, coaches):
    if h.get('group') not in {'up','lateral','return'}:
        return {'status':'ungraded','reason':'No comparable record of at least two FBS head-coaching seasons.'}
    e=h.get('evidence',{}); f=e.get('footprint',{})
    r=next((r for r in rows if r.get('name')==h['coach'] and r.get('school')==h.get('prior') and g5_eligible(r)),None)
    c=next((c for c in coaches if c.get('name')==h['coach'] and career_eligible(c)),None)
    parts=[]
    def peer_part(key,label,value,ref,unit,detail,benchmark):
        ref=[v for v in ref if number(v)]
        p=pctile(value,ref)
        if p is not None:
            parts.append(dict(key=key,label=label,value=round(value,1),unit=unit,detail=detail,benchmark=benchmark,n=len(ref),percentile=round(p,1),score=round(score_from_pct(p),2),weight=WEIGHTS[key]))
    if r:
        cohort=[x for x in rows if g5_eligible(x) and x['name']!=h['coach']]
        benchmark='Other G5/non-Power stints in the Nov. 29, 2026 snapshot'
        peer_part('impact','Program improvement',movement(r),[movement(x) for x in cohort],'pp',
                  'Tenure win rate minus the preceding three-season school win rate.',benchmark)
        peer_part('recruiting','Recruiting improvement',recruiting(r),[recruiting(x) for x in cohort],'ranks',
                  'Prior average national class rank minus rank under the coach; positive is better.',benchmark)
        peer_part('winning','Prior job win rate',wins(r),[wins(x) for x in cohort],'%',
                  'All recorded games in the prior FBS job; includes the Nov. 29 snapshot.',benchmark)
        scope='Prior non-Power job'
        games=int(r['w']+r['l'])
    elif c and c.get('peer') and c['peer'][0] in {'P4','G5'}:
        level=c['peer'][0]
        cohort=[x for x in coaches if x['name']!=h['coach'] and x.get('peer') and x['peer'][0]==level and career_eligible(x)]
        benchmark='Historical '+('Power' if level=='P4' else 'non-Power')+'-peer FBS coaching careers through 2025'
        peer_part('impact','Winning above talent',wat(c),[wat(x) for x in cohort],'points',
                  'Career talent-adjusted scoring margin; used instead of a comparable prior-program turnaround.',benchmark)
        peer_part('winning','FBS career win rate',wins(c),[wins(x) for x in cohort],'%',
                  'Career recorded FBS games through 2025, not an isolated current stint.',benchmark)
        scope='Recorded FBS career'
        games=int(c['w']+c['l'])
    else:
        return {'status':'ungraded','reason':'Insufficient comparable FBS head-coaching records (minimum two seasons and 24 games).'}
    # School proxy is deliberately not a coach geography score.
    if f.get('kind')=='coach' and f.get('origin_n',0)>=20 and f.get('dest_n',0)>=20 and number(f.get('overlap')) and 0<=f['overlap']<=100:
        parts.append(dict(key='geography',label='Recruiting-state fit',value=f['overlap'],unit='%',detail=f"{f['origin_n']} tracked coach signees vs {f['dest_n']} destination signees; descriptive distribution overlap.",benchmark='Overlap mapped from 0–100% to 40–100 rubric points (not a percentile)',score=round(score_from_pct(f['overlap']),2),weight=WEIGHTS['geography']))
    parts.sort(key=lambda p:list(WEIGHTS).index(p['key']))
    coverage=sum(p['weight'] for p in parts)
    if coverage<75 or len(parts)<3 or not any(p['key']=='impact' for p in parts) or not any(p['key']=='winning' for p in parts):
        return {'status':'ungraded','reason':'Too little comparable evidence for the minimum 75% rubric coverage.'}
    score=round(sum(p['score']*p['weight'] for p in parts)/coverage,1)
    return {'status':'graded','grade':letter(score),'score':score,'coverage':coverage,'scope':scope,'games':games,'parts':parts,
            'missing':[k for k in WEIGHTS if k not in {p['key'] for p in parts}]}

def main():
    p=Path(sys.argv[1] if len(sys.argv)>1 else 'site')
    h=Path(sys.argv[2]) if len(sys.argv)>2 else p/'hires.json'
    out=Path(sys.argv[3]) if len(sys.argv)>3 else h
    H=json.loads(h.read_text()); R=json.loads((p/'rising.json').read_text()); D=json.loads((p/'data.json').read_text())
    for x in H['hires']:
        x['fitGrade']=compute(x,R['rows'],D['coaches'])
    H['fitMethod']={'version':1,'asof':R['asof'],'weights':WEIGHTS,'minimum_games':MIN_GAMES,'min_reference':MIN_REFERENCE,
                    'minimum_coverage':75,'reference':'rising.json and data.json; see hire_fit_grades.py. Descriptive rubric, not backtested forecasts.'}
    out.write_text(json.dumps(H,ensure_ascii=False,indent=2)+'\n')
    for x in H['hires']:
        f=x['fitGrade'];print(x['coach'],f.get('grade','—'),f.get('score','—'),f.get('coverage','—'),[(p['key'],p['score'],p.get('n')) for p in f.get('parts',[])])
if __name__=='__main__':
    main()
