import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_monochromatic import infer
class Monochromatic(unittest.TestCase):
    def test_small(self):
        q='Coloring the edges of a complete graph with 5 vertices in 2 colors, how many triangles of the same color are there at least?'
        self.assertEqual(infer(q,('1','0','3'))[0],1)
        self.assertIsNone(infer(q.replace('5 vertices','7 vertices'),('1','0','3')))
        self.assertIsNone(infer(q.replace('2 colors','3 colors'),('1','0','3')))
