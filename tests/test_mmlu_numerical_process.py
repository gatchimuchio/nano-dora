"""Synthetic numerical/engineering tasks, independent of evaluation items."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_numerical_methods as numerical
import mmlu_process_models as process
from mmlu_pro_proof import find_proof, verify_proof


class NumericalMethodsTests(unittest.TestCase):
    CASES=(
        ("Use Newton-Raphson method for f(x)=x^2-7=0, x_0=3. Find x_1",
         ("2","8/3","3"),1,"newton_step"),
        ("Use bisection method to solve x^2-10=0 on interval [3, 4]. Find midpoint at iteration 2",
         ("3.5","3.25","3.75"),1,"bisection_midpoint"),
        ("Use forward Euler method for dy/dx=x+y, y(0)=2 with step size h=1/2. Find y(1)",
         ("4.5","19/4","5"),1,"euler"),
        ("Use RK4 method for dy/dx=x, y(0)=3 with step size h=1/2. Find y(1)",
         ("7/2","13/4","4"),0,"rk4"),
        ("Use central finite difference formula for f'(x) of f(x)=x^3 at x=2 with h=1/2",
         ("12","49/4","25/2"),1,"difference_central"),
        ("Use second derivative difference formula for f''(x) of f(x)=x^4 at x=1 with h=1/2",
         ("12","25/2","13"),1,"difference_second_derivative"),
        ("Use composite trapezoidal rule for function values [2, 4, 1, 3] with h=2",
         ("15","18","20"),0,"table_trapezoidal"),
        ("Apply Simpson's 1/3 rule for samples [1, 3, 5] with h=1/2",
         ("2","3","4"),1,"table_simpson"),
        ("Use Lagrange interpolation with points (0, 2), (1, 4), (3, 14). Find interpolated value at x=2",
         ("7","8","9"),1,"polynomial_interpolation"),
        ("Fit the ordinary least-squares line y=a+b x to points (0,1), (2,5), (4,9). Find slope b",
         ("1","2","3"),1,"ols_slope"),
    )

    def test_exact_methods(self):
        for q,c,i,rule in self.CASES:
            with self.subTest(rule=rule):
                result=numerical.infer(q,c)
                self.assertIsNotNone(result)
                self.assertEqual(result[:2],(i,"numerical_"+rule))
                self.assertEqual(numerical.infer(q,c[::-1]),(len(c)-1-i,*result[1:]))
                self.assertIsNone(numerical.infer(q,tuple(c)+(c[i],)))

    def test_unsafe_ambiguous_and_invalid_syntax(self):
        for q in (
            "Use Newton-Raphson method for f(x)=x^2-7=0, x_0=0. Find x_1",
            "Use bisection method to solve x^2+10=0 on interval [3,4]. Find midpoint at iteration 2",
            "Use bisection method to solve x-1=0 on interval [0,2]. Find midpoint at iteration 2",
            "Use forward Euler method for dy/dx=x+y, y(0)=2 with step size h=1/3. Find y(1/2)",
            "Use Simpson's 1/3 rule for samples [1,3,5,7] with h=1",
            "Use Lagrange interpolation with points (0,2),(0,4),(3,14). Find interpolated value at x=2",
            "Use Newton-Raphson method for f(x)=__import__('math').sqrt(4)=0, x_0=2. Find x_1",
            "Use forward finite difference formula for f''(x) of f(x)=x^3 at x=2 with h=1/2",
        ):
            with self.subTest(q=q):
                self.assertIsNone(numerical.infer(q,("2","3","4")))

    def test_numeric_operator_invariants(self):
        expr=numerical.Expression.parse("x^3-2*x+y")
        self.assertEqual(expr.dual(F(3),F(7)),(F(28),F(25)))
        self.assertEqual(numerical.regression(((F(0),F(1)),(F(1),F(3)),(F(2),F(5)))),(F(2),F(1)))


class ProcessModelsTests(unittest.TestCase):
    CASES=(
        ("An M/M/1 queue has arrival rate 2 requests/min and service rate 5 requests/min. Find mean time in system in seconds",
         ("12 seconds","20 seconds","30 seconds"),1,"queue_w"),
        ("An M/M/2 queue has arrival rate 2 jobs/min and service rate 2 jobs/min per server. Find probability of waiting",
         ("1/3","1/2","2/3"),0,"queue_wait"),
        ("An M/M/2 queue has arrival rate 2 jobs/min and service rate 2 jobs/min per server. Find mean queue length",
         ("1/3","2/3","1"),0,"queue_lq"),
        ("A stable system has average arrival rate 3 requests/min and mean time in system 2 min. Find mean number of requests in system",
         ("6","5","3"),0,"little"),
        ("Calculate linear convolution of the sequences [1,2,3] and [2,-1]",
         ("[2,3,4,-3]","[2,3,4,3]","[2,4,6]"),0,"linear_convolution"),
        ("A sinusoid of frequency 13 kHz is sampled at 10 kHz. Find alias frequency in kHz",
         ("3 kHz","7 kHz","6 kHz"),0,"alias_fold"),
        ("A signal has highest frequency of 8 kHz. Find minimum Nyquist sampling rate in kHz",
         ("4 kHz","8 kHz","16 kHz"),2,"baseband_sampling"),
        ("A PCM system uses 2 channels, sampling rate 48 kHz per channel, and 16 bits per sample. Find raw bit rate in kbps",
         ("768 kbps","1536 kbps","96000 kbps"),1,"pcm_rate"),
        ("An 11-bit ADC. Find number of quantization levels",
         ("1024 codes","2048 codes","4096 codes"),1,"quantizer_codes"),
        ("An 8-bit ADC divides input range from -2 V to 2 V into equal-width bins. Find resolution in mV",
         ("15.625 mV","31.25 mV","0.015625 mV"),0,"quantizer_bin"),
    )

    def test_engineering_operators(self):
        for q,c,i,rule in self.CASES:
            with self.subTest(rule=rule):
                result=process.infer(q,c)
                self.assertIsNotNone(result)
                self.assertEqual(result[:2],(i,"process_"+rule))
                self.assertEqual(process.infer(q,c[::-1]),(len(c)-1-i,*result[1:]))
                self.assertIsNone(process.infer(q,tuple(c)+(c[i],)))

    def test_invalid_and_ambiguous_conventions(self):
        for q in (
            "An M/M/1 queue has arrival rate 5 requests/min and service rate 2 requests/min. Find mean time in system in seconds",
            "A sinusoid of frequency 13 mHz is sampled at 10 kHz. Find alias frequency in kHz",
            "A PCM system uses 2 channels, sampling rate 48 kHz per channel, and 16 bits per sample. Find bit rate in kbps",
            "An 8-bit ADC has input range from -2 V to 2 V. Find resolution in mV",
            "Calculate circular convolution of the sequences [1,2,3] and [2,-1]",
        ):
            with self.subTest(q=q):
                self.assertIsNone(process.infer(q,("2","3","4")))


class IntegrationTests(unittest.TestCase):
    def test_preserve_old_and_fill_new(self):
        for module,cases in ((numerical,NumericalMethodsTests.CASES),(process,ProcessModelsTests.CASES)):
            for q,c,i,_ in cases:
                with self.subTest(q=q):
                    with patch("mmlu_pro_proof.infer_numerical_methods",return_value=None),patch("mmlu_pro_proof.infer_process_models",return_value=None):
                        old=find_proof(q,c)
                    current=find_proof(q,c)
                    self.assertIsNotNone(current)
                    if old is not None:
                        self.assertEqual(current,old)
                    self.assertEqual(current.index,i)
                    self.assertTrue(verify_proof(q,c,current))
                    self.assertFalse(verify_proof(q+" changed",c,current))
