# SPDX-License-Identifier: Apache-2.0
"""Independent competition across all privately constructed synthetic fixtures."""
import unittest
import test_mmlu_r30q_first as a
import test_mmlu_r30q_second as b
import test_mmlu_r30q_third as c
import test_mmlu_r30q_fourth as d
import test_mmlu_r30q_natural as e

READERS=(a.project,a.tax,a.inventory,a.force,a.transport,a.psycho,a.demography,a.sampling,
 b.flow,b.interp,b.rec,b.mem,b.code,b.grammar,b.index,b.cash,b.bond,
 c.heat,c.fluid,c.geo,c.chem,c.circuit,c.phys,c.meta,c.bayes, d.apo,d.quality,d.stress,d.ecology,d.item)

class QuantCross(unittest.TestCase):
    def test_all_synthetic_positive_cases(self):
        count=0;rules=set()
        def inspect(reader,q,val,*wrong):
            nonlocal count
            choices=(val,*wrong)
            found=[(f,p) for f in READERS if (p:=f(q,choices)) is not None]
            self.assertEqual(len(found),1,(q,found))
            self.assertEqual((found[0][0],found[0][1][0]),(reader,0),(q,found))
            rules.add(found[0][1][1]);count+=1
        for cls in (a.FirstQuantWave,b.SecondQuantWave,c.ThirdQuantWave,d.FourthQuantWave,e.NaturalQuant):
            obj=cls();obj.check=inspect
            for name in dir(obj):
                if name.startswith("test_"):getattr(obj,name)()
        self.assertEqual(count,171)
    def test_validity_boundaries(self):
        self.assertIsNone(a.project("A PERT activity has optimistic time of 7, most likely time of 6 and pessimistic time of 8. Find expected time",("7","6")))
        self.assertIsNone(b.flow("Directed capacity network with zero-based vertices: capacity matrix=[[0,-1],[0,0]]; source vertex=0;sink vertex=1. Find maximum flow",("0","1")))
        self.assertIsNone(c.bayes("Beta-binomial conjugate model for Bernoulli observations: prior alpha=1;prior beta=1;observed successes=5;observed trials=4. Find posterior mean",("1","0")))
        self.assertIsNone(c.phys("Idealized lung ventilation measurement: tidal volume=50 ml;dead space volume=100 ml;breathing rate=5 breaths/min. Find alveolar ventilation in milliliters per minute",("0","250")))
        self.assertIsNone(b.grammar("Context-free grammar with start symbol S and productions S -> A. Find FIRST set of S",("{a}","{}")))
        self.assertIsNone(c.chem("Arrhenius kinetics with temperature-independent pre-exponential factor: activation energy=10 J/mol;initial temperature=0 K;final temperature=600 K;initial rate constant=2. Find final rate constant",("0","2")))
        self.assertIsNone(a.tax("A small-tax incidence model has absolute elasticity of demand=1;elasticity of supply=2;elasticity of supply=3. Find share of tax borne by buyers",("2/3","3/4")))
if __name__=="__main__":unittest.main()
