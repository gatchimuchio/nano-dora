from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_event_algebra import infer
from mmlu_pro_proof import find_proof,verify_proof

class EventAlgebraTests(unittest.TestCase):
    def test_joint_table(self):
        q="Given P(A)=0.4, P(B)=0.6, and P(A ∩ B)=0.2. Find P(A|B)."
        c=("1/5","1/3","2/3","4/5")
        result=infer(q,c)
        self.assertEqual(result[0],1)
        proof=find_proof(q,c)
        self.assertIsNotNone(proof)
        self.assertTrue(verify_proof(q,c,proof))
        self.assertIsNone(infer(q.replace("0.2","0.7"),c))
        self.assertIsNone(infer(q.replace(", and P(A ∩ B)=0.2",""),c))
        self.assertIsNone(infer(q,c+("0.333",)))
        self.assertEqual(infer(q.replace("P(A|B)","P(A ∪ B)"),c)[0],3)

    def test_binomial(self):
        q="Let X follow a binomial distribution." # insufficient
        self.assertIsNone(infer(q,("1/8","1/2")))
        q="X has a binomial distribution with n=3 and p=0.5. Find P(X>=2)."
        c=("1/8","3/8","1/2","7/8")
        self.assertEqual(infer(q,c)[0],2)
        self.assertIsNone(infer(q.replace("n=3","n=1"),c))
