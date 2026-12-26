# SPDX-License-Identifier: Apache-2.0
"""Concept graph r29 structural and independent semantic tests."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_earth_environment_concepts import G as earth
from mmlu_economic_financial_concepts import G as economics
from mmlu_population_health_concepts import G as health
from mmlu_measurement_methods_concepts import G as measurement

class ConceptGraphR29(unittest.TestCase):
    def test_new_domains(self):
        rows=(
          (earth,"Which phenomenon is illustrated by moist air forced upward over a mountain where it cools?",["rain shadow","orographic precipitation","adiabatic cooling"],1),
          (earth,"What is the function of a watershed?",["store and transmit groundwater","collect drainage to common outlet","move water into soil"],1),
          (earth,"Which process is characterized by nutrient enrichment causing an algal bloom and oxygen depletion?",["eutrophication","transpiration","infiltration"],0),
          (earth,"Which concept is a subtype of plate boundary?",["transform boundary","primary seismic waves","subduction"],0),
          (economics,"Which concept refers to a good that is non-rival and non-excludable?",["club good","private good","public good"],2),
          (economics,"A lender faces hidden information before contract signing, leading to higher risk participants. Which mechanism is illustrated?",["moral hazard","adverse selection","screening"],1),
          (economics,"What is the purpose of an automatic stabilizer?",["measure forgone alternative","moderate cyclical fluctuations","decrease aggregate demand"],1),
          (economics,"Which economic concept best describes inflation rate falls while prices still rise?",["deflation","disinflation","cost-push inflation"],1),
          (health,"What is the function of tertiary prevention?",["detect early disease","prevent initial disease","reduce existing disease effects"],2),
          (health,"Which concept is defined as cases above expected levels in a particular region over a defined time?",["endemic","epidemic","sporadic occurrence"],1),
          (measurement,"Which method is defined as the same instrument administered twice to the same participants, with correlation between the scores?",["inter-rater reliability","test-retest reliability","internal consistency"],1),
          (measurement,"What is the function of discriminant validity?",["confirm theoretically related measures","distinguish unrelated measures","match current criterion"],1),
          (measurement,"Which concept best describes the probability of rejecting a false null hypothesis?",["p-value","statistical power","type I error"],1),
        )
        for g,q,choices,i in rows:
            with self.subTest(q=q):
                p=g.infer(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                self.assertEqual(g.infer(q,choices[::-1])[0],len(choices)-1-i)
    def test_all_declared_conditions(self):
        for g in (earth,economics,health,measurement):
            for c in g.items:
                for k in (0,-1):
                    text="; ".join(group[k] for group in c.criteria)
                    with self.subTest(concept=c.name,alternative=k):
                        self.assertEqual(g.infer("Which concept best describes "+text+"?",[c.name,"unrelated answer"])[0],0)
                        self.assertEqual(g.infer("What is "+c.name+"?",["unrelated answer",text])[0],1)
    def test_graph_edges(self):
        count=0
        for g in (earth,economics,health,measurement):
            for c in g.items:
                for rel,value in c.relations:
                    q=f"What is the {rel} of {c.name}?"
                    self.assertEqual(g.infer(q,[value,"unrelated answer"])[0],0)
                    count+=1
        self.assertGreater(count,130)
    def test_rejections(self):
        self.assertIsNone(economics.infer("Which concept describes high prices?",["monopoly","oligopoly"]))
        self.assertIsNone(health.infer("Which health concept best describes existing cases that were not in the population?",["incidence","prevalence"]))
        self.assertIsNone(earth.infer("Which is not a subtype of plate boundary?",["watershed","divergent boundary"]))
        self.assertIsNone(measurement.infer("Which concept refers to a measure?",["reliability","validity"]))
if __name__=="__main__":unittest.main()
