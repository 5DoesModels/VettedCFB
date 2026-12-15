import unittest,copy
from enrich_freshman_pilot import enrich
class Enrich(unittest.TestCase):
    def setUp(self):
        self.ledger={'schema':1,'mode':'pilot','cohorts':[{'team':'Louisiana','year':2025,'players':[{'key':'Louisiana|jaydengloston','position':'WR','rating':'unknown','gp':0,'gs':0,'status':'confirmed'}]}],'sources':[],'notes':[]}
        self.recruit={'school':'Louisiana','year':2025,'name':'Jayden Glosten','position':'DB','stars':3,'rating':.85}
    def test_known_alias_and_preservation(self):
        p=enrich(copy.deepcopy(self.ledger),[self.recruit],'a'*40)['cohorts'][0]['players'][0]
        self.assertEqual((p['position'],p['rating'],p['gp'],p['gs'],p['status']),('DB','3',0,0,'confirmed'))
    def test_ambiguous_withheld(self):
        with self.assertRaises(ValueError):enrich(copy.deepcopy(self.ledger),[self.recruit,self.recruit],'a'*40)
    def test_unknown_does_not_impute(self):
        with self.assertRaises(ValueError):enrich(copy.deepcopy(self.ledger),[],'a'*40)
if __name__=='__main__':unittest.main()
