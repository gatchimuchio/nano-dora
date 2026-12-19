import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_laplace_extended import infer
class Extended(unittest.TestCase):
    def test_power(self):
        q='Find the inverse Laplace transform L^-1 {2/(s-3)^3}, using the convolution.'
        c=('te^3t','t^2e^3t','t^3e^3t')
        self.assertEqual(infer(q,c)[0],1);self.assertEqual(infer(q,c[::-1])[0],1)
        self.assertIsNone(infer(q.replace('s-3','s-4'),c))
    def test_log(self):
        q='Find the inverse Laplace transform f(t) = L^-1 {log [(s + 2) / (s - 2)]}, s > 2.'
        c=('2sinh(2t)/t','2sinh(3t)/t','2cosh(2t)/t')
        self.assertEqual(infer(q,c)[0],0);self.assertIsNone(infer(q.replace('s > 2','s > 1'),c))
    def test_euler(self):
        q='Use the Laplace transform of f(t) = e^kt,(1) where k is a complex constant of the form k = Re{k} + i Im{k} with Re{k} the real part of k, Im{k} the imaginary part of k, and i = sqrt(-1), to find the Laplace transforms of f(t) = cosh kt, sinh kt, cos kt, and sin kt.'
        c=('L{cosh kt}=s/(s^2-k^2), L{sinh kt}=k/(s^2-k^2), L{cos kt}=s/(s^2+k^2), L{sin kt}=k/(s^2+k^2)', 'L{cosh kt}=k/(s^2-k^2), L{sinh kt}=s/(s^2-k^2), L{cos kt}=s/(s^2+k^2), L{sin kt}=k/(s^2+k^2)')
        self.assertEqual(infer(q,c)[0],0);self.assertEqual(infer(q,c[::-1])[0],1)
