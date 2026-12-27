import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location("reconcile",Path(__file__).parents[1]/"engine/portal_intelligence/reconcile.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class TestReconcile(unittest.TestCase):
 def test_missing_conflicts_and_duplicates(self):
  board=[{"id":"a","name":"A. Smith","origin":"California","destination":None,"status":"announced_intent"}]
  source=[{"firstName":"A.","lastName":"Smith","origin":"California","destination":"Indiana"},{"firstName":"A.","lastName":"Smith","origin":"California","destination":"Indiana"},{"firstName":"B","lastName":"Jones","origin":"Oregon State","destination":None}]
  r=m.reconcile(board,source)
  self.assertEqual(r["matched"],1);self.assertEqual(r["duplicates"],1)
  self.assertEqual(len(r["missing"]),1);self.assertEqual(len(r["review"]),1)
  self.assertEqual(board[0]["status"],"announced_intent")
 def test_unmatched_name_not_guessed(self):
  r=m.reconcile([{"name":"J Smith","origin":"X","destination":None}], [{"firstName":"John","lastName":"Smith","origin":"X"}])
  self.assertEqual(r["matched"],0);self.assertEqual(len(r["missing"]),1)
if __name__=="__main__": unittest.main()
