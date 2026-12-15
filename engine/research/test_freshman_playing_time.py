import importlib.util,json,tempfile,unittest
from pathlib import Path
q=Path(__file__).resolve().parent/'freshman_playing_time.py'
if not q.exists():q=Path(__file__).resolve().parents[1]/'engine'/'research'/'freshman_playing_time.py'
spec=importlib.util.spec_from_file_location('freshman',q);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Study(unittest.TestCase):
 def test_coverage_and_deduplication(self):
    def rec(i,n,kind='HighSchool',year=2025,team='LSU'):return dict(id=i,name=n,recruitType=kind,year=year,committedTo=team,stars=3)
    R=[rec(1,'A One'),rec(2,'B Two'),rec(3,'C Three'),rec(4,'D Four'),rec(5,'E Five','JUCO'),rec(6,'F Six',year=2024)]
    def row(i,n,p,ids):return dict(id=i,firstName=n.split()[0],lastName=n.split()[1],team='LSU',position=p,recruitIds=ids)
    rows=[row(101,'A One','WR',[1]),row(102,'B Two','OL',[2]),row(103,'C Three','LB',[]),row(104,'D Four','QB',[4]),row(105,'E Five','RB',[5]),row(106,'F Six','RB',[6])]
    schedule=[dict(id=i,season=2025,seasonType='regular',completed=True,homeTeam='LSU',awayTeam='Other') for i in (10,11)]
    def box(i,athletes):return dict(id=i,teams=[dict(team='LSU',categories=[dict(types=[dict(athletes=athletes),dict(athletes=athletes)])])])
    with tempfile.TemporaryDirectory() as td:
      p=Path(td)/'gp_2025_1.json';p.write_text(json.dumps([box(10,[dict(id=101,stat='2'),dict(id=103,stat='0'),dict(id=104,stat='1')]),box(10,[dict(id=101,stat='2')]),box(11,[dict(id=101,stat='1/2'),dict(id=103,stat='0.5')])]))
      report=m.study(R,{2024:[rows[-1]],2025:rows},{2025:[p,p]},schedule,[2025],['LSU'])['records'][0]
      self.assertTrue(report['eligible_for_comparison']);self.assertEqual((report['recorded_signees'],report['roster_matched'],report['box_games']),(4,4,2))
      observed={a['id']:a['stat_games'] for a in report['players']};self.assertEqual(observed,{'101':2,'102':None,'103':1,'104':1})
      self.assertEqual(report['name_match'],1)
      group=next(a for a in report['groups'] if a['position']=='All' and a['stars']=='All');self.assertEqual((group['measured'],group['with_stat'],group['sum_stat_games']),(3,3,4))
      # Unknown coverage is not turned into zero participation.
      p.write_text(json.dumps([box(10,[dict(id=101,stat='2')])]))
      report=m.study(R,{2024:[],2025:rows},{2025:[p]},schedule,[2025],['LSU'])['records'][0]
      self.assertFalse(report['complete_boxes']);self.assertFalse(report['eligible_for_comparison']);self.assertTrue(all(a['stat_games'] is None for a in report['players']))
      self.assertEqual(report['missing_game_ids'],['11'])
      with self.assertRaises(ValueError):m.study(R,{2025:rows},{},schedule,[2025],['LSU'])
 def test_stats(self):
    for v in ('0','0/0','0-0',None,'--'):self.assertFalse(m.any_stat(v),v)
    for v in ('0.5','-2','1/2','0-1',1):self.assertTrue(m.any_stat(v),v)
if __name__=='__main__':unittest.main()
