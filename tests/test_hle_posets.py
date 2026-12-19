from itertools import permutations
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.hle.proof import propose,verify

class PosetsTest(unittest.TestCase):
    def test_topological_count(self):
        names="ABCDE"
        for edges in [[("A","B"),("A","C"),("B","D"),("C","D")],[("A","D"),("B","E"),("C","E")],[("A","B"),("B","C"),("C","D"),("D","E")]]:
            q="Let P be a partially ordered set on "+", ".join(names)+" with strict relations "+", ".join(a+"<"+b for a,b in edges)+". How many linear extensions does P have?"
            v=sum(all(p.index(a)<p.index(b) for a,b in edges) for p in permutations(names))
            c=tuple(str(v+i) for i in range(-2,3))+("I don't know",)
            p=propose(q,c,(),"choice")
            self.assertIsNotNone(p)
            self.assertEqual(c[p.index],str(v))
            self.assertTrue(verify(q,c,(),"choice",p))
    def test_cycle(self):
        q="Let P be a partially ordered set on A, B, C with strict relations A<B, B<A. How many linear extensions does P have?"
        self.assertIsNone(propose(q,("0","1","2","3","4","I don't know"),(),"choice"))
