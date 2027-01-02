# SPDX-License-Identifier: Apache-2.0
"""Synthetic integration contracts; no benchmark data."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_r45_registry as r45
import mmlu_r44_registry as r44
from test_mmlu_r45_quantitative import MODELS,question,options

def proof(target,rule="synthetic"):
    def reader(q,c,*,numeric_only=False):
        if c.count(target)!=1:
            return None
        return (c.index(target),rule,"derived",target)
    return reader

class RegistryContracts(unittest.TestCase):
    def test_real_quantitative_and_finite(self):
        model=MODELS[0]
        q,c=question(model),options(model)
        for query,choices in ((q,c),
             ("The undirected graph has vertices a, b, c, d. The complete weighted edge list is a-b:2, b-c:3, c-d:4. What is the minimum spanning tree weight?",("9","10"))):
            p=r45.infer(query,choices)
            self.assertIsNotNone(p)
            self.assertEqual(p[0],0)
            self.assertEqual(r45.infer(query,choices[::-1]),(len(choices)-1,*p[1:]))
    def test_real_scientific_and_knowledge(self):
        query=("A system of two point masses along a common axis with first mass is 2000 g, "
               "first coordinate is -100 cm, second mass is 1000 g, second coordinate is 100 cm. "
               "Calculate center of mass coordinate in cm.")
        from nanodora import scientific_natural_r35 as sci
        model=next(m for m in sci.MODELS if m.name=="center_mass_two_point_axis")
        query=query.replace("system of two point masses along a common axis",model.domains[0])
        for q,c in ((query,("-33.3333333333","33.3333333333")),
                    ("What is the atomic number of neon?",("10","11"))):
            p=r45.infer(q,c)
            self.assertIsNotNone(p,(q,c))
            self.assertEqual(p[0],0)
            self.assertEqual(r45.infer(q,c[::-1]),(1,*p[1:]))

    def test_reject_cross_reader_conflict(self):
        with patch.object(r45,"_READERS",(proof("A"),proof("B"))):
            self.assertIsNone(r45.infer("synthetic",("A","B")))
    def test_reject_one_direction(self):
        def partial(q,c,*,numeric_only=False):
            return (0,"one-direction","derived","A") if c[0]=="A" else None
        with patch.object(r45,"_READERS",(partial,proof("B"))):
            self.assertIsNone(r45.infer("synthetic",("A","B")))
    def test_prior_fallback_only_on_nonapplication(self):
        args=("synthetic",("A","B"))
        with patch.object(r44,"_READERS",()),patch.object(r45,"_READERS",(proof("B"),)):
            self.assertEqual(r44.infer(*args)[0],1)
        with patch.object(r44,"_READERS",(proof("A"),)),patch.object(r45,"_READERS",(proof("B"),)):
            self.assertEqual(r44.infer(*args)[0],0)
        with patch.object(r44,"_READERS",(proof("A"),proof("B"))),patch.object(r45,"_READERS",(proof("A"),)):
            self.assertIsNone(r44.infer(*args))

if __name__=="__main__":
    unittest.main()
