import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/mmlu-pro"))
from mmlu_concept_relations import infer
class ConceptsTest(unittest.TestCase):
    def test_property(self):
        q="Which measurement scale has a true zero point?"
        c=("Nominal","Ordinal","Interval","Ratio")
        p=infer(q,c)
        self.assertEqual(p[0],3)
        self.assertEqual(infer(q,c[::-1])[0],0)
        self.assertIsNone(infer(q,("Unknown",*c)))
    def test_thermo(self):
        q="Which process occurs at constant temperature?"
        c=("Isobaric","Isothermal","Isochoric","Isentropic")
        self.assertEqual(infer(q,c)[0],1)
        self.assertEqual(infer(q.replace("temperature","volume"),c)[0],2)
        self.assertIsNone(infer(q.replace("temperature","energy"),c))
