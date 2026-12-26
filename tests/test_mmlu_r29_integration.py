# SPDX-License-Identifier: Apache-2.0
"""Verify the new capabilities through the unchanged specialist proof API."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from test_mmlu_natural_r29 import CASES
import test_mmlu_quant_extended_r29 as a
import test_mmlu_quant_extended_r30 as b
import test_mmlu_quant_extended_r31 as c

class R29Integration(unittest.TestCase):
    def check(self,q,choices,index):
        p=find_proof(q,choices)
        self.assertIsNotNone(p,q)
        self.assertEqual(p.index,index,(q,p))
        self.assertTrue(verify_proof(q,choices,p))
        self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
    def test_natural_examples(self):
        for _,q,choices,i in CASES:
            with self.subTest(q=q):self.check(q,choices,i)
    def test_quantitative_registry(self):
        selected={}
        def take(reader,q,correct,*wrong):
            selected.setdefault(reader,(q,(correct,*wrong)))
        for cls in (a.ExtendedQuantR29,b.ExtendedQuantR30,c.ExtendedQuantR31):
            obj=cls();obj.check=take
            for name in dir(obj):
                if name.startswith("test_"):getattr(obj,name)()
        self.assertEqual(len(selected),18)
        for reader,(q,choices) in selected.items():
            with self.subTest(module=reader.__module__,q=q):self.check(q,choices,0)
    def test_new_domain_knowledge(self):
        for q,c,i in (
          ("Which geographic concept describes an area organized around interactions with a central node?",("formal region","functional region","perceptual region"),1),
          ("Which legal concept refers to general practice of states accepted as law?",("treaty","customary international law","reservation"),1),
          ("Which linguistic concept refers to the smallest distinctive writing unit in a writing system?",("morpheme","phoneme","grapheme"),2),
          ("Which population structure is characterized by spatially separated populations in habitat patches, dispersal among patches with local extinction and recolonization?",("sink population","metapopulation","source population"),1),
          ("Which mechanical property is characterized by energy absorption to fracture and the area under the entire tensile curve?",("resilience","toughness","ductility"),1),
          ("Which analytical method describes a gaseous mobile phase with a stationary phase and volatile compounds?",("liquid chromatography","gc","nmr"),1),
          ("Which mineral contains silicon dioxide?",("quartz","gypsum","magnetite"),0),
        ):
            with self.subTest(q=q):self.check(q,c,i)
