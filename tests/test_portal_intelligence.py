import importlib.util
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location("portal_builder",Path(__file__).parents[1]/"engine/portal_intelligence/build.py")
m=importlib.util.module_from_spec(spec)
class PortalTest(unittest.TestCase):
    def setUp(self):
        self.good={"asof":"2026-12-27","rows":[{"id":"p-1","name":"Example Player","position":"QB","origin":"California","status":"announced_intent","destination":None,"updated":"2026-12-23","sources":[{"label":"Source A","url":"https://example.com/a"},{"label":"Source B","url":"https://other.org/b"}]}],"needs":[]}
    def runTest(self): pass
    def test_accepted(self): self.assertEqual(m.validate(self.good)["rows"][0]["id"],"p-1")
    def test_duplicate(self):
        self.good["rows"].append(dict(self.good["rows"][0]))
        with self.assertRaises(ValueError): m.validate(self.good)
    def test_commitment_requires_destination(self):
        self.good["rows"][0]["status"]="confirmed_commitment"
        with self.assertRaises(ValueError): m.validate(self.good)
    def test_duplicate_domain(self):
        self.good["rows"][0]["sources"][1]["url"]="https://example.com/b"
        with self.assertRaises(ValueError): m.validate(self.good)
    def test_dates(self):
        self.good["rows"][0]["updated"]="2026-12-28"
        with self.assertRaises(ValueError): m.validate(self.good)
if __name__=="__main__":
    spec.loader.exec_module(m)
    unittest.main()
