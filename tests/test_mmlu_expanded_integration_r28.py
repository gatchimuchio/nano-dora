# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic checks through the common specialist proof contract."""
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from mmlu_scientific_models import readers

class ExpandedIntegration(unittest.TestCase):
    def test_specialist_contract(self):
        cases=(
            ("A firm has selling price=$20, variable cost=$12, fixed cost=$120. Calculate break-even units",("15","12","18"),0),
            ("Financial data: current assets=$180, current liabilities=$60. Find current ratio",("3","2","1"),0),
            ("Transaction schedule: r1(x), w1(x), r2(x), w2(y), c1, c2. Is the schedule cascadeless",("no","yes"),0),
            ("Simple moving average model: actuals=[1,3,5,9]; window=2. Find next period forecast",("7","5"),0),
            ("Binary search tree model: keys=[3,1,2,6,4]. Find preorder traversal",("[3,1,2,6,4]","[1,2,3,4,6]"),0),
            ("Paired data: x=[1,2,3]; y=[3,2,1]. Find spearman's rank correlation",("-1","0","1"),0),
            ("Markov chain model: transition matrix=[[1/2,1/2],[1/4,3/4]]. Find stationary distribution",("[1/3,2/3]","[1/2,1/2]"),0),
            ("Relational schema: attributes={A,B,C}; functional dependencies=[{A}->{B};{B}->{C}]. Find closure of {A}",("{A,B,C}","{A,B}","{A,C}"),0),
            ("Data: spot=$100, present value of strike=$90, european put premium=$5. Find european call price by no-dividend put-call parity",("15","5","10"),0),
            ("Binary Bayesian network with lexicographic parent assignment order 0 before 1: a parents=[] probabilities=[1/2]; b parents=[a] probabilities=[1/5,4/5]. Find probability of a=1 and b=1",("2/5","1/5","1/2"),0),
            ("A court has authority over a particular defendant. Which legal concept is described?",("personal jurisdiction","subject matter jurisdiction","standing"),0),
            ("Which concept best describes concurrent threads operating on shared state with a result that depends on timing?",("deadlock","race condition","mutual exclusion"),1),
            ("Which process is defined as RNA polymerase using a DNA template to synthesize RNA?",("translation","transcription","reverse transcription"),1),
            ("A firm introduces a new product with a low initial price in order to gain market share. Which strategy is used?",("price skimming","penetration pricing","bundle pricing"),1),
            ('In the sentence "The engine was repaired by the mechanic", which noun phrase is the agent?',("mechanic","engine","clerk"),0),
            ("Steady conductive thermal network with thermal conductance(A,B)=2 W/K; thermal conductance(B,C)=2 W/K; thermal conductance(A,C)=3 W/K. Find equivalent thermal resistance between A and C in K/W.",("0.25","0.5","4"),0),
        )
        for question,choices,index in cases:
            with self.subTest(question=question):
                proof=find_proof(question,choices)
                self.assertIsNotNone(proof,question)
                self.assertEqual(proof.index,index)
                self.assertTrue(verify_proof(question,choices,proof))
                self.assertEqual(len(SpecialistCalculations().観測(question,choices)),1)

    def test_scientific_reader_allowlist(self):
        self.assertEqual(len(readers()),66)
        self.assertEqual(len({name for _,name in readers()}),66)
        self.assertIsNone(find_proof("Which of the following unspecified alternatives is desirable?",("first","second","third")))
