# SPDX-License-Identifier: Apache-2.0
"""Deterministic independent property checks over synthetic finite structures."""
import sys,unittest,random,itertools
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_r37n_argument_support import extensions
from mmlu_r37n_datalog_support import closure
from mmlu_r37n_concept_support import extent,intent,closure as closed
from mmlu_r37n_evidence_support import bel,pl,pignistic,combination,norm_comb
from mmlu_r37n_factorial_support import contrast
from mmlu_r37n_petri_support import graph
def subsets(ns):
    return [frozenset(s) for k in range(len(ns)+1) for s in itertools.combinations(ns,k)]
class R37Properties(unittest.TestCase):
    def test_argumentation_reference(self):
        rng=random.Random(3701);ns=frozenset(("a","b","c","d","e"));allsets=subsets(sorted(ns))
        for _ in range(50):
            es=frozenset((a,b) for a in sorted(ns) for b in sorted(ns) if rng.randrange(5)==0)
            out=extensions(ns,es)
            cf={s for s in allsets if all(not(a in s and b in s) for a,b in es)}
            admissible={s for s in cf if all(any((z,x) in es for z in s) for x,y in es if y in s)}
            stable={s for s in cf if all(any((x,y) in es for x in s) for y in ns-s)}
            self.assertEqual(out["conflict-free"],cf);self.assertEqual(out["admissible"],admissible);self.assertEqual(out["stable"],stable)
            self.assertEqual(out["preferred"],{s for s in admissible if not any(s<t for t in admissible)})
            self.assertEqual(len(out["grounded"]),1)
    def test_datalog_transitive_reference(self):
        rng=random.Random(3702);ns=tuple("abcd")
        rs=((("path",("?x","?y")),(("edge",("?x","?y")),)),(("path",("?x","?z")),(("path",("?x","?y")),("edge",("?y","?z")))))
        for _ in range(50):
            es={(a,b) for a in ns for b in ns if rng.randrange(4)==0}
            fs=tuple(("edge",x) for x in sorted(es));got,_=closure(fs,rs)
            ref=set(es)
            for k in ns:
                ref|={(i,j) for i in ns for j in ns if (i,k) in ref and (k,j) in ref}
            self.assertEqual({t for p,t in got if p=="path"},ref)
    def test_galois_connection(self):
        rng=random.Random(3703);os=tuple("abcd");ats=frozenset(("p","q","r"));ss=subsets(sorted(ats));oo=subsets(os)
        for _ in range(35):
            rows={o:frozenset(a for a in sorted(ats) if rng.randrange(2)) for o in os}
            for s in ss:
                x=closed(s,rows,ats)
                self.assertTrue(s<=x);self.assertEqual(closed(x,rows,ats),x)
                for o in oo:self.assertEqual(o<=extent(s,rows,ats),s<=intent(o,rows,ats))
    def test_belief_complement_and_mass(self):
        rng=random.Random(3704);fr=frozenset(("a","b","c"));ss=subsets(sorted(fr));nz=ss[1:]
        for _ in range(40):
            def make():
                weights=[rng.randrange(1,6) for _ in nz];n=sum(weights)
                return {s:F(v,n) for s,v in zip(nz,weights)}
            a,b=make(),make();combined=norm_comb(combination(a,b))
            self.assertEqual(sum(combined.values()),1)
            for d in (a,b,combined):
                self.assertEqual(sum(pignistic(d,x) for x in fr),1)
                for s in ss:
                    self.assertEqual(pl(d,s),1-bel(d,fr-s));self.assertLessEqual(bel(d,s),pl(d,s))
    def test_factorial_sign_reference(self):
        rng=random.Random(3705);fs=("a","b","c");keys=tuple(itertools.product(("-","+"),repeat=3))
        for _ in range(40):
            cells={k:F(rng.randrange(-10,11)) for k in keys}
            for j,x in enumerate(fs):
                plus=sum(cells[k] for k in keys if k[j]=="+");minus=sum(cells[k] for k in keys if k[j]=="-")
                self.assertEqual(contrast(fs,cells,x),plus-minus)
    def test_petri_token_count(self):
        for cap in range(1,10):
            for num in range(cap+1):
                ts=(("go",((1,0),(0,1))),("back",((0,1),(1,0))))
                reached,adj=graph((cap,cap),(num,0),ts)
                self.assertEqual(set(reached),{(num-i,i) for i in range(num+1)})
                self.assertTrue(all(reached[x]==x[1] for x in reached))
if __name__=="__main__":unittest.main()
