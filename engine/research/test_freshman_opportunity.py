import unittest,copy,json
from pathlib import Path
from freshman_opportunity import build
P=Path(__file__).parent
def fixture():
 return {'schema':1,'mode':'pilot','sources':[{'label':'Test only','url':'https://example.com'}],'cohorts':[{'team':'A','year':2025,'team_games':13,'cohort_scope':'initial signing cohort','players':[
  {'key':'a','position':'OL','rating':'3','status':'confirmed','gp':8,'gs':5},
  {'key':'b','position':'WR','rating':'3','status':'confirmed','gp':0,'gs':0},
  {'key':'c','position':'WR','rating':'unknown','status':'unresolved','gp':None,'gs':None},
  {'key':'d','position':'DB','rating':'2','status':'confirmed','gp':13,'gs':None}]}]}
class Test(unittest.TestCase):
 def test_filter(self):
  d=build(fixture());g={(x['position'],x['rating']):x for x in d['cohorts'][0]['groups']}
  a=g['all','all'];self.assertEqual((a['cohort'],a['measured'],a['start_measured'],a['any'],a['four'],a['half'],a['started']),(4,3,2,2,2,2,1))
  self.assertEqual(g['OL','3']['measured'],1);self.assertEqual(g['WR','3']['any'],0)
  self.assertEqual(g['WR','unknown']['measured'],0)
 def test_fail_closed(self):
  for field,val in [('gp',14),('gs',9),('status','unresolved'),('position','UNMAPPED'),('rating','0')]:
   x=fixture();x['cohorts'][0]['players'][0][field]=val
   with self.assertRaises(ValueError):build(x)
  x=fixture();x['cohorts'][0]['players'][1]['key']='a'
  with self.assertRaises(ValueError):build(x)
  x=fixture();x['mode']='validated'
  with self.assertRaises(ValueError):build(x)
 def test_validated_gate(self):
  x=fixture();x['mode']='validated';x['cohorts'][0].update(cohort_scope='complete signing cohort',reviewed=True)
  with self.assertRaises(ValueError):build(x) # 3/4 is below threshold
  x['cohorts'][0]['players'][2].update(status='confirmed',gp=0,gs=0)
  self.assertEqual(build(x)['mode'],'validated')
if __name__=='__main__':unittest.main()
