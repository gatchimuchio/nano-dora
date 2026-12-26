import itertools
import random
import unittest
from nanodora import 判断, 支援設定, 文書参照供給器
from nanodora import classical_logic_memory as cl
from minidora.参照 import 参照記録

CASES=[
("If Relay A is active, then Relay B is ready. Relay B is not ready. Which conclusion follows?",["Relay A is not active","Relay A is active","Relay B is ready"],0),
("Relay A is active only if Relay B is ready. Relay B is not ready. Which statement must be true?",["Relay A is active","Relay A is not active"],1),
("Relay A is active if and only if Relay B is ready. Relay A is not active. Which conclusion follows?",["Relay B is ready","Relay B is not ready"],1),
("Either Relay A is active or Relay B is ready, but not both. Relay A is active. Which statement must be true?",["Relay B is ready","Relay B is not ready"],1),
("Relay A is active or Relay B is ready. Relay A is not active. Which conclusion follows?",["Relay B is ready","Relay A is active"],0),
("If Relay A is active and Relay B is ready, then Relay C is connected. Relay A is active. Relay C is not connected. Which conclusion follows?",["Relay B is ready","Relay B is not ready"],1),
("Relay A is active unless Relay B is ready. Relay A is not active. Which conclusion follows?",["Relay B is ready","Relay B is not ready"],0),
("If (Relay A is active or Relay B is ready), then Relay C is connected. Relay C is not connected. Which conclusion follows?",["Relay A is not active and Relay B is not ready","Relay A is active","Relay C is connected"],0),
("Not both Relay A is active and Relay B is ready. Relay B is ready. Which conclusion follows?",["Relay A is active","Relay A is not active"],1),
]
def brute(f,assignment):
    if f.op=="atom":return assignment[f.args[0]]
    xs=[brute(x,assignment) for x in f.args]
    return {"not":lambda:not xs[0],"and":lambda:all(xs),"or":lambda:any(xs),
            "implies":lambda:not xs[0] or xs[1],"iff":lambda:xs[0]==xs[1],
            "xor":lambda:xs[0]!=xs[1]}[f.op]()

class ClassicalLogic(unittest.TestCase):
    def test_proofs_and_permutation(self):
        for q,c,i in CASES:
            with self.subTest(q=q):
                r=cl.request(q,c);p=cl.select(r)
                self.assertEqual(p[0],i)
                self.assertEqual(cl.select(cl.request(q,c[::-1]))[0],len(c)-1-i)
                self.assertTrue(p[1])
                out=判断({"問い":q,"候補":c},支援=支援設定())
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],c[i])
    def test_reject(self):
        fixtures=[
          ("Relay A is active. Relay A is not active. Which conclusion follows?",["Relay B is ready","Relay B is not ready"]),
          ("If Relay A is active, then Relay B is ready. Relay B is ready. Which conclusion follows?",["Relay A is active","Relay A is not active"]),
          ("Relay A is active and Relay B is ready or Relay C is open. Which statement must be true?",["Relay A is active","Relay B is ready"]),
          ("Relay A is active. Relay B is ready. Which statement must be true?",["Relay A is active","Relay B is ready"]),
          ("Relay A is active unless Relay B is ready. Relay A is active. Which statement must be true?",["Relay B is ready","Relay B is not ready"]),
        ]
        for q,c in fixtures:self.assertIsNone(cl.select(cl.request(q,c)),q)
    def test_sat_vs_exhaustive(self):
        rng=random.Random(772)
        atoms=[cl.expression(f"Relay {i} is active") for i in range(4)]
        def gen(d):
            if not d or rng.random()<0.35:return rng.choice(atoms)
            op=rng.choice(("not","and","or","implies","iff","xor"))
            return cl.Formula(op,tuple(gen(d-1) for _ in range(1 if op=="not" else 2)))
        assignments=[dict(zip((a.args[0] for a in atoms),v)) for v in itertools.product((False,True),repeat=4)]
        for _ in range(250):
            fs=tuple(gen(4) for _ in range(4))
            self.assertEqual(cl.satisfiable(fs),any(all(brute(f,a) for f in fs) for a in assignments))
    def test_separate_sources(self):
        rs=[参照記録("r1","independent premises","Relay A is active only if Relay B is ready.","fixture","test"),
            参照記録("r2","independent premises","Relay B is not ready.","fixture","test")]
        q={"問い":"Which conclusion follows?","候補":["Relay A is active","Relay A is not active"]}
        out=判断(q,支援=支援設定(文書参照供給器(rs)))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],q["候補"][1])
