# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.finite_math_models import find_finite_math_models as f
from nanodora.scientific import _expansion_proof

class FiniteMathModels(unittest.TestCase):
    def test_independent_exact_scenarios(self):
        cases=[
          ("A Poisson binomial distribution with success probabilities=[0.5,0.25]. Find probability of exactly 1 success.",["0.5","0.25","0.75"],0),
          ("A Poisson binomial distribution with success probabilities=[0.5,0.25]. Find probability of at least 1 success.",["0.625","0.5","0.125"],0),
          ("A hypergeometric sampling without replacement with population size=5; number of marked items=2; sample size=2. Find probability of exactly 2 successes.",["0.1","0.25","0.2"],0),
          ("A finite discrete random variable with values=[0,2]; probabilities=[0.5,0.5]. Find variance.",["0","1","2"],1),
          ("A finite discrete random variable with values=[0,2]; probabilities=[0.5,0.5]. Find entropy in bits.",["0","1","2"],1),
          ("A finite joint probability distribution with x values=[0,1]; y values=[0,1]; joint probabilities=[[0.5,0],[0,0.5]]. Find mutual information in bits.",["0","1","2"],1),
          ("A finite joint probability distribution with x values=[0,1]; y values=[0,1]; joint probabilities=[[0.5,0],[0,0.5]]. Find covariance.",["0.25","0","1"],0),
          ("An ordinary least squares regression with intercept with x observations=[0,1,2]; y observations=[1,3,5]. Find slope.",["2","1","3"],0),
          ("An ordinary least squares regression with intercept with x observations=[0,1,2]; y observations=[1,3,5]; prediction x=4. Find predicted y.",["9","8","7"],0),
          ("A unique polynomial interpolation model with x nodes=[0,1,2]; y values=[0,1,4]; evaluation point=3. Find first derivative.",["6","9","3"],0),
          ("A unique polynomial interpolation model with x nodes=[0,1,2]; y values=[0,1,4]; integration lower bound=0; integration upper bound=2. Find definite integral.",["8/3","3","4"],0),
          ("A uniformly spaced sampled quadrature with sample values=[0,1,4]; grid spacing=1. Find composite Simpson integral.",["8/3","3","4"],0),
          ("A uniformly spaced sampled quadrature with sample values=[0,1,4]; grid spacing=1. Find trapezoid approximation.",["8/3","3","4"],1),
          ("An exact rational matrix model with matrix=[[1,2],[3,4]]. Find determinant.",["-2","2","3"],0),
          ("An exact rational matrix model with matrix=[[1,2],[3,4]]. Find inverse entry (1,2).",["-1","1","2"],1),
          ("An exact rational matrix model with matrix=[[1,2,3],[2,4,6]]. Find nullity.",["1","2","3"],1),
          ("A real Euclidean vector pair model with first vector=[1,1]; second vector=[1,0]. Find squared orthogonal residual of first vector onto second.",["0","1","2"],1),
        ]
        for q,c,i in cases:
            with self.subTest(q=q):
                p=f(q,c);self.assertEqual(len(p),1,(q,p));self.assertEqual(p[0][0],i)
                self.assertEqual(f(q,c[::-1]),((len(c)-1-i,*p[0][1:]),))
                self.assertEqual(f(q,[c[i],c[i]]),())
                self.assertIsNotNone(_expansion_proof(q,tuple(c),readers=((f,"math"),),verify_order=True))

    def test_reject(self):
        cases=[
          "A Poisson binomial distribution with success probabilities=[1.5,0.25]. Find probability of exactly 1 success.",
          "A hypergeometric sampling without replacement with population size=5; number of marked items=2; sample size=6. Find probability of exactly 2 successes.",
          "A finite discrete random variable with values=[0,2]; probabilities=[0.1,0.5]. Find variance.",
          "A finite joint probability distribution with x values=[0,1]; y values=[0,1]; joint probabilities=[[0.5,0],[0,0.6]]. Find covariance.",
          "An ordinary least squares regression with intercept with x observations=[1,1,1]; y observations=[1,3,5]. Find slope.",
          "A unique polynomial interpolation model with x nodes=[0,1,1]; y values=[0,1,4]; evaluation point=3. Find first derivative.",
          "A uniformly spaced sampled quadrature with sample values=[0,1,4,9]; grid spacing=1. Find composite Simpson integral.",
          "An exact rational matrix model with matrix=[[1,2],[2,4]]. Find inverse entry (1,2).",
          "A real Euclidean vector pair model with first vector=[1,1]; second vector=[0,0]. Find cosine similarity.",
        ]
        for q in cases:self.assertEqual(f(q,["0","1","2"]),(),q)

if __name__=="__main__":unittest.main()
