# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic observations for every R45 authored quantitative route."""
from pathlib import Path
import sys
import math
import unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r45_quantitative import MODELS,infer
from mmlu_r45_quantitative_core import compile_expr,run_expr

def observation_text(m):
    return ", ".join(m.family.roles[k].names.split("|")[0]+" "+str(v)
                     for k,v in zip(m.inputs,m.sample))
def question(m):
    return "A "+m.scope+" has "+observation_text(m)+". What is the "+m.family.roles["out"].names+"?"
def options(m):
    target=m.expected
    wrong=target+abs(target)*2+100
    return (str(target),str(wrong))

class R45Quantitative(unittest.TestCase):
    def test_inventory(self):
        self.assertGreaterEqual(len(MODELS),500)
        self.assertEqual(len({m.name for m in MODELS}),len(MODELS))
        self.assertEqual(len({(m.scope,m.target,m.inputs) for m in MODELS}),len(MODELS))

    def test_guarded_formula_runtime(self):
        with self.assertRaises(ValueError):
            run_expr(compile_expr("2**a",{"a"}),{"a":F(10**30)})
        with self.assertRaises(ValueError):
            run_expr(compile_expr("comb(a,b)",{"a","b"}),{"a":F(10**30),"b":F(2)})
        for text in ("open(1)","a.__class__","[a]","a[0]","__import__(1)"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):compile_expr(text,{"a"})

    def test_invalid_inputs(self):
        bad=(
            ("A market price to book equity ratio has market price per share 40, book value per share 0. What is the price to book ratio?",("0","10")),
            ("A two bracket income tax with positive threshold and no deductions has taxable income -1, first bracket threshold 50, first bracket tax rate 0.1, second bracket tax rate 0.2. What is the total tax liability?",("0","1")),
            ("A stable single server Markov queue steady state total time has arrival rate 4, service rate 2. What is the mean time in system?",("0.5","-0.5")),
            ("A linear regression omnibus F with intercept has explained sum of squares 8, residual sum of squares 2, predictor count 3, sample size 4. What is the regression F statistic?",("0","1")),
            ("A power of two virtual memory page size has page size in bytes 1000. What is the page offset bit count?",("10","9")),
            ("A byte addressed memory with fixed binary address width has address bit count 1000000000000000000000000. What is the maximum addressable bytes?",("100","0")),
            ("A two event probability with missing context has first event probability 0.4. What is the joint event probability?",("0.4","0.2")),
            ("Given annual discount rate 0.1. What is the zero coupon bond price?",("100","0")),
            ("Given original reading 12. What is the converted reading?",("120","12")),
        )
        for q,c in bad:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))

def make_case(m):
    def check(self):
        value=m.value(dict(zip(m.inputs,m.sample)))
        self.assertTrue(math.isclose(float(value),float(m.expected),rel_tol=1e-8,abs_tol=1e-10),(m.name,value,m.expected))
        q=question(m)
        c=options(m)
        a=infer(q,c)
        self.assertIsNotNone(a,m.name)
        self.assertEqual(a[0],0)
        self.assertEqual(a[1],"r45_quantitative_"+m.name)
        self.assertEqual(infer(q,c[::-1]),(1,*a[1:]))
        self.assertIsNone(infer(q,(c[0],c[0])))
        self.assertIsNone(infer(q,(c[1],str(m.expected+abs(m.expected)*3+200))))
        if m.free:
            natural="What is the "+m.family.roles["out"].names+" given "+observation_text(m)+"?"
            b=infer(natural,c)
            self.assertIsNotNone(b,(m.name,natural))
            self.assertEqual(b[0],0)
            self.assertEqual(infer(natural,c[::-1]),(1,*b[1:]))
    return check

for i,m in enumerate(MODELS):
    setattr(R45Quantitative,"test_model_"+str(i).zfill(4)+"_"+m.name.replace("é","e"),make_case(m))
if __name__=="__main__":unittest.main()
