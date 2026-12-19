import unittest
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.hle.proof import propose, verify

class HLEGraphCongruence(unittest.TestCase):
    def check(self,q,n):
        c=tuple(str(n+i) for i in (-2,-1,0,1,2))+("I don't know",)
        p=propose(q,c,(),"choice")
        self.assertIsNotNone(p,q)
        self.assertEqual(p.index,2)
        self.assertTrue(verify(q,c,(),"choice",p))
        self.assertEqual(propose(q,c[::-1],(),"choice").index,3)

    def test_walk_enumeration(self):
        g="Let G be a directed graph with vertices A, B and C and edges (A, B), (B, A), (B, C) and (C, C). "
        edges={("A","B"),("B","A"),("B","C"),("C","C")}
        for n in range(5):
            for a,b in product("ABC",repeat=2):
                count=sum(v[0]==a and v[-1]==b and all(e in edges for e in zip(v,v[1:]))
                          for v in product("ABC",repeat=n+1))
                self.check(g+f"How many walks of length {n} are there from {a} to {b}?",count)

    def test_congruence_count(self):
        for mod,a,b in product(range(1,11),(-3,0,4),(0,2,7)):
            count=sum((a*x-b)%mod==0 for x in range(mod))
            self.check(f"How many distinct solutions modulo {mod} are there to {a}x ≡ {b}?",count)

    def test_reject_unknown_graph_or_conflict(self):
        c=("0","1","2","3","4","I don't know")
        for q in (
            "Let G be a directed graph with vertices A and B and edges (A, C). How many walks of length 2 are there from A to B?",
            "Let G be a directed graph with vertices A and B and edges (A, B) and (A, B). How many walks of length 1 are there from A to B?",
            "How many distinct solutions modulo 6 are there to 2x ≡ 4 (mod 7)?",
        ):
            self.assertIsNone(propose(q,c,(),"choice"))
