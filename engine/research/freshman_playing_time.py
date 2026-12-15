#!/usr/bin/env python3
"""Build a conservative first-fall recorded-stat game study from CFBD exports.

Uses the same raw recruits.json, ros_YYYY.json and gp_YYYY_*.json format as
playoff.py. Requires independently exported completed games schedule (regular
and postseason) to distinguish missing box scores from zero recorded stats.
Never reads credentials, calls APIs, writes model inputs, or invents snaps.

Usage:
 python engine/research/freshman_playing_time.py --recruits engine/data/recruits.json \
   --rosters /path/to/ros --boxes /path/to/raw-box --schedule /path/to/complete-games.json \
   --years 2019 2025 --teams LSU Louisiana --output /tmp/freshmen-pilot.json
Only after source coverage and individual sample checks pass should an output
be published as site/freshmen.json. Without --teams all scheduled FBS teams
need an explicit validated team list; this CLI requires --teams.
"""
import argparse, collections as C, json, math, re, unicodedata
from pathlib import Path

HS={'HighSchool','PrepSchool'}
# Positions lacking consistently measured individual stats remain unobserved.
ELIGIBLE={'QB','RB','FB','WR','TE','DL','DE','DT','NT','EDGE','LB','ILB','OLB','MLB','CB','DB','S','FS','SS','SAF','K','P','PK','LS'}
# Long snappers are normally unobserved regardless of rare statistical events.
ELIGIBLE.remove('LS')
POSITIONS={**{p:'QB' for p in ['QB']},**{p:'RB' for p in ['RB','FB']},
 **{p:'WR' for p in ['WR']},**{p:'TE' for p in ['TE']},
 **{p:'DL/EDGE' for p in ['DL','DE','DT','NT','EDGE']},
 **{p:'LB' for p in ['LB','ILB','OLB','MLB']},
 **{p:'DB' for p in ['CB','DB','S','FS','SS','SAF']},
 **{p:'K/P' for p in ['K','P','PK']}}
OL={'OL','OT','OG','C','G','T','OC','IOL'}
def load(path):return json.loads(Path(path).read_text())
def key(v):return str(v) if v is not None and v!='' else None
def name(s):return ''.join(c for c in unicodedata.normalize('NFKD',s or '').casefold() if c.isalnum() and not unicodedata.combining(c))
def norm_pos(v):
    p=(v or '').strip().upper()
    return POSITIONS.get(p) or ('OL' if p in OL else 'Unknown')
def star(v):
    # Zero, absent or outside the rated scale are kept explicitly unrated.
    return str(v) if isinstance(v,int) and 2<=v<=5 else 'Unrated'
def any_stat(v):
    if isinstance(v,(int,float)):return math.isfinite(v) and v!=0
    if not isinstance(v,str):return False
    # CFBD stats can be "5/8", "0-0", negative yards, or decimal tackles.
    nums=re.findall(r'[-+]?\d+(?:\.\d+)?',v)
    return any(float(n)!=0 for n in nums)
def schedule_index(records,years,teams):
    games=C.defaultdict(set); allowed=set(teams)
    for g in records:
        gid=key(g.get('id') or g.get('gameId'));y=g.get('season') or g.get('year')
        if not gid or y not in years or g.get('completed') is not True:continue
        season=(g.get('seasonType') or '').lower()
        if season not in ('regular','postseason'):continue
        for t in (g.get('homeTeam'),g.get('awayTeam')):
            if t in allowed:games[y,t].add(gid)
    return games
def box_index(paths,expected,year):
    """Union duplicate game files and all stat rows by athlete/team/game."""
    observed=C.defaultdict(set);stat_ids=C.defaultdict(set)
    for path in paths:
        for game in load(path):
            gid=key(game.get('id') or game.get('gameId'))
            if not gid:continue
            for t in game.get('teams') or []:
                team=t.get('team')
                if gid not in expected.get((year,team),set()):continue
                cats=t.get('categories')
                if not isinstance(cats,list) or not cats:continue
                # Require actual athlete-stat structures, not blank placeholder team boxes.
                rows=[a for c in cats for ty in c.get('types',[]) for a in ty.get('athletes',[]) if key(a.get('id')) and a.get('stat') is not None]
                if not rows:continue
                observed[team].add(gid)
                for a in rows:
                    if any_stat(a['stat']):stat_ids[team,key(a['id'])].add(gid)
    return observed,stat_ids
