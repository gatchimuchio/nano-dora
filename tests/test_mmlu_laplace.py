import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_laplace import infer

class LaplaceProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"laplace_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_power(self):
        q="Find the Laplace transform of f(t) = t^3."
        c=("6/s^4","24/s^5","1/s")
        self.check(q,c,0,"power")
        self.check(q.replace("t^3","t^4"),c,1,"power")
        self.assertIsNone(infer(q,c+("12/(2s^4)",)))
    def test_trig(self):
        q="Find the Laplace transform of f(t) = sin kt, for t > 0, where k is a real constant."
        c=("k/(s^2+k^2)","s/(s^2+k^2)","k/(s^2-k^2)")
        self.check(q,c,0,"trig")
        self.check(q.replace("sin","cos"),c,1,"trig")
        self.assertIsNone(infer(q,("k/(s^2+k^2), for s < 0","s/(s^2+k^2)")))
    def test_inverse(self):
        q="Determine the inverse Laplace transform of F(s) = (3s+4)/((s-1)(s+2))"
        c=("e^t + 2e^-2t","(7/3)e^t+(2/3)e^-2t","(7/3)e^t-(2/3)e^-2t")
        self.check(q,c,1,"inverse_rational")
        self.check(q.replace("3s+4","3s-1"),("e^t+2e^-2t","(2/3)e^t+(7/3)e^-2t"),1,"inverse_rational")
    def test_convolution(self):
        q="Find the inverse Laplace transform L^-1[1/(s(s^2+9))], using the convolution."
        c=("(1/9)(1-cos3t)","(1/4)(1-cos2t)","sin3t")
        self.check(q,c,0,"inverse_rational")
        self.check(q.replace("+9","+4"),c,1,"inverse_rational")
    def test_frequency_shift(self):
        q="Determine the inverse Laplace transform of F(s) = (2s+8)/(s^2+4s+8)"
        c=("2e^-2tcos2t+2e^-2tsin2t","e^-2tcos2t","2e^-2tcos2t-2e^-2tsin2t")
        self.check(q,c,0,"inverse_rational")
        self.check(q.replace("2s+8","2s"),c,2,"inverse_rational")
