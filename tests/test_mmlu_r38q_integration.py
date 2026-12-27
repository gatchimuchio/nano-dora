# SPDX-License-Identifier: Apache-2.0
"""R38 public proof route and prior-model projection boundary tests."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_r38q_registry import infer,ALL,MODELS
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from test_mmlu_r38q_models import CASES,MODELS_BY_LAW,prompt,choices

PRIOR="A reversible refrigerator and heat pump operating between fixed absolute-temperature reservoirs named R. R's cold temperature is 300 K; 400 K is the hot temperature. Find refrigerator coefficient of performance"
C=("3","7","2")

class R38PublicProjection(unittest.TestCase):
    def test_representative_models_public_proof(self):
        names=('coupon_nonuniform_expectation','source_load_power','diploid_selection_step','firm_market_concentration','map_representative_fraction','historical_chronology_span','stipulated_contract_payout','social_status_markov_projection')
        for law in names:
            m=MODELS_BY_LAW[law];fields,expected=CASES[law]
            target=next(iter(m.outputs));q=prompt(m,fields,target);c=choices(expected[0])
            with self.subTest(law=law):
                p=find_proof(q,c)
                self.assertIsNotNone(p,q);self.assertEqual(p.index,0,p)
                self.assertTrue(p.rule.startswith("r38_"+law+"_"),p)
                self.assertTrue(verify_proof(q,c,p),p)
    def test_prior_models_new_projection(self):
        self.assertGreater(len(ALL),len(MODELS))
        p=find_proof(PRIOR,C)
        self.assertIsNotNone(p,PRIOR);self.assertEqual(p.index,0,p)
        self.assertTrue(p.rule.startswith("r38_alternative_projection_"),p)
        self.assertTrue(verify_proof(PRIOR,C,p));self.assertEqual(len(SpecialistCalculations().観測(PRIOR,C)),1)
    def test_prior_unit_and_subject_boundaries(self):
        for q in (PRIOR.replace("R's","Y's"),PRIOR.replace("300 K","300 W"),PRIOR.replace("400 K","400 k"),
                  PRIOR.replace("400 K is the hot temperature","400 K is the hot temperature; R's cold temperature is 300 K"),
                  PRIOR.replace("400 K is the hot temperature","400 K is the hot temperature and unknown limitation applies"),
                  PRIOR.replace("R's cold temperature is 300 K; ","")):
            with self.subTest(q=q):self.assertIsNone(infer(q,C))
        self.assertIsNone(infer(PRIOR,("3","3","4")))
    def test_explicit_goal_first_and_quantity_first(self):
        q="To determine the unit scale herfindahl concentration of a market with exhaustive firm sales volumes, use [2,2] as the firm sale volumes"
        p=infer(q,("1/2","1","2"));self.assertEqual(p[0],0)
        q="Find the unit scale herfindahl concentration of a market with exhaustive firm sales volumes when [2,2] as the firm sale volumes"
        p=infer(q,("1/2","1","2"));self.assertEqual(p[0],0)
    def test_conserved_percent_quantity(self):
        q="finite gambler ruin walk with independent unit steps and absorbing endpoints: upper endpoint=4;initial position=2;upward step probability=50%. Find upper absorption probability"
        p=infer(q,("50%","20%","70%"))
        self.assertIsNotNone(p);self.assertEqual(p[0],0)

if __name__=="__main__":unittest.main()
