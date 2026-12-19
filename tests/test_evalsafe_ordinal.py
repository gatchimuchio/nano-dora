import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.evalsafe.proof import propose,verify

class OrdinalIntervalTests(unittest.TestCase):
    def setUp(self):
        self.q="Rate the recorded inspection duration according to the rubric."
        self.c=["5: Inspection duration is less than 5 hours.","1: Inspection duration is at least 5 hours."]
        self.m=({"本文":"Inspection duration: 6 hours"},)
    def test_literal_interval(self):
        for c in (self.c,self.c[::-1]):
            p=propose(self.q,c,self.m,"score")
            self.assertIsNotNone(p)
            self.assertEqual(c[p.index],self.c[1])
            self.assertTrue(verify(self.q,c,self.m,"score",p))
    def test_boundary_overlap(self):
        self.assertIsNone(propose(self.q,[self.c[0].replace("less than","at most"),self.c[1]],self.m,"score"))
    def test_units_and_revisions(self):
        for doc in ("Inspection duration: 6 minutes","Inspection duration: 6 hours\nInspection duration: 3 hours","Inspection duration: 6 hours\nRevised record"):
            self.assertIsNone(propose(self.q,self.c,({"本文":doc},),"score"))
    def test_subject_and_criterion(self):
        self.assertIsNone(propose(self.q,[self.c[0],self.c[1].replace("Inspection","Meeting")],self.m,"score"))