def study(recruits,rosters,box_paths,schedule,years,teams):
    byid=C.defaultdict(list);byn=C.defaultdict(list);signings=C.defaultdict(set)
    for r in recruits:
        if r.get('recruitType') not in HS:continue
        rid=key(r.get('id'));team=r.get('committedTo');y=r.get('year')
        if not rid or not team or not isinstance(y,int):continue
        byid[rid].append(r);byn[(y,team,name(r.get('name')))].append(r);signings[y,team].add(rid)
    # No grade or stat inference when prior roster year is missing.
    missing=[y for y in range(min(years)-1,max(years)+1) if y not in rosters]
    if missing:raise ValueError('Missing required roster seasons: '+str(missing))
    history=C.defaultdict(set)
    for y,rr in rosters.items():
        for x in rr:
            aid=key(x.get('id'))
            if aid and x.get('team'):history[aid].add((y,x['team']))
    expected=schedule_index(schedule,years,teams);results=[]
    for y in years:
        observed,stat_ids=box_index(box_paths.get(y,[]),expected,y)
        # Exact identity, original school and class year; reject ambiguous links.
        potential=C.defaultdict(list)
        for x in rosters[y]:
            aid=key(x.get('id'));t=x.get('team')
            if not aid or t not in teams or any(yy<y or (yy==y and tt!=t) for yy,tt in history[aid]):continue
            matched={key(r['id']):r for rid in (x.get('recruitIds') or []) for r in byid.get(key(rid),[]) if r.get('year')==y and r.get('committedTo')==t}
            method='recruit ID'
            # Never override conflicting known recruitment IDs with a name guess.
            if not matched and not x.get('recruitIds'):
                q=name((x.get('firstName') or '')+' '+(x.get('lastName') or ''))
                matched={key(r['id']):r for r in byn.get((y,t,q),[])} if q else {}
                method='exact name + class + school'
            if len(matched)!=1:continue
            rid,r=next(iter(matched.items()))
            # Recruit identity must be unambiguous across source rows.
            if len({(z['year'],z['committedTo'],name(z.get('name'))) for z in byid[rid]})!=1:continue
            pos=norm_pos(x.get('position'))
            potential[y,t,rid].append((aid,r,pos,method))
        for team in teams:
            total=len(signings[y,team]);g_expected=expected.get((y,team),set());g_observed=observed.get(team,set())
            complete=bool(g_expected) and g_expected==g_observed
            rows=[];ambiguous=0
            for (yy,t,rid),candidates in potential.items():
                if yy!=y or t!=team:continue
                unique={a[0]:a for a in candidates}
                if len(unique)!=1:ambiguous+=1;continue
                aid,r,pos,method=next(iter(unique.values()))
                rows.append({'id':aid,'recruit_id':rid,'name':r.get('name'),'pos':pos,'stars':star(r.get('stars')),'method':method,
                  'stat_games':len(stat_ids.get((team,aid),set())) if complete and pos not in ('OL','Unknown') else None})
            # A roster ID must not count twice as two distinct recruits.
            repeats=C.Counter(r['id'] for r in rows)
            ambiguous+=sum(n for n in repeats.values() if n>1)
            rows=[r for r in rows if repeats[r['id']]==1]
            matched=len(rows);coverage=matched/total if total else None
            grouped=C.defaultdict(list)
            for r in rows:
                for k in [('All','All'),(r['pos'],'All'),('All',r['stars']),(r['pos'],r['stars'])]:grouped[k].append(r)
            groups=[]
            for (pos,st),players in sorted(grouped.items()):
                games=[r['stat_games'] for r in players if r['stat_games'] is not None]
                n=len(games)
                groups.append(dict(position=pos,stars=st,matched=len(players),measured=n,unmeasured=len(players)-n,
                  with_stat=sum(g>0 for g in games) if n else None,four_plus=sum(g>=4 for g in games) if n else None,
                  sum_stat_games=sum(games) if n else None))
            results.append(dict(year=y,team=team,recorded_signees=total,roster_matched=matched,unmatched=max(0,total-matched),
              exact_id=sum(r['method']=='recruit ID' for r in rows),name_match=sum(r['method']!='recruit ID' for r in rows),
              ambiguous=ambiguous,schedule_games=len(g_expected),box_games=len(g_observed),
              missing_game_ids=sorted(g_expected-g_observed),complete_boxes=complete,
              match_coverage=coverage,eligible_for_comparison=bool(complete and coverage is not None and coverage>=.85),
              groups=groups,players=sorted(rows,key=lambda r:(r['pos'],r['name'] or ''))))
    return {'schema':1,'years':list(years),'teams':list(teams),'metric':'distinct completed games with a nonzero individual box-score stat; not snaps, starts or games played',
      'coverage_rule':'all independently scheduled completed games have player stat boxes; >=85% of recorded original HS/prep class matched to first-fall roster; OL/unknown not measured; no unknown counted as zero',
      'records':results}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['recruits','rosters','boxes','schedule','output']:p.add_argument('--'+n,required=True,type=Path)
    p.add_argument('--years',nargs=2,type=int,default=[2019,2025]);p.add_argument('--teams',nargs='+',required=True)
    a=p.parse_args();start,end=a.years
    if start<2019 or end>2025 or start>end:p.error('Use completed 2019–2025 seasons only for defensive box-score coverage.')
    rosters={int(x.stem[-4:]):load(x) for x in a.rosters.glob('ros_*.json') if x.stem[-4:].isdigit() and int(x.stem[-4:])<=end}
    years=range(start,end+1);boxes={y:sorted(a.boxes.glob(f'gp_{y}_*.json')) for y in years}
    if a.schedule.is_dir():
        files=sorted(a.schedule.glob('games_*.json'))
        if not files:p.error('No games_*.json schedule files.')
        schedule=[g for f in files for g in load(f)]
    else:schedule=load(a.schedule)
    report=study(load(a.recruits),rosters,boxes,schedule,years,a.teams)
    if not any(r['eligible_for_comparison'] for r in report['records']):p.error('No team-season meets coverage gate; no report written.')
    # Audit output always contains coverage and individual IDs for spot-checking; not automatically public.
    a.output.write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False)+'\n')
    print('Eligible team-seasons:',sum(r['eligible_for_comparison'] for r in report['records']),'/',len(report['records']))
if __name__=='__main__':main()
