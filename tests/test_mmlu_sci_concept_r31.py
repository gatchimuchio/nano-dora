# SPDX-License-Identifier: Apache-2.0
"""Independent environmental, geological, materials and chemical graph checks."""
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_ecological_population_concepts import G as ecology
from mmlu_geological_mineral_concepts import G as geology
from mmlu_materials_mechanical_concepts import G as materials
from mmlu_organic_analytical_concepts import G as chemistry
GRAPHS=(ecology,geology,materials,chemistry)
class ScienceConceptR31(unittest.TestCase):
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
    def test_independent_natural_language(self):
        cases=(
            (ecology,"Which population structure is characterized by spatially separated populations in habitat patches, dispersal among patches with local extinction and recolonization?",("sink population","metapopulation","source population"),1),
            (ecology,"Which biodiversity measure describes species turnover among habitats?",("alpha diversity","beta diversity","gamma diversity"),1),
            (ecology,"Which reproductive strategy describes repeated breeding throughout life?",("semelparity","iteroparity","type ii survivorship"),1),
            (geology,"A rock displays fine crystals due to rapid cooling as lava cools at surface. Which concept is described?",("intrusive igneous rock","extrusive igneous rock","nonconformity"),1),
            (geology,"Which fault type is characterized by compressional stress where the hanging wall rises relative to footwall?",("normal fault","reverse fault","strike-slip fault"),1),
            (geology,"Which mineral property describes the color of powder on a streak plate?",("hardness","luster","streak"),2),
            (materials,"Which mechanical property is characterized by energy absorption to fracture and the area under the entire tensile curve?",("resilience","toughness","ductility"),1),
            (materials,"Which crystal defect describes a line defect with an extra half-plane of atoms and a perpendicular Burgers vector?",("edge dislocation","screw dislocation","vacancy"),0),
            (materials,"Which strengthening mechanism is characterized by lattice distortion of solute atoms that hinders dislocations?",("work hardening","solid solution strengthening","recrystallization"),1),
            (chemistry,"Which analytical method describes a gaseous mobile phase with a stationary phase and volatile compounds?",("liquid chromatography","gc","nmr"),1),
            (chemistry,"Which stereoisomer is characterized by non-superimposable mirror images?",("enantiomer","diastereomer","conformer"),0),
            (chemistry,"Which substitution mechanism describes single step backside attack and inversion of configuration?",("sn1","sn2","e1"),1),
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
    def test_relations_and_rejection(self):
        for g,q,ch,i in (
            (ecology,"What is the direction of top-down control?",("higher to lower trophic levels","lower to higher trophic levels"),0),
            (geology,"Which mineral contains silicon dioxide?",("quartz","gypsum","magnetite"),0),
            (materials,"Which crystal defect has burgers vector perpendicular to line?",("edge dislocation","screw dislocation","vacancy"),0),
            (chemistry,"What is the function of size exclusion chromatography?",("separate by charge","separate by molecular size","identify vibrational functional groups"),1),
        ):
            with self.subTest(q=q):
                self.assertEqual(g.infer(q,ch)[0],i)
        self.assertIsNone(materials.infer("Which crystal defect has no burgers vector?",["edge dislocation","vacancy"]))
        self.assertIsNone(chemistry.infer("Which mineral contains hydroxyl group?",["alcohol","phenol"]))
        self.assertIsNone(ecology.infer("Which biodiversity measure describes species diversity?",["alpha diversity","gamma diversity"]))
