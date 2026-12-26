# SPDX-License-Identifier: Apache-2.0
"""Independent textbook domain, typed edge and conjunction testing."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_sci_concept import C,ScienceGraph
from mmlu_anatomy_structures import G as anatomy
from mmlu_cardiorespiratory_physiology import G as cardiovascular
from mmlu_endocrine_renal_physiology import G as renal
from mmlu_neural_sensory_systems import G as neural
GRAPHS=(anatomy,cardiovascular,renal,neural)
class ScienceConceptR29(unittest.TestCase):
    def test_concept_declarations(self):
        # Structural coverage of definitions and synonym paths, independent of test data.
        n=0
        for g in GRAPHS:
            for c in g.items:
                for index in (0,-1):
                    description="; ".join(group[index] for group in c.criteria)
                    with self.subTest(domain=g.domain,concept=c.name,index=index):
                        p=g.infer("Which concept best describes "+description+"?",["unrelated alternative",c.name])
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        p=g.infer("What is "+c.name+"?",[description,"unrelated alternatives"])
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],0)
                        n+=2
        self.assertGreater(n,600)
    def test_typed_relations(self):
        cases=(
            (anatomy,"Which structure is located in lungs?",("ureter","alveolus","villus"),1),
            (anatomy,"What is the innervation of diaphragm?",("vagus nerve","phrenic nerve","sciatic nerve"),1),
            (anatomy,"Which structure is located in small intestine and has the function of increase absorptive surface?",("villus","osteocyte","thymus"),0),
            (cardiovascular,"Which blood vessel is located in the lungs?",("aorta","arteriole","pulmonary vein"),None),
            (cardiovascular,"What does type ii pneumocyte secrete?",("pulmonary surfactant","carbon dioxide","insulin"),0),
            (cardiovascular,"What is the origin of pulmonary artery?",("left ventricle","right ventricle","left atrium"),1),
            (renal,"Which hormone is secreted by pancreatic alpha cells?",("glucagon","insulin","thyroxine"),0),
            (renal,"Which hormone is produced by anterior pituitary and targets thyroid gland?",("growth hormone","thyroid stimulating hormone","prolactin"),1),
            (renal,"Which hormone is produced by anterior pituitary and targets adrenal cortex?",("adrenocorticotropic hormone","melatonin","cortisol"),0),
            (renal,"What is the cause of cushing syndrome?",("excess cortisol","cortisol deficiency","low blood pressure"),0),
            (neural,"Where is primary motor cortex located?",("precentral gyrus","postcentral gyrus","cochlea"),0),
            (neural,"Which cell is located in central nervous system and has the function of myelinate central axons?",("schwann cell","oligodendrocyte","astrocyte"),1),
            (neural,"Which photoreceptor is responsible for color vision?",("rod","cone","astrocyte"),1),
        )
        for g,q,choices,index in cases:
            with self.subTest(q=q):
                p=g.infer(q,choices)
                if index is None:
                    self.assertIsNone(p)
                    continue
                self.assertIsNotNone(p)
                self.assertEqual(p[0],index)
                rv=g.infer(q,choices[::-1])
                self.assertEqual(rv[0],len(choices)-1-index)
                self.assertEqual(rv[1:],p[1:])
                self.assertIsNone(g.infer(q,choices+(choices[index],)))
    def test_independent_prose(self):
        cases=(
            (anatomy,"A cell has a multinucleated cell morphology and resorbs bone. Which cell is being described?",("osteocyte","osteoblast","osteoclast"),2),
            (cardiovascular,"Which principle best describes increased preload with myocardial stretch and greater stroke volume?",("frank-starling mechanism","baroreceptor reflex","diastole"),0),
            (renal,"Which hormone is defined as one from pancreatic beta cells that promotes glucose uptake and decreases blood glucose?",("aldosterone","insulin","glucagon"),1),
            (neural,"A glial cell produces myelin in the peripheral nervous system for one axon segment. Which cell is described?",("oligodendrocyte","astrocyte","schwann cell"),2),
        )
        for g,q,choices,index in cases:
            with self.subTest(q=q):
                p=g.infer(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],index)
                self.assertEqual(g.infer(q,choices[::-1])[0],2-index)
                self.assertIsNone(g.infer(q,choices+(choices[index],)))
    def test_boundaries_and_overlap(self):
        self.assertIsNone(renal.infer("Which hormone is secreted by anterior pituitary?",["cortisol","thyroxine"]))
        self.assertIsNone(renal.infer("Which hormone is produced by anterior pituitary and targets kidneys?",["fsh","thyroid stimulating hormone"]))
        self.assertIsNone(renal.infer("Which hormone is not produced by anterior pituitary?",["fsh","cortisol"]))
        self.assertIsNone(neural.infer("Which cell produces myelin?",["schwann cell","oligodendrocyte"]))
        arbitrary=ScienceGraph("synthetic",(
            C("alpha","","kind","red leaf;leaf","location=zone"),
            C("beta","","kind","yellow stem;blue leaf","location=zone"),
        ))
        self.assertIsNone(arbitrary.infer("Which concept describes a red leaf?",["alpha","beta"]))
        self.assertEqual(arbitrary.infer("Which concept describes a red leaf and a leaf?",["alpha","beta"])[0],0)
        self.assertIsNone(arbitrary.infer("Which concept is located in zone?",["alpha","beta"]))
