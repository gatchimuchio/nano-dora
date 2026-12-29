# SPDX-License-Identifier: Apache-2.0
"""R39 cross-domain proof integration and independent relation model oracle."""
from itertools import product
from pathlib import Path
import unittest
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_r39x_relation_worlds import infer,worlds
from mmlu_r39x_science import infer as science

T="Partial relation model: domain={a,b,c}; relation=r; required={a->b,b->c}; forbidden={}; axioms={transitive,irreflexive}. "
S="Partial relation model: domain={a,b}; relation=r; required={a->b}; forbidden={}; axioms={}. "
CASES=(
(T+"Which statement must be true?",("r(a,c)","r(c,a)","r(a,a)")),
(T+"Which statement must be false?",("r(a,a)","r(a,c)","r(b,c)")),
(T+"Which statement could be true?",("r(a,c)","r(c,b)","r(c,c)")),
(T+"Which statement could be false?",("r(c,a)","r(a,c)","r(b,c)")),
(T+"Which statement must be true?",("a reaches c through r","c reaches a through r","r is reflexive")),
(T+"Which statement must be true?",("a has exactly 2 successors under r","c has at least 1 successor under r","b has exactly 2 predecessors in r")),
(T+"Which statement must be true?",("r is asymmetric","r is symmetric","r is reflexive")),
(T+"Which statement must be true?",("some element has a successor in r","every element has a successor in r","no element has a successor in r")),
(T+"Which statement must be true?",("r has at least 3 ordered pairs","r has at most 2 ordered pairs","r has exactly 4 pairs")),
(T+"What is the exact number of ordered pairs in r?",("3","4","2")),
(S+"What is the minimum possible number of pairs in r?",("1","0","4")),
(S+"What is the maximum possible number of pairs in r?",("4","1","2")),
(S+"Which statement must be true?",("r(a,b)","r(b,a)","r(a,a)")),
(S+"Which statement could be true?",("r(b,a)","not r(a,b)","r has exactly 0 pairs")),
)
NEG=(
(S+"What is the exact number of pairs in r?",("1","2","3")),
(S+"Which statement must be true?",("r(b,a)","not r(b,a)")),
(S+"Which statement could be true?",("r(b,a)","not r(b,a)")),
(T.replace("forbidden={}","forbidden={a->c}")+"Which statement must be true?",("r(a,c)","not r(a,c)")),
(T.replace("irreflexive","reflexive,irreflexive")+"Which statement must be true?",("r(a,c)","not r(a,c)")),
(T+"Which statement must be true?",("r(a,c)","r(f,c)")),
(T.replace("axioms={transitive,irreflexive}","axioms={mystery}")+"Which statement must be true?",("r(a,c)","not r(a,c)")),
)
SCIENCE=(
("Buckingham pi analysis: rho is density; v is speed; L is length; F is force. How many independent dimensionless groups can be formed?",("1","2","3")),
("Dimensional system: F is force; a is acceleration; x and y have unknown dimensions; F=x*y; y=a. What are the dimensions of x?",("mass","length","time")),
("Compare two states under ideal dilute solution freezing point depression: A: Kf=2 K kg/mol, m=0.5 mol/kg, i=2; B: Kf=2 K kg/mol, m=1 mol/kg, i=2. Find the ratio of freezing point depression in B to A.",("2","3","4")),
)
class PartialRelationWorlds(unittest.TestCase):
    def test_original_and_reverse(self):
        for q,c in CASES:
            with self.subTest(q=q):
                self.assertEqual(infer(q,c)[0],0)
                self.assertEqual(infer(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(infer(q,(*c,c[0])))
        for q,c in NEG:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
    def test_independent_exhaustive_oracle(self):
        ns=("a","b","c")
        idx={(a,b):3*i+j for i,a in enumerate(ns) for j,b in enumerate(ns)}
        def oracle(bits,axioms):
            for i,j in product(range(3),repeat=2):
                if i==j and "reflexive" in axioms and not bits[3*i+j]:return False
                if i==j and "irreflexive" in axioms and bits[3*i+j]:return False
                if "symmetric" in axioms and bits[3*i+j]!=bits[3*j+i]:return False
                if "antisymmetric" in axioms and i!=j and bits[3*i+j] and bits[3*j+i]:return False
                if "transitive" in axioms:
                    for k in range(3):
                        if bits[3*i+j] and bits[3*j+k] and not bits[3*i+k]:return False
            return True
        for ax in ((),("reflexive",),("symmetric",),("transitive",),("transitive","irreflexive"),("reflexive","antisymmetric","transitive"),("symmetric","irreflexive")):
            for pos,neg in ((frozenset(),frozenset()),(frozenset({("a","b")}),frozenset({("a","a")})),(frozenset({("a","b"),("b","c")}),frozenset({("c","a")}))):
                expected=set()
                for bits in product((False,True),repeat=9):
                    if any(not bits[idx[x]] for x in pos) or any(bits[idx[x]] for x in neg) or not oracle(bits,ax):continue
                    expected.add(frozenset(x for x,j in idx.items() if bits[j]))
                self.assertEqual({frozenset(e) for e in worlds(ns,pos,neg,ax)},expected)
    def test_mmlu_proof_and_specialist(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for q,c in (CASES[0],CASES[10],SCIENCE[0],SCIENCE[1],SCIENCE[2]):
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,0)
                self.assertTrue(p.rule.startswith("r29_") or p.rule.startswith("r39_"),p.rule)
                self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_scientific_public_api(self):
        from nanodora import 判断
        for q,c in SCIENCE:
            with self.subTest(q=q):
                p=判断({"問い":q,"候補":list(c)},科学モジュール=True)
                self.assertEqual(p["状態"],"COMMIT")
                self.assertEqual(p["採用"]["本文"],c[0])
                self.assertTrue(p["科学計算根拠"]["law"].startswith("r29_"))
if __name__=="__main__":unittest.main()
