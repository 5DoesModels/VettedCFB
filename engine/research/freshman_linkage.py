#!/usr/bin/env python3
"""Audit candidate joins of Vetted's published HS recruit records to NCAA-derived season rosters.

This does NOT produce a publishable cohort or assume missing means zero. A candidate
requires exact (normalized) name, same signing school, matching hometown state,
freshman roster label, compatible position and no evidence of prior college enrollment.
Remaining candidates still require independent validation of actual first-time enrollment
and official GP/GS; counts describe linkage yield, not playing-time outcomes.
"""
import argparse
import collections
import csv
import gzip
import json
import re
import unicodedata
from pathlib import Path

# NCAA labels observed on the 2025 release; explicit aliases map naming differences.
ALIASES = {'App State':'App State','Arizona State':'Arizona St.','Arkansas State':'Arkansas St.',
'Army':'Army West Point','Ball State':'Ball St.','Boise State':'Boise St.',
'Central Michigan':'Central Mich.','Colorado State':'Colorado St.','Eastern Michigan':'Eastern Mich.',
'Florida Atlantic':'Fla. Atlantic','Florida International':'FIU','Florida State':'Florida St.',
'Fresno State':'Fresno St.','Georgia Southern':'Ga. Southern','Georgia State':'Georgia St.',
"Hawai'i":'Hawaii','Iowa State':'Iowa St.','Jacksonville State':'Jacksonville St.',
'Kansas State':'Kansas St.','Kennesaw State':'Kennesaw St.','Kent State':'Kent St.',
'Miami':'Miami (FL)','Michigan State':'Michigan St.','Middle Tennessee':'Middle Tenn.',
'Mississippi State':'Mississippi St.','Missouri State':'Missouri St.','New Mexico State':'New Mexico St.',
'North Dakota State':'North Dakota St.','Northern Illinois':'NIU','Ohio State':'Ohio St.',
'Oklahoma State':'Oklahoma St.','Oregon State':'Oregon St.','Penn State':'Penn St.',
'Sacramento State':'Sacramento St.','San Diego State':'San Diego St.','San José State':'San Jose St.',
'South Florida':'South Fla.','Southern Miss':'Southern Miss.','Texas State':'Texas St.',
'UL Monroe':'ULM','USC':'Southern California','Utah State':'Utah St.','Washington State':'Washington St.',
'Western Kentucky':'Western Ky.','Western Michigan':'Western Mich.'}
# These were not FBS members in 2025; historical FBS names remain selectable in Vetted.
NON_FBS_2025={'Idaho','North Dakota State','Sacramento State'}
# Explicit NCAA label fixes for programs whose prefix could select a different school.
EXACT={'Alabama':'Alabama Crimson Tide','Arizona':'Arizona Wildcats','Arkansas':'Arkansas Razorbacks',
'California':'California Golden Bears','Colorado':'Colorado Buffaloes','Florida':'Florida Gators',
'Georgia':'Georgia Bulldogs','Illinois':'Illinois Fighting Illini','Indiana':'Indiana Hoosiers',
'Iowa':'Iowa Hawkeyes','Kansas':'Kansas Jayhawks','Louisiana':"Louisiana Ragin' Cajuns",
'Michigan':'Michigan Wolverines','Missouri':'Missouri Tigers','New Mexico':'New Mexico Lobos',
'North Carolina':'North Carolina Tar Heels','Ohio':'Ohio Bobcats','Oklahoma':'Oklahoma Sooners',
'Oregon':'Oregon Ducks','South Carolina':'South Carolina Gamecocks','Tennessee':'Tennessee Volunteers',
'Texas':'Texas Longhorns','Utah':'Utah Utes','Virginia':'Virginia Cavaliers','Washington':'Washington Huskies',
'Western Michigan':'Western Mich. Broncos','Houston':'Houston Cougars','Delaware':'Delaware Blue Hens',
'Northwestern':'Northwestern Wildcats','San Diego State':'San Diego St. Aztecs'}
STATE=re.compile(r',\s*([A-Z]{2})\s*$')
POSITION={'QB':{'QB'},'RB':{'RB','FB'},'WR':{'WR'},'TE':{'TE'},
'OL':{'OL','OT','OG','C'},'DL':{'DL','DT','DE'},'EDGE':{'DL','DE','LB'},
'LB':{'LB','DE'},'DB':{'DB','CB','S'},'ST':{'K','P','LS'},'ATH':set()}
def normalize_name(s):
    s=''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))
    # NCAA typography sometimes uses lll in lieu of III. Keep suffix removal limited to final tokens.
    s=re.sub(r'\s+(jr|sr|ii|iii|iv|v|lll)\.?$', '', s.strip())
    return ''.join(c for c in s if c.isalnum())
def hometown_state(s):
    m=STATE.search((s or '').upper())
    return m.group(1) if m else ''
def rating(r):
    return str(r['stars']) if r.get('stars') in (2,3,4,5) and isinstance(r.get('rating'),(int,float)) and r['rating']>0 else 'unknown'
