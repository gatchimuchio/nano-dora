# SPDX-License-Identifier: Apache-2.0
"""Synthetic end-to-end registry connections and strict proof consensus."""
from pathlib import Path
import sys,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_r46_registry as r46
import mmlu_r45_registry as r45
from mmlu_r46k_catalog import parse_new
from test_mmlu_r46_reasoning_ops import C,M
from test_scientific_natural_r36 import CASES,fmt
from nanodora import scientific_natural_r36 as sci

def proof(target,rule="synthetic"):
    def reader(q,c,*,numeric_only=False):
        if c.count(target)!=1:return None
        return c.index(target),rule,"derived",target
    return reader

class RegistryContracts(unittest.TestCase):
    def test_actual_readers(self):
        model=sci.LAWS[0];route=model.routes[0];vals=CASES[model.name]
        role=model.roles[route.target]
        body=model.domains[0]+" with "+", ".join(model.roles[i].names[0]+" is "+fmt(vals[i],model.roles[i]) for i in route.given)
        q=body+". Calculate "+role.names[0]+" in "+sci.D[role.dimension].si+"."
        c=(fmt(vals[route.target],role),fmt(vals[route.target]+(abs(vals[route.target]) or 1),role))
        k=parse_new()[0]
        cases=(
            ("A gross profit margin using net sales has gross profit 240, gross profit margin 0.3. What is the net sales?",("800","900")),
            ("Polynomial f(x)=3*x^2+2*x+1. What is the derivative of f?",("6*x+2","3*x+2")),
            ("The domain consists of a,b,c. Fact: binds(a,b,c). Rule: if binds(?x,?y,?z) then reach(?x,?z). Is reach(a,c)?",("yes","no")),
            (C+". What is the number of feasible assignments?",("3","2")),
            (M+". What is the probability of being in state b after 2 steps?",("3/4","1/2")),
            (q,c),
            ("What is the "+k.facts[0][0]+" of "+k.name+"?",(k.facts[0][1],"unrelated synthetic literal xyz")),
        )
        for q,c in cases:
            with self.subTest(q=q):
                p=r46.infer(q,c)
                self.assertIsNotNone(p,(q,c))
                self.assertEqual(p[0],0)
                self.assertEqual(r46.infer(q,c[::-1]),(1,*p[1:]))
    def test_prior_only_fallback(self):
        args=("synthetic",("A","B"))
        with patch.object(r45,"_READERS",()),patch.object(r46,"_READERS",(proof("B"),)):
            self.assertEqual(r45.infer(*args)[0],1)
        with patch.object(r45,"_READERS",(proof("A"),)),patch.object(r46,"_READERS",(proof("B"),)):
            self.assertEqual(r45.infer(*args)[0],0)
        with patch.object(r45,"_READERS",(proof("A"),proof("B"))),patch.object(r46,"_READERS",(proof("A"),)):
            self.assertIsNone(r45.infer(*args))
    def test_conflict_or_reverse_asymmetry(self):
        with patch.object(r46,"_READERS",(proof("A"),proof("B"))):
            self.assertIsNone(r46.infer("synthetic",("A","B")))
        def partial(q,c,*,numeric_only=False):
            return (0,"one-way","derived","A") if c[0]=="A" else None
        with patch.object(r46,"_READERS",(partial,proof("B"))):
            self.assertIsNone(r46.infer("synthetic",("A","B")))
    def test_prior_real_hook(self):
        q="Polynomial f(x)=3*x^2+2*x+1. What is the derivative of f?"
        c=("6*x+2","3*x+2")
        p=r45.infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[1],"r46_polynomial_derivative")
    def test_numeric_only(self):
        q="Polynomial f(x)=3*x^2+2*x+1. What is the derivative of f?"
        self.assertIsNone(r46.infer(q,("6*x+2","3*x+2"),numeric_only=True))
        q="Polynomial f(x)=3*x^2+2*x+1. What is the value of f at x=1?"
        self.assertEqual(r46.infer(q,("6","7"),numeric_only=True)[0],0)
if __name__=="__main__":unittest.main()
