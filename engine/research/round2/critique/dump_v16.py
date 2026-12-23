# Re-run prep3 (v1.6 settings) in memory and keep what the critique needs. Writes only to this folder.
import sys,pickle,os
D=os.path.dirname(os.path.abspath(__file__))
os.environ['OUT']=D+'/out/'; os.environ['PYTHONHASHSEED']='0'; os.environ['DEV2']='1'; os.environ['MATS']='1'
sys.argv=['prep3.py','/home/claude/vetted-cfb/engine']
os.chdir('/home/claude/concept')
src=open('/home/claude/vettedcfb/engine/research/prep3.py').read()
g={'__name__':'__main__'}
exec(compile(src,'prep3.py','exec'),g)
F=('name','year','stars','rating','pg','committedTo','pts','exp','pae','full','_w','draftYear','overall','recruitType','k','mv','_cs','draftTeam','round','tier')
keep=dict(byc={k:[{f:r.get(f) for f in F}|{'_o':(r['_o']['name'],r['_o']['year'],r['_o']['committedTo']) if '_o' in r else None} for r in v] for k,v in g['byc'].items()},
  coaches=g['coaches'],CAREER=g['CAREER'],HC=g['HC'],CONF=g['CONF'],ct=dict(g['ct']),progs=g['progs'],FBS=g['FBS'],LF=dict(g['LF']),
  INTERIM=g['INTERIM'],CS=g['CS'],COV=g['COV'],DEVK=g['DEVK'],P=[{f:r.get(f) for f in F} for r in g['P']])
pickle.dump(keep,open(D+'/out/dump_v16.pkl','wb'))
print('dumped',len(keep['byc']))
