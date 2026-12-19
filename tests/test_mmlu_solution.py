import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_solution import infer

class SolutionProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"solution_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_half_life(self):
        q="A first-order reaction has a half-life of 60 seconds. What is the rate constant for this reaction?"
        c=("0.0116 s^-1","0.0058 s^-1","2.4 min^-1")
        self.check(q,c,0,"half_life")
        self.check(q.replace("60 seconds","120 seconds"),c,1,"half_life")
        self.assertIsNone(infer(q,c+("0.693 min^-1",)))
        self.assertIsNone(infer(q.replace("first-order","second-order"),c))
    def test_decay(self):
        q="The specific rate constant, k, for a certain first-order reaction is 1 h^-1. What mass of a 2.000 g sample of starting material will remain after 1 h?"
        c=("0.736 g","1.472 g","0.271 g")
        self.check(q,c,0,"decay_mass")
        self.check(q.replace("2.000 g","4.000 g"),c,1,"decay_mass")
    def test_gibbs_duhem(self):
        q="A mixture of water and ethanol is prepared with a mole fraction of water of 0.25. If a small change in the mixture composition results in an increase in the chemical potential of water by 0.60 J mol^{-1}, by how much will the chemical potential of ethanol change?"
        c=("-0.20 J mol^{-1}","-0.60 J mol^{-1}","0.20 J mol^{-1}")
        self.check(q,c,0,"gibbs_duhem")
        self.check(q.replace("0.25","0.50"),c,1,"gibbs_duhem")
        self.assertIsNone(infer(q.replace("0.25","1.00"),c))
    def test_raoult(self):
        q="The vapor pressures of pure A and B at 20°C are 160 and 80 torr, respectively. Calculate (a) the partial pressures of A and B, (b) the total vapor pressure of the solution, and (c) the mole fraction of B in the vapor above a solution with 0.25 mole fraction B."
        c=("p_A=120 torr, p_B=20 torr, p_total=140 torr, x_B,vap=0.143","p_A=80 torr, p_B=40 torr, p_total=120 torr, x_B,vap=0.333","p_A=120 torr, p_B=20 torr, p_total=140 torr, x_B,vap=0.250")
        self.check(q,c,0,"raoult")
        self.check(q.replace("0.25","0.50"),c,1,"raoult")
        self.assertIsNone(infer(q,c[:0]+(c[2],)))
