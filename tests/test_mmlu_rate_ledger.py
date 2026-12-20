# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_rate_ledger import infer
from mmlu_pro_proof import find_proof, verify_proof

class RateLedgerTests(unittest.TestCase):
    def check(self,q,correct,*others):
        for c in permutations((correct,*others)):
            p=infer(q,c)
            self.assertIsNotNone(p,(q,c))
            self.assertEqual(c[p[0]],correct)
            self.assertTrue(p[1].startswith("rate_ledger_"))

    def test_unit_sum(self):
        q="Rental charges are $9 per day and $2 per mile. A truck was rented for 4 days and driven 23 miles. Find the total cost."
        self.check(q,"$82","$78","$92")
        self.check(q.replace("23 miles","13 miles"),"$62","$82")
        self.assertIsNone(infer(q.replace("23 miles","23 kilometres"),("$82","$78")))
        self.assertIsNone(infer(q.replace("4 days","4 days and 2 hours"),("$82","$78")))
        self.assertIsNone(infer(q.replace("per day","per day up to 3 days"),("$82","$78")))
        self.assertIsNone(infer(q,("$82","$82.00")))
        self.assertIsNone(infer(q.replace("23 miles","-23 miles"),("$82","$78")))

    def test_event_loss(self):
        q="How much would be paid with a $70-deductible policy on a covered loss of $120? How much would be paid with a $60-deductible policy on a repair bill of $40?"
        self.check(q,"$50 and $0","$0 and $50","$50 and $40")
        self.assertIsNone(infer(q.replace("covered loss","premium"),("$50 and $0","$0 and $50")))

    def test_price_relationships(self):
        q="Inventory at selling price represents a 25% markup over cost. Its value was $500. Find its value at cost."
        self.check(q,"$400","$375","$625")
        self.assertIsNone(infer(q.replace("over cost","on selling price"),("$400","$375")))
        q="Gross sales were $840. Returns and allowances were 20 percent of the net sales. Net sales + returns and allowances = gross sales. Find the net sales."
        self.check(q,"$700","$672","$840")
        self.assertIsNone(infer(q.replace("+","-"),("$700","$672")))

    def test_premium_condition(self):
        q="The premium rate is $2 per $100. Insurer allows a discount of 25% of the premium if the buyer accepts a policy containing a $300 deductible. Calculate the premium for a policy for $8,000 containing a $300 deductible."
        self.check(q,"$120","$160","$200")
        self.assertIsNone(infer(q.replace("8,000 containing a $300","8,000 containing a $400"),("$120","$160")))

    def test_working_time(self):
        q="A plumber is paid $8 per hour for all time worked up to 35 hours, and 1(1/2) time for work in excess of 35 hours. What is his pay for a 40-hour work week?"
        self.check(q,"$340","$320","$420")
        self.assertIsNone(infer(q.replace("excess of 35","excess of 25"),("$340","$320")))
        q="Jane earns $5 per hour. She is paid time and a half for all hours worked over 40 per week and double the regular rate for Sunday worked. Last week she worked 44 hours during the regular week and 2 hours on Sunday. What were her gross earnings for the week?"
        self.check(q,"$250","$230","$260")

    def test_core_proof_replay(self):
        q="Rental charges are $9 per day and $2 per mile. A truck was rented for 4 days and driven 23 miles. Find the total cost."
        c=("$78","$82","$92")
        proof=find_proof(q,c)
        self.assertIsNotNone(proof)
        self.assertTrue(verify_proof(q,c,proof))
        self.assertFalse(verify_proof(q.replace("23 miles","24 miles"),c,proof))

if __name__=="__main__":
    unittest.main()
