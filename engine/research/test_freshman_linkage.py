import unittest
from freshman_linkage import classify,normalize_name,rating

def recruit(name,school='LSU',state='LA',position='OL',stars=3,rt=.85):
    return dict(year=2025,name=name,position=position,school=school,state=state,city='Baton Rouge',stars=stars,rating=rt)
def roster(name,team='LSU Fighting Tigers',state='LA',pos='OL',klass='Fr.',gp='0',gs='0',year=2025,uid='1'):
    return dict(season=str(year),team_name=team,player_name=name,player_id=uid,hometown='Baton Rouge, '+state,position=pos,player_class=klass,games_played=gp,games_started=gs)
class Linkage(unittest.TestCase):
    def test_candidates_not_results(self):
        rs=[recruit('True One Jr.'),recruit('Prior Player'),recruit('Mismatch'),recruit('Elsewhere'),recruit('Old Class'),recruit('Position'),recruit('Missing'),recruit('Bad Stats')]
        now=[roster('True One',uid='1'),roster('Prior Player',uid='2'),roster('Mismatch',state='TX',uid='3'),roster('Elsewhere',team='Auburn Tigers',uid='4'),roster('Old Class',klass='So.',uid='5'),roster('Position',pos='WR',uid='6'),roster('Bad Stats',gp='0',gs='1',uid='7')]
        prior=[roster('Prior Player',year=2024,uid='8')]
        out=classify(rs,now,prior,['LSU'],2025)
        self.assertEqual(out['status_counts'],{'candidate':1,'prior_roster_evidence':1,'hometown_needs_review':1,'different_school_match':1,'not_freshman_label':1,'position_needs_review':1,'not_matched':1,'participation_needs_review':1})
        self.assertEqual(out['rows'][0]['gp_raw'],'0')
        self.assertNotIn('cohorts',out)
    def test_duplicate_recruit(self):
        out=classify([recruit('Test'),recruit('Test')],[roster('Test')],[],['LSU'],2025)
        self.assertEqual(out['status_counts'],{'duplicate_recruit':2})
    def test_unknown_rating(self):
        self.assertEqual(rating(recruit('Test',stars=0,rt=0)),'unknown')
        self.assertEqual(rating(recruit('Test',stars=3,rt=0)),'unknown')
        self.assertEqual(normalize_name("J. D. Player III"),'jdplayer')
    def test_mismatch_season(self):
        with self.assertRaises(ValueError):classify([recruit('Test')],[roster('Test',year=2024)],[],['LSU'],2025)
if __name__=='__main__':unittest.main()