def read_roster(path):
    with gzip.open(path,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def map_schools(schools,roster):
    labels={r['team_name'] for r in roster}
    out={}
    for team in schools:
        if team in NON_FBS_2025:continue
        if team in EXACT:
            matches=[EXACT[team]] if EXACT[team] in labels else []
        else:
            prefix=ALIASES.get(team,team)+' '
            matches=sorted(x for x in labels if x.startswith(prefix))
        if len(matches)!=1:raise ValueError(f'Unreviewed NCAA team mapping {team}: {matches}')
        out[team]=matches[0]
    if len(set(out.values()))!=len(out):raise ValueError('Duplicate NCAA team map')
    return out
def integer(s):
    try: return int(s)
    except (ValueError,TypeError):return None
def classify(recruits, roster, prior, schools, year):
    if any(int(x['season'])!=year for x in roster) or any(int(x['season'])!=year-1 for x in prior):
        raise ValueError('Roster season or prior-season mismatch')
    mapping=map_schools(schools,roster)
    index=collections.defaultdict(list); prior_names=collections.defaultdict(list); current_names=collections.defaultdict(list)
    for x in roster:
        n=normalize_name(x['player_name']);index[x['team_name'],n].append(x);current_names[n].append(x)
    for x in prior:
        prior_names[normalize_name(x['player_name'])].append(x)
    subset=[r for r in recruits if r['year']==year and r['school'] in mapping]
    duplicates=collections.Counter((r['school'],normalize_name(r['name'])) for r in subset)
    results=[]
    for r in subset:
        team=r['school'];name=normalize_name(r['name']);state=r['state'].upper().strip()
        label=mapping[team]; options=index[label,name]; found=None
        if duplicates[team,name]>1:status='duplicate_recruit'
        elif len(options)>1:status='ambiguous_roster'
        elif not options:
            status='different_school_match' if any(state and hometown_state(x['hometown'])==state for x in current_names[name]) else 'not_matched'
        else:
            found=options[0];actual_state=hometown_state(found['hometown'])
            gp,gs=integer(found.get('games_played')),integer(found.get('games_started'))
            if any((bool(state) and hometown_state(x.get('hometown'))==state) or x['team_name']==label for x in prior_names[name]):
                status='prior_roster_evidence'
            elif found['player_class']!='Fr.':status='not_freshman_label'
            elif not state or not actual_state or state!=actual_state:status='hometown_needs_review'
            elif not found['position'] or (r['position']!='ATH' and found['position'] not in POSITION.get(r['position'],set())):status='position_needs_review'
            elif gp is None or gs is None or not 0<=gs<=gp<=17:status='participation_needs_review'
            else:status='candidate'
        item={'school':team,'year':year,'name':r['name'],'position':r['position'],'rating':rating(r),'status':status}
        if found:
            item.update(ncaa_id=found['player_id'],ncaa_name=found['player_name'],ncaa_position=found['position'],ncaa_class=found['player_class'],gp_raw=found['games_played'],gs_raw=found['games_started'],ncaa_hometown=found['hometown'],recruit_hometown=r['city']+', '+state)
        results.append(item)
    # Refuse any duplicate identity across accepted candidates, regardless of name normalization.
    by_id=collections.Counter(x['ncaa_id'] for x in results if x['status']=='candidate')
    for x in results:
        if x['status']=='candidate' and (not x['ncaa_id'] or by_id[x['ncaa_id']]>1):x['status']='duplicate_ncaa_identity'
    counts=collections.Counter(x['status'] for x in results)
    per_team={t:dict(collections.Counter(x['status'] for x in results if x['school']==t)) for t in mapping}
    per_position={p:dict(collections.Counter(x['status'] for x in results if x['position']==p)) for p in sorted({x['position'] for x in results})}
    return {'schema':1,'year':year,'status':'candidate linkage audit only — not verified playing time','programs_mapped':len(mapping),'school_map':mapping,'status_counts':dict(counts),'per_team':per_team,'per_position':per_position,'rows':results}
def read_vetted_site(site):
    """Read existing generated HS-only player pages, not another rating provider."""
    rows=[]; sources={}
    import hashlib
    for pos in POSITION:
        if pos=='ST':continue # no HS player page in this version; do not impute specialists
        path=site/'f'/f'{pos}.json'
        b=path.read_bytes()
        sources[pos]=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
        for r in json.loads(b):
            if not isinstance(r,list) or len(r)<14:raise ValueError(f'Invalid {pos} player record')
            name,y,stars,rt,state,city,school=r[:7]
            if 2019<=y<=2025:
                rows.append(dict(position=pos,name=name,year=y,stars=stars,rating=rt,state=state,city=city,school=school,path=r[13]))
    return {'schema':1,'sources':sources,'rows':rows}
def main():
    p=argparse.ArgumentParser(description=__doc__);src=p.add_mutually_exclusive_group(required=True);src.add_argument('--recruits',type=Path);src.add_argument('--site-dir',type=Path);p.add_argument('--roster',type=Path,required=True);p.add_argument('--prior-roster',type=Path,required=True);p.add_argument('--site-data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--year',type=int,default=2025);a=p.parse_args()
    if a.year!=2025:p.error('2025 school crosswalk only: verify season membership and aliases before other years')
    raw=json.loads(a.recruits.read_text()) if a.recruits else read_vetted_site(a.site_dir);d=classify(raw['rows'],read_roster(a.roster),read_roster(a.prior_roster),json.loads(a.site_data.read_text())['fbs'],a.year)
    d['source_commit']=raw.get('source_commit');d['source_blobs']=raw.get('sources')
    a.output.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({k:d[k] for k in ('year','programs_mapped','status_counts')},indent=2))
if __name__=='__main__':main()
