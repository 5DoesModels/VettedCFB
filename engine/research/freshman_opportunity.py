#!/usr/bin/env python3
"""Aggregate independently reviewed, roster-confirmed HS signing-cohort records.

Input = reviewed JSON ledger (see FRESHMAN_OPPORTUNITY.md). No API calls or raw
roster publication. Preserve unknown/discordant measurements, never impute 0.
Output is a compact filterable team/season/position/star aggregate, not model grades.
"""
import argparse, collections, json, math
from pathlib import Path

POSITIONS = {'QB','RB','WR','TE','OL','DL','EDGE','LB','DB','ST','ATH','Unknown'}
RATINGS = {'2','3','4','5','unrated','unknown'}
METRICS = ('any','four','half','started','games','starts','share')
def integer(x):
    return isinstance(x,int) and not isinstance(x,bool)

def build(ledger):
    if ledger.get('schema')!=1 or ledger.get('mode') not in ('pilot','validated'):
        raise ValueError('Review ledger must explicitly declare pilot or validated status')
    if not ledger.get('sources') or not isinstance(ledger['sources'],list):
        raise ValueError('Source citations required')
    rows=ledger.get('cohorts',[])
    if not rows: raise ValueError('No reviewed cohorts')
    out=[]; seen=set(); ids=set()
    for c in rows:
        team,year=c['team'],c['year']; n_games=c['team_games']; players=c['players']
        if not team or not integer(year) or not 2019<=year<=2025 or (team,year) in seen:
            raise ValueError('Invalid or duplicate team-season')
        seen.add((team,year))
        if not integer(n_games) or not 1<=n_games<=17: raise ValueError('Invalid completed schedule')
        if c.get('cohort_scope') not in ('initial signing cohort','complete signing cohort'):
            raise ValueError('Unknown signing cohort scope')
        if ledger['mode']=='validated' and (c['cohort_scope']!='complete signing cohort' or not c.get('reviewed')):
            raise ValueError('Only fully reviewed signing cohorts may be published as validated')
        groups=collections.defaultdict(list)
        for p in players:
            pid=p['key']; pos=p['position']; rating=p['rating']; gp=p.get('gp'); gs=p.get('gs')
            if not isinstance(pid,str) or not pid or (year,pid) in ids: raise ValueError('Duplicate/missing player identity')
            ids.add((year,pid))
            if pos not in POSITIONS or rating not in RATINGS: raise ValueError('Invalid position/rating')
            if gp is not None and (not integer(gp) or not 0<=gp<=n_games): raise ValueError('Invalid GP')
            if gs is not None and (not integer(gs) or gp is None or not 0<=gs<=gp): raise ValueError('Invalid GS')
            if p.get('status') not in ('confirmed','unresolved'): raise ValueError('Invalid review status')
            if p['status']=='unresolved' and (gp is not None or gs is not None): raise ValueError('Unresolved records cannot carry results')
            if p['status']=='confirmed' and gp is None: raise ValueError('Confirmed appearance count required')
            for pair in {(pos,rating),(pos,'all'),('all',rating),('all','all')}:
                groups[pair].append(p)
        total=len(players)
        if not total: raise ValueError('Empty review cohort')
        if ledger['mode']=='validated' and sum(p['status']=='confirmed' for p in players)/total<.85:
            raise ValueError('Validated cohort must meet 85% measured coverage')
        stats=[]
        for (pos,rating),ps in sorted(groups.items()):
            measured=[p for p in ps if p['gp'] is not None]; starts=[p for p in measured if p['gs'] is not None]
            n=len(measured)
            stats.append(dict(position=pos,rating=rating,cohort=len(ps),measured=n,start_measured=len(starts),
              any=sum(p['gp']>0 for p in measured),four=sum(p['gp']>=4 for p in measured),
              half=sum(p['gp']>=math.ceil(n_games/2) for p in measured),started=sum(p['gs']>0 for p in starts),
              games=sum(p['gp'] for p in measured),starts=sum(p['gs'] for p in starts),
              share=sum(p['gp']/n_games for p in measured)))
        out.append(dict(team=team,year=year,scope=c['cohort_scope'],team_games=n_games,groups=stats))
    return dict(schema=1,mode=ledger['mode'],sources=ledger['sources'],notes=ledger.get('notes',[]),
          years=sorted({r['year'] for r in out}),cohorts=sorted(out,key=lambda c:(c['team'],c['year'])))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ledger',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--allow-pilot',action='store_true',help='Only for isolated preview or research; do not publish.')
    a=p.parse_args(); o=build(json.loads(a.ledger.read_text()))
    if o['mode']=='pilot' and not a.allow_pilot: p.error('Pilot research cannot be published without explicit --allow-pilot')
    a.output.write_text(json.dumps(o,separators=(',',':'),ensure_ascii=False)+'\n')
    print('Generated',len(o['cohorts']),'team-season groups;',o['mode'])
if __name__=='__main__':main()
