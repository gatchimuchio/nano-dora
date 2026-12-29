# SPDX-License-Identifier: Apache-2.0
"""Synthetic R39 scenario, pipeline and cross-generation relation composition."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from test_mmlu_r39q_models import CASES,MODELS_BY_LAW,question
from mmlu_r39x_exact_scenarios import infer
from mmlu_r39x_composed import infer as compose

name="two_cohort_cumulative_risk"
model=MODELS_BY_LAW[name];data,_=CASES[name];target=next(iter(model.outputs))
A=question(model,data,target)
B=question(model,data.replace("first cohort incident count=4","first cohort incident count=6"),target)
C=question(model,data.replace("first cohort incident count=4","first cohort incident count=3"),target)
prefix=f"Compare exact scenarios: A: {A}. B: {B}. "
other=MODELS_BY_LAW["serial_screening_likelihood"]
data2,_=CASES["serial_screening_likelihood"]
Z=question(other,data2.replace("latent positive prevalence=1/2","latent positive prevalence=@p"),tuple(other.outputs)[-1])
P=f"Step 1: {A} as @p. Step 2: {Z}"
CASES_X=(
    (prefix+"Find the ratio of output B to output A",("3/2","2","3")),
    (prefix+"Find output B minus output A",("1/5","1/2","2/5")),
    (prefix+"Find the relative change from output A to output B",("1/2","1/3","3/4")),
    (prefix+"Which scenario has the larger output",("B","A")),
    (prefix+"Which scenario has the smaller output",("A","B")),
    (f"Weighted scenarios: weight=1/2: {A} || weight=1/2: {B}. Find the weighted mean output",("1/2","2/5","3/5")),
    (f"Exact scenarios with a common model: Scenario A: {A}. Scenario B: {B}. Scenario C: {C}. Which scenario has the smallest output",("C","A","B")),
    (P,("8/11","4/5","1/2")),
)
CHAIN_CASES=(
    ("What is the function of the origin of secondary phloem fiber?",("secondary growth","primary growth","cell division")),
    ("What is the location of Tokugawa hatamoto retainers that is also the location of Tokugawa bakuhan polity?",("Tokugawa Japan","early Meiji Japan","Goryeo Korea")),
)
class R39ComposedModels(unittest.TestCase):
    def test_exact_scenarios(self):
        for q,c in CASES_X:
            with self.subTest(q=q):
                p=infer(q,c);self.assertIsNotNone(p,q)
                self.assertEqual(p[0],0)
                self.assertEqual(infer(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(infer(q,(*c,c[0])))
    def test_reject(self):
        ratio=CASES_X[0][0]
        for q in (ratio.replace(B,A).replace("first cohort incident count=4","first cohort incident count=0"),
                  ratio.replace(B,B.replace("first cohort cumulative risk","second cohort cumulative risk")),
                  ratio.replace(B,B.replace(";second cohort incident count=4","")),
                  CASES_X[5][0].replace("weight=1/2","weight=1/3",1),
                  CASES_X[6][0].replace(B,C), P.replace("@p. Step","@y. Step"),
                  P.replace("latent positive prevalence=@p","latent positive prevalence=1/2")):
            self.assertIsNone(infer(q,("1/2","3/2","4/5")),q)
    def test_cross_generation_graph(self):
        for q,c in CHAIN_CASES:
            p=compose(q,c);self.assertIsNotNone(p,q)
            self.assertEqual(p[0],0)
            self.assertEqual(compose(q,c[::-1])[0],len(c)-1)
            self.assertIsNone(compose(q,(*c,c[0])))
        self.assertIsNone(compose(CHAIN_CASES[0][0].replace("secondary phloem fiber","unknown specimen"),CHAIN_CASES[0][1]))
    def test_public_representatives(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for q,c in (CASES_X[0],CASES_X[-1],*CHAIN_CASES):
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p,q);self.assertEqual(p.index,0)
                self.assertTrue(p.rule.startswith("r39_"),p.rule)
                self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
if __name__=="__main__":unittest.main()
