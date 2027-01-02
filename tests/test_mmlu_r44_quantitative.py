# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic cases; no evaluation corpus is read."""
import math
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve()
# Normal repository placement is tests/; allow standalone development too.
sys.path.insert(0, str(HERE.parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_r44_quantitative import MODELS, infer

def question(model, sample=None):
    observations=sample if sample is not None else model.sample
    return ("A " + model.scope+" has "+", ".join(
        model.family.roles[k].names.split("|")[0]+" "+str(value)
        for k,value in zip(model.keys,observations)
    )+". What is the "+model.family.roles["out"].names+"?")

class QuantitativeR44Tests(unittest.TestCase):
    def test_each_registered_law_direct_and_public(self):
        self.assertGreaterEqual(len(MODELS),150)
        self.assertEqual(len({m.family.name for m in MODELS}),len(MODELS))
        for model in MODELS:
            with self.subTest(model=model.family.name):
                output=model.evaluate(*model.sample)
                self.assertTrue(math.isclose(float(output),float(model.expected),rel_tol=1e-8,abs_tol=1e-10))
                self.assertTrue(model.family.roles["out"].allowed(output))
                q=question(model)
                choices=(str(model.expected),str(model.expected+1))
                p=infer(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],0)
                self.assertEqual(infer(q,choices[::-1]),(1,*p[1:]))
                self.assertIsNone(infer(q,(choices[0],choices[0])))
                self.assertIsNone(infer(q,(str(model.expected+1),str(model.expected+2))))
    def test_natural_metric_question_without_formal_model_name(self):
        for q in (
          "Given net credit sales 1200 and average trade receivables 300. What is the receivables turnover?",
          "What is the receivables turnover given net credit sales 1200 and average trade receivables 300?",
          "The net credit sales are 1200 and average trade receivables are 300. What is the receivables turnover?",
        ):
            p=infer(q,("4","3"))
            self.assertIsNotNone(p)
            self.assertEqual(infer(q,("3","4")),(1,*p[1:]))
        self.assertIsNone(infer("Given population standard deviation 8 and sample size 16. What is the standard error?",("2","3")))
        self.assertIsNone(infer("A single level complete page table for virtual page number width has virtual page number bits 100000000000000000000. What is the page table entry count?",("2","3")))

    def test_refuse_undefined_invalid_or_missing_inputs(self):
        cases=(
          ("A annual trade receivables turnover calculation has net credit sales 1000, average trade receivables 0. What is the receivables turnover?",("0","1000")),
          ("A linear inverse demand monopoly with constant marginal cost has demand intercept 10, absolute demand slope 2, marginal cost 20. What is the interior profit maximizing quantity?",("2","-2")),
          ("A annual inventory turnover based on cost of goods sold has cost of goods sold 1200. What is the inventory turnover?",("6","8")),
          ("A simple complete bipartite graph has first part vertex count 4.5, second part vertex count 6. What is the edge count?",("27","24")),
          ("A two state Markov chain with positive switching rates has first to second transition probability 1.5, second to first transition probability 0.5. What is the stationary first state probability?",("0.25","0.5")),
          ("A two state Markov chain with positive switching rates has first to second transition probability 0.2, first to second transition probability 0.3, second to first transition probability 0.6. What is the stationary first state probability?",("0.75","2/3")),
          ("A fixed payload and header frame format has payload bytes 100, header bytes 20, except header bytes may be 40. What is the payload efficiency?",("5/6","5/7")),
        )
        for q,c in cases:
            with self.subTest(q=q):
                self.assertIsNone(infer(q,c))
if __name__=="__main__":
    unittest.main()
