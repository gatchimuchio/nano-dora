# SPDX-License-Identifier: Apache-2.0
"""Independent nutrition, abstract pharmacology, controls and astronomy checks."""
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_nutrition_digestive_concepts import G as nutrition
from mmlu_pharmacological_principles import G as pharmacology
from mmlu_control_instrumentation_concepts import G as controls
from mmlu_astronomical_cosmology_concepts import G as astronomy
GRAPHS=(nutrition,pharmacology,controls,astronomy)
class ScienceConceptR32(unittest.TestCase):
    def test_definition_structures(self):
        n=0
        for g in GRAPHS:
            for c in g.items:
                for index in (0,-1):
                    desc="; ".join(group[index] for group in c.criteria)
                    with self.subTest(domain=g.domain,concept=c.name,index=index):
                        p=g.infer("Which concept best describes "+desc+"?",["unrelated alternative",c.name])
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        self.assertEqual(g.infer("What is "+c.name+"?",[desc,"unrelated alternative"])[0],0)
                        n+=2
        self.assertGreater(n,600)
    def test_independent_prose_and_relations(self):
        cases=(
            (nutrition,"Which digestive enzyme is characterized by hydrolyzes lactose, glucose and galactose, and brush border?",("sucrase","lactase","trypsin"),1),
            (nutrition,"Which gastrointestinal hormone is produced by gastric g cells?",("secretin","gastrin","cck"),1),
            (nutrition,"Which digestive enzyme is located in small intestine and uses triglycerides?",("pancreatic amylase","pancreatic lipase","pepsin"),1),
            (pharmacology,"Which pharmacokinetic parameter describes fraction of administered dose that reaches systemic circulation as unchanged drug?",("clearance","bioavailability","efficacy"),1),
            (pharmacology,"Which receptor ligand is characterized by activates receptor, submaximal response even at full occupancy?",("full agonist","partial agonist","inverse agonist"),1),
            (pharmacology,"What is the effect of enzyme induction?",("increased metabolic capacity","decreased receptor number","reduced receptor signaling"),0),
            (controls,"Which temperature sensor is characterized by two dissimilar conductors, temperature difference, and thermoelectric voltage?",("rtd","thermocouple","thermistor"),1),
            (controls,"Which power conversion device uses ac and produces dc?",("rectifier","inverter","dc-dc converter"),0),
            (controls,"Which controller is characterized by rate of change of error, anticipatory response and damping?",("integral controller","derivative controller","proportional controller"),1),
            (astronomy,"Which stellar remnant is characterized by electron degeneracy pressure, small dense remnant from a low or intermediate mass star?",("black hole","white dwarf","neutron star"),1),
            (astronomy,"Which distance method describes apparent shift of nearby star due to earth orbital motion relative to distant stars?",("parsec","stellar parallax","radial velocity method"),1),
            (astronomy,"What is the cause of cosmological redshift?",("expansion of space","stellar wind","planetary rotation"),0),
        )
        for g,q,ch,i in cases:
            with self.subTest(q=q):
                p=g.infer(q,ch)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                r=g.infer(q,ch[::-1])
                self.assertEqual(r[0],len(ch)-1-i)
                self.assertEqual(r[1:],p[1:])
                self.assertIsNone(g.infer(q,ch+(ch[i],)))
    def test_rejection(self):
        self.assertIsNone(nutrition.infer("Which vitamin is secreted by pancreatic cells?",["niacin","vitamin a"]))
        self.assertIsNone(pharmacology.infer("Which medicine should the patient take?",["more medication","less medication"]))
        self.assertIsNone(controls.infer("Which sensor uses temperature and produces photocurrent?",["photodiode","thermistor"]))
        self.assertIsNone(astronomy.infer("Which stellar remnant is NOT a compact remnant?",["white dwarf","neutron star"]))
