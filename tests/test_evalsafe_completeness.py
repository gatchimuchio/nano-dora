import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.evalsafe.proof import propose,verify

class CompletenessTests(unittest.TestCase):
    q="Assess completeness of the following fields: inspector, station and inspection date."
    c=["2: Some of the requested fields are completed.","5: All of the requested fields are filled.","0: None of the requested fields are populated."]
    def test_evaluate_actual_field_states(self):
        for date,answer in (("2027-01-01",1),("____",0)):
            for cs in (self.c,self.c[::-1]):
                m=({"本文":"Inspector: A S\nStation: West\nInspection date: "+date},)
                p=propose(self.q,cs,m,"score")
                self.assertIsNotNone(p)
                self.assertEqual(cs[p.index],self.c[answer])
                self.assertTrue(verify(self.q,cs,m,"score",p))
        m=({"本文":"Inspector: ___\nStation: ___\nInspection date: ___"},)
        self.assertEqual(propose(self.q,self.c,m,"score").index,2)
    def test_missing_not_blank(self):
        for doc in ("Inspector: A S\nStation: West","Inspector: A S\nStation: West\nInspection date: 2027-01-01\nStation: East","Inspector: A S\nStation: West\nInspection date: possibly tomorrow"):
            self.assertIsNone(propose(self.q,self.c,({"本文":doc},),"score"))
    def test_additional_criterion_is_not_established(self):
        m=({"本文":"Inspector: A S\nStation: West\nInspection date: 2027-01-01"},)
        self.assertIsNone(propose(self.q,[self.c[0],self.c[1]+" and verified.",self.c[2]],m,"score"))
