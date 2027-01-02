# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.scientific_natural_r33 import find_scientific_natural_r33 as solve,MODELS

class ScientificNaturalR43(unittest.TestCase):
    def check(self,q,choices,index):
        result=solve(q,choices)
        self.assertEqual(len(result),1,q)
        self.assertEqual(result[0][0],index)
        i,law,value,unit,trace=result[0]
        self.assertEqual(solve(q,choices[::-1]),((len(choices)-1-i,law,value,unit,trace),))
    def test_calculation_families(self):
        for q,choices,index in (
            ("A reversible carnot heat engine has hot reservoir temperature 600 K and cold reservoir temperature 300 K. What is the thermal efficiency?",("0.5","0.75"),0),
            ("A reversible carnot refrigerator has hot reservoir temperature 400 K and cold reservoir temperature 200 K. What is the coefficient of performance?",("2","1"),1),
            ("A reversible carnot heat pump has hot reservoir temperature 400 K and cold reservoir temperature 200 K. What is the coefficient of performance?",("2","1"),0),
            ("Two ideal resistors connected in parallel has first resistance 6 ohm and second resistance 3 ohm. What is the equivalent resistance?",("9 ohm","2 ohm"),1),
            ("An abstract binary classification contingency table has true positives 80 and false negatives 20. What is the sensitivity?",("0.8","0.2"),0),
            ("An abstract binary classification contingency table has true negatives 90 and false positives 10. What is the specificity?",("0.1","0.9"),1),
            ("An abstract binary classification contingency table has true positives 30 and false positives 10. What is the precision?",("0.75","0.25"),0),
            ("An abstract two-event probability space has joint probability 0.2 and conditioning event probability 0.5. What is the conditional probability?",("0.1","0.4"),1),
            ("An abstract two mutually exclusive events has first event probability 0.2 and second event probability 0.3. What is the union probability?",("0.5","0.06"),0),
            ("An abstract closed population with no migration has initial population size 100, births 20 and deaths 5. What is the final population size?",("115","125"),0),
        ):
            with self.subTest(q=q):self.check(q,choices,index)
    def test_rejections(self):
        for q in ("A reversible carnot heat engine has hot reservoir temperature 300 K and cold reservoir temperature 600 K. What is the thermal efficiency?",
                  "A reversible carnot heat engine has hot reservoir temperature 600 K. What is the thermal efficiency?",
                  "A reversible carnot heat engine has hot reservoir temperature 600 K and cold reservoir temperature 300 kg. What is the thermal efficiency?"):
            self.assertEqual(solve(q,("0.5","0.75")),())
    def test_registry_size(self):
        self.assertGreaterEqual(len(MODELS),30)
        self.assertEqual(len({m.name for _,_,m in MODELS}),len(MODELS))
