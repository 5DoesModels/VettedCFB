#!/usr/bin/env python3
"""Attach existing Vetted ratings and signing positions to an already reviewed ledger.

Only exact school/year/name identities and explicitly reviewed aliases are accepted.
Never change cohort selection, participation counts or measurement status here.
"""
import argparse,collections,json,re
from pathlib import Path
from freshman_linkage import normalize_name,rating,read_vetted_site
from freshman_opportunity import build

# Official initial signing announcement spells this recruit Glosten;
# the 2025 roster and 2026 bio use Gloston (same high school).
ALIASES={('Louisiana',2025,'jaydengloston'):'jaydenglosten'}
def enrich(ledger,recruits,source_commit):
    index=collections.defaultdict(list)
    for r in recruits:
        index[(r['school'],r['year'],normalize_name(r['name']))].append(r)
    for c in ledger['cohorts']:
        for p in c['players']:
            # This adapter specifically targets the original pilot keys (team|punctuation-stripped name).
            old=p['key'].split('|',1)[1]
            # Original keys stripped punctuation without preserving suffix token boundaries.
            names=[r for r in recruits if r['school']==c['team'] and r['year']==c['year'] and ''.join(x for x in r['name'].casefold() if x.isalnum())==old]
            if not names:
                alias=ALIASES.get((c['team'],c['year'],old))
                if alias:names=index[c['team'],c['year'],alias]
            if len(names)!=1:raise ValueError(f'Unreviewed recruit identity: {p["key"]}')
            r=names[0];p['position']=r['position'];p['rating']=rating(r)
    ledger['sources'].append({'label':'Vetted published high-school recruit data (position files, frozen revision)','url':f'https://github.com/5DoesModels/VettedCFB/tree/{source_commit}/site/f'})
    ledger['notes']=[x for x in ledger['notes'] if 'rating filter not yet measured' not in x and 'Position is signing position' not in x]
    ledger['notes'] += [
       'All 41 original pilot recruits link to Vetted’s existing high-school recruit rating records. We use Vetted’s original position group to align with its development comparison, not the later depth-chart position.',
       'Three discordant NCAA vs school participation records remain withheld (LSU two, Louisiana one). Zero is explicitly recorded participation, never a missing roster or unlinked player.',
       'The 2025 national candidate-linkage audit is not included in published pilot results: candidate matches still need official enrollment and participation verification.'
    ]
    return ledger
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ledger',type=Path,required=True);src=p.add_mutually_exclusive_group(required=True);src.add_argument('--recruits',type=Path);src.add_argument('--site-dir',type=Path);p.add_argument('--commit');p.add_argument('--output',type=Path,required=True);p.add_argument('--enriched-ledger',type=Path);a=p.parse_args()
    d=json.loads(a.recruits.read_text()) if a.recruits else read_vetted_site(a.site_dir);commit=a.commit or d.get('source_commit')
    if not commit or not re.fullmatch('[0-9a-f]{40}',commit):p.error('Frozen source commit SHA required')
    ledger=enrich(json.loads(a.ledger.read_text()),d['rows'],commit)
    if a.enriched_ledger:a.enriched_ledger.write_text(json.dumps(ledger,indent=2)+'\n')
    a.output.write_text(json.dumps(build(ledger),separators=(',',':'),ensure_ascii=False)+'\n')
if __name__=='__main__':main()
