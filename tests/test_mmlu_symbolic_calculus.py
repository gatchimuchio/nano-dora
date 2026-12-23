import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_symbolic_calculus import parse,derivative,infer,const
from mmlu_pro_proof import find_proof,verify_proof


class GeneralSymbolicTests(unittest.TestCase):
    def check(self,q,c,i):
        proof=infer(q,c)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],i)
        reverse=infer(q,c[::-1])
        self.assertIsNotNone(reverse)
        self.assertEqual(reverse[0],len(c)-1-i)
        self.assertEqual(reverse[1:],proof[1:])

    def test_exact_general_derivatives(self):
        self.check("Differentiate sin(x)*exp(x).",
                   ("sin(x)*exp(x)","cos(x)*exp(x)+sin(x)*exp(x)","cos(x)","exp(x)"),1)
        self.check("Find the derivative of (x^2+1)/(x-1) with respect to x.",
                   ("2x/(x-1)","(x^2-2x-1)/(x-1)^2","(x^2+1)/(x-1)^2","x^2"),1)
        self.check("Find the derivative of sqrt(x).",
                   ("sqrt(x)","2sqrt(x)","1/(2sqrt(x))","1/x"),2)
        self.check("Find d/dx (cos(x)^2+sin(x)^2).",("1","2","0","sin(x)"),2)
        self.check("Given f(t)=exp(3t), find f'(t).",("exp(3t)","3exp(3t)","3t","0"),1)

    def test_general_antiderivative_verification(self):
        self.check("Integrate cos(3x) dx.",
                   ("sin(3x)/3+C","3sin(3x)+C","cos(3x)/3+C","sin(x)+C"),0)
        self.check("Find the indefinite integral of (2x)/(x^2+1) with respect to x.",
                   ("ln(x^2+1)+C","1/(x^2+1)+C","2ln(x^2+1)+C","x^2+1"),0)
        self.assertIsNone(infer("Integrate cos(3x) dx.",("sin(3x)/3+C","sin(3x)/3+7","cos(3x)")))

    def test_bounds_and_limits(self):
        self.check(r"Evaluate \int_{0}^{\pi} \sin(x) dx.",("0","1","2","-2"),2)
        self.check(r"Evaluate \int_{0}^{2} (x^2+1) dx.",("8/3","14/3","6","4"),1)
        self.check("Find the limit of (x^2-1)/(x-1) as x approaches 1.",("0","1","2","3"),2)
        self.assertIsNone(infer("Find the limit of 1/(x-1) as x approaches 1.",("0","1","2")))
        self.assertIsNone(infer("Evaluate x/x at x=0.",("0","1","2")))
        self.assertIsNone(infer(r"Evaluate \int_{-1}^{1} x/x dx.",("0","1","2")))

    def test_identity_and_scope(self):
        self.check("Which expression is equivalent to sin(x)^2+cos(x)^2?",("sin(x)","0","1","x"),2)
        self.check("Find the value of cos(x)+x^2 at x=0.",("0","1","2","3"),1)
        self.assertIsNone(infer("Which derivative is not correct? Differentiate exp(x).",("exp(x)","x","0")))
        self.assertIsNone(infer("Differentiate sin x^2.",("sin(x)","2sin(x)cos(x)","2x*cos(x^2)")))
        self.assertIsNone(infer("Differentiate 1/2x.",("1/2","-1/(2x^2)","0")))

    def test_exact_formula_invariant_and_sealed_specialist(self):
        self.assertTrue(derivative(parse("sin(x)^2+cos(x)^2"),"x").equal(const(0)))
        q="Differentiate sin(x)*exp(x)."
        c=("sin(x)*exp(x)","cos(x)*exp(x)+sin(x)*exp(x)","cos(x)","exp(x)")
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p.index,1)
        self.assertTrue(verify_proof(q,c,p))


if __name__=="__main__":
    unittest.main()
