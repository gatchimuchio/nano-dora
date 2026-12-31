import sys
from pathlib import Path
import unittest
from itertools import permutations,product
import random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r40_logic_natural import infer,statement,Types,complement,F,Claim

class NaturalLogicTests(unittest.TestCase):
    def check(self,q,choices,index):
        actual=infer(q,choices)
        self.assertIsNotNone(actual,(q,choices))
        self.assertEqual(actual[0],index)
        self.assertEqual(infer(q,choices[::-1])[0],len(choices)-index-1)

    def test_generalized_transitivity_and_existential(self):
        # Synthetic hypothetical classes, no externally sourced assessment.
        rows=(
          ("blue mosses","coated plants","coastal species","rare organisms"),
          ("small vendors","licensed merchants","registered firms","exporters"),
          ("ionic solids","crystalline substances","ordered materials","liquids"),
          ("buffer pools","cached pages","managed resources","network packets"),
          ("taxable goods","priced items","market products","free services"),
          ("welded joints","rigid assemblies","load paths","hinges"),
          ("red cells","circulating cells","blood components","neurons"),
          ("local archives","historical records","written sources","coins"),
          ("valid deeds","registered instruments","legal records","oral promises"),
          ("bounded sequences","real sequences","ordered lists","matrices"),
          ("printed posters","public notices","written displays","soundtracks"),
          ("valid arguments","formal arguments","deductive structures","emotions"),
          ("ideal mirrors","optical elements","reflecting surfaces","batteries"),
          ("coded responses","measured events","recorded observations","hypotheses"),
        )
        for a,b,c,d in rows:
            for variant in ("All","Every","Each"):
                q=f"{variant} {a} are {b}. All {b} are {c}. Which conclusion must be true?"
                options=[f"Some {a} are {c}",f"All {c} are {a}",f"All {a} are {c}",f"All {a} are {d}"]
                with self.subTest(q=q):self.check(q,options,2)
            q=f"Some {a} are {b}. All {b} are {c}. No {c} are {d}. Which statement must follow?"
            opts=[f"All {a} are {c}",f"Some {a} are {c}",f"Some {a} are {d}",f"No {a} are {d}"]
            for perm in permutations(range(4)):
                self.check(q,[opts[i] for i in perm],perm.index(1))
    def test_boolean_membership(self):
        self.check("Some samples are blue. All blue are both solid and dense. No dense are porous. Which conclusion follows?",
          ["Some samples are not porous","All samples are solid","Some samples are porous"],0)
        self.check("Some badges are red. All red are either flat or round but not both. All red are flat. Which statement must be true?",
          ["Some badges are round","Some badges are not round","All badges are flat"],1)
        self.check("Some vouchers are approved. Only verified records are approved. Which conclusion must follow?",
          ["Some vouchers are verified records","All vouchers are verified records","No vouchers are verified records"],0)
        self.check("Some flowers are shrubs. All flowers that are shrubs are woody. Which conclusion must be true?",
          ["All flowers are woody","Some flowers are woody","No shrubs are woody"],1)
        self.check("All flags are banners. Not every flag is blue. Which statement must follow?",
          ["Some banners are not blue","No banners are blue","All banners are flags"],0)
        self.check("There are some green widgets. No green widgets are defective. Which conclusion must be true?",
          ["Some green widgets are not defective","There are no defective widgets","All widgets are green widgets"],0)
    def test_possible_and_impossible(self):
        self.check("All seeds are dry. Some seeds are light. Which statement cannot be true?",
          ["Some seeds are not dry","All seeds are light","Some dry are seeds"],0)
        self.check("No blue objects are green objects. Some blue objects are smooth objects. Which statement could be true?",
          ["Some blue objects are green objects","All smooth objects are blue objects","No smooth objects are blue objects"],1)
        self.check("All discs are plates. Some discs are circular. Which statement must be false?",
          ["Some plates are circular","Some discs are not plates","All plates are discs"],1)
        self.check("Premises: All badges are marks; No marks are disks. Conclusion: No badges are disks. Is this argument valid?",
          ["invalid","valid"],1)
        self.check("Premises: All badges are marks; Some marks are disks. Conclusion: Some badges are disks. Is this argument valid?",
          ["invalid","valid"],0)
    def test_abstention(self):
        for q,ch in [
          ("All cats are pets. Which statement must follow?",["Some cats are pets","All pets are cats"]),
          ("All cats are pets. No cats are pets. Some cats are pets. Which conclusion must follow?",["No cats are pets","All cats are pets"]),
          ("All cats are pets. All pets are animals. Which conclusion must follow?",["All cats are animals","All cats are animals"]),
          ("All cats are pets. Unless it rains. Which conclusion must follow?",["All cats are pets","All pets are cats"]),
          ("All cats are pets. Which statement must follow?",["All cats are pets","An unparsed explanation"]),
          ("All cats and dogs are pets. Which conclusion must follow?",["All cats are pets","No dogs are pets"]),
        ]:self.assertIsNone(infer(q,ch),(q,ch))

    def test_independent_finite_population_oracle(self):
        # Independent set-of-individual-types enumerator. A population with
        # one representative of each occurring type is sufficient for monadic
        # quantified claims, so all 255 nonempty populations are exhaustive.
        names=("alpha","beta","gamma")
        worlds=tuple(dict(zip(names,x)) for x in product((False,True),repeat=3))
        populations=tuple(tuple(w for i,w in enumerate(worlds) if bits&(1<<i))
                          for bits in range(1,256))
        def eval_(f,w):
            if f.op=="atom":return w[f.args[0]]
            if f.op=="not":return not eval_(f.args[0],w)
            if f.op=="and":return all(eval_(x,w) for x in f.args)
            if f.op=="or":return any(eval_(x,w) for x in f.args)
            raise AssertionError(f.op)
        rng=random.Random(20261231)
        leaves=[F("atom",(n,)) for n in names]
        def expression(depth):
            if not depth or rng.randrange(3)==0:return rng.choice(leaves)
            op=rng.choice(("not","and","or"))
            return F(op,tuple(expression(depth-1) for _ in range(1 if op=="not" else 2)))
        for i in range(1000):
            claims=tuple(Claim(bool(rng.randrange(2)),expression(3)) for _ in range(rng.randrange(1,7)))
            expected=any(all((any if c.existential else all)(eval_(c.condition,w) for w in pop)
                             for c in claims) for pop in populations)
            self.assertEqual(Types(claims).possible(claims),expected,i)

    def test_existential_duality(self):
        c=statement("Some marked objects are blue")
        d=statement("No marked objects are blue")
        t=Types((c,d))
        self.assertFalse(t.possible((c,d)))
        self.assertTrue(t.possible((c,complement(d))))
        self.assertTrue(t.possible((d,complement(c))))

if __name__=="__main__":unittest.main()
