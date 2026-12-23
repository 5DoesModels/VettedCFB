import sys,pickle,os
sys.argv=['prep3.py','/home/claude/vetted-cfb/engine']
os.environ['OUT']='/tmp/aud/'; os.environ['PYTHONHASHSEED']='0'
src=open('/home/claude/concept/prep3.py').read()
g={'__name__':'__main__'}
exec(compile(src,'prep3.py','exec'),g)
keep=dict(byc={k:[{f:r.get(f) for f in ('name','year','stars','rating','pg','committedTo','pts','exp','pae','full','_w','draftYear','overall','recruitType','k','mv','_cs','draftTeam')} for r in v] for k,v in g['byc'].items()},
  coaches=g['coaches'],CAREER=g['CAREER'],HC=g['HC'],CONF=g['CONF'],ct=dict(g['ct']),progs=g['progs'],FBS=g['FBS'])
pickle.dump(keep,open('/tmp/aud/dump.pkl','wb'))
print('dumped',len(keep['byc']))
