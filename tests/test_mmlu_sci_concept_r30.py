# SPDX-License-Identifier: Apache-2.0
"""Independent molecular, immune and plant science graph checks."""
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_immunology_blood_concepts import G as immune
from mmlu_metabolic_biochemistry import G as metabolism
from mmlu_molecular_inheritance_concepts import G as genetics
from mmlu_plant_structure_physiology import G as plants
GRAPHS=(immune,metabolism,genetics,plants)
class ScienceConceptR30(unittest.TestCase):
    def test_definition_structures(self):
        n=0
        for g in GRAPHS:
            for c in g.items:
                for index in (0,-1):
                    desc="; ".join(group[index] for group in c.criteria)
                    with self.subTest(domain=g.domain,concept=c.name,index=index):
                        p=g.infer("Which concept best describes "+desc+"?",["different unrelated description",c.name])
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        self.assertEqual(g.infer("What is "+c.name+"?",[desc,"unrelated alternative"])[0],0)
                        n+=2
        self.assertGreater(n,600)
    def test_technical_natural_language(self):
        cases=(
            (immune,"Which immune mechanism describes a coating of pathogens with c3b that facilitates phagocytosis?",("opsonization","neutralization","clonal selection"),0),
            (immune,"Which antibody class is characterized by mucosal secretions, a secretory dimer, and breast milk?",("igg","iga","igm"),1),
            (immune,"Which cell is characterized by innate cytotoxic lymphocytes, missing self and kills abnormal cells?",("helper t cell","natural killer cell","b cell"),1),
            (metabolism,"Which metabolic pathway is defined as converting glucose to pyruvate in the cytosol with net ATP production?",("glycolysis","gluconeogenesis","urea cycle"),0),
            (metabolism,"Which metabolic enzyme uses succinate and produces fumarate?",("succinate dehydrogenase","hexokinase","glycogen synthase"),0),
            (metabolism,"What is the product of pyruvate dehydrogenase?",("citrate","acetyl-coa","glucose"),1),
            (genetics,"Which coding mutation describes a base substitution that introduces a premature stop codon leading to a truncated protein?",("missense mutation","silent mutation","nonsense mutation"),2),
            (genetics,"Which dna repair mechanism is characterized by a bulky dna lesion that distorts dna helix and removes segment of nucleotides?",("mismatch repair","nucleotide excision repair","base excision repair"),1),
            (genetics,"What is the effect of histone acetylation?",("decreased gene dosage","increased chromatin accessibility","increased dna substitution"),1),
            (plants,"Which plant hormone is characterized by water stress, closes stomata, and maintains dormancy?",("ethylene","cytokinin","aba"),2),
            (plants,"Which plant vascular tissue is responsible for transport water and minerals and has the function of transport water and minerals?",("phloem","xylem","spongy mesophyll"),1),
            (plants,"Which process occurs in thylakoid membrane and produces nadph?",("light-dependent reactions","calvin cycle","photorespiration"),0),
        )
        for g,q,choices,index in cases:
            with self.subTest(q=q):
                p=g.infer(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(index,p[0])
                rev=g.infer(q,choices[::-1])
                self.assertEqual(rev[0],len(choices)-index-1)
                self.assertEqual(rev[1:],p[1:])
                self.assertIsNone(g.infer(q,choices+(choices[index],)))
    def test_nonoverlap_and_wrong_type(self):
        self.assertIsNone(immune.infer("Which hormone is responsible for mucosal defense?",["iga","igg"]))
        self.assertIsNone(plants.infer("Which plant hormone is located in thylakoid membrane?",["light reactions","aba"]))
        self.assertIsNone(metabolism.infer("Which process uses succinate and produces glucose?",["succinate dehydrogenase","glycolysis"]))
        self.assertIsNone(genetics.infer("Which coding mutation is not a base substitution?",["silent mutation","missense mutation"]))
