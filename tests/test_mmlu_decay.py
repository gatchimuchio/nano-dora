import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_decay import infer

class Decay(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"decay_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_remaining_time(self):
        q="The half-life of xenon is 10 days. After how many days will only one-sixteenth of a xenon sample remain?"
        c=("40 days","10 days","20 days")
        self.check(q,c,0,"remaining_fraction")
        self.check(q.replace("10 days","5 days"),c,2,"remaining_fraction")
    def test_ratio_reverse(self):
        q="A radioactive sample contains two different isotopes, P and Q. P has a half-life of 4 days, and Q has a half-life of 8 days. Initially in the sample there are twice as many atoms of P as of Q. In how many days will the ratio of the number of atoms of P to Q be reversed?"
        c=("16","8","4")
        self.check(q,c,0,"ratio_reverse")
        self.check(q.replace("4 days","2 days").replace("8 days","4 days"),c,1,"ratio_reverse")
        self.assertIsNone(infer(q.replace("4 days","9 days"),c))
    def test_percent(self):
        q="What is the half-life of an unstable substance if 75% of any given amount of the substance decomposes in 2 hours?"
        c=("1 hour","2 hours","4 hours")
        self.check(q,c,0,"percent")
        self.check(q.replace("75%","50%"),c,1,"percent")
        self.assertIsNone(infer(q.replace("75%","100%"),c))
    def test_clock_mass(self):
        q="A radioactive sample has a half-life of 2 hours. If we start with 4 grams of it at noon, how much remains at 4:00 pm?"
        c=("1 g","2 g","4 g")
        self.check(q,c,0,"clock_mass")
        self.check(q.replace("4:00","2:00"),c,1,"clock_mass")
        self.assertIsNone(infer(q.replace("4:00","13:00"),c))
    def test_isotope_age(self):
        q="An ancient body is found. A count of the radiation emitted from the C^14 in the body is only one eighth that found in persons who have died recently. About how old is the body? (The half-life of C^14 is 5000 years.)"
        c=("15000 years old","10000 years old","5000 years old")
        self.check(q,c,0,"carbon_dating")
        self.check(q.replace("one eighth","one-quarter"),c,1,"carbon_dating")
    def test_reduced_by(self):
        q="Xenon-123 has a half-life of 100 years. Find the time period during which a given amount of this material is reduced by one-quarter."
        c=("41.5 years","200 years","100 years")
        self.check(q,c,0,"reduced_by")
