# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r31q_polynomial_euclid import infer as poly
from mmlu_r31q_permutation_group import infer as perm
from mmlu_r31q_orbit_counting import infer as orbit
from mmlu_r31q_random_walk import infer as walk
from mmlu_r31q_spanning_graph import infer as graph
from mmlu_r31q_orthogonal_basis import infer as basis
from mmlu_r31q_iterative_linear import infer as iteration
from mmlu_r31q_survival import infer as surv
from mmlu_r31q_time_series import infer as ts
from mmlu_r31q_probability_bounds import infer as bound

class QuantCases(unittest.TestCase):
    def check(self,f,q,v,*wrong):
        c=(v,*wrong);p=f(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*wrong)))

class FirstQuantWave(QuantCases):
    def test_poly(self):
        q="Polynomial Euclidean division with ascending coefficient order: dividend coefficients=[-1,0,1]; divisor coefficients=[-1,1]. Find "
        self.check(poly,q+"quotient coefficients","[1,1]","[-1,1]","[0]")
        self.check(poly,q+"remainder coefficients","[0]","[1,1]","[-1,1]")
        self.check(poly,q+"monic polynomial gcd coefficients","[-1,1]","[1,1]","[1]")
        q="Rational polynomial with ascending coefficients: coefficients=[1,-2,1]. Find "
        self.check(poly,q+"whether the polynomial is square-free","no","yes")
        self.check(poly,q+"square-free part coefficients","[-1,1]","[1,-2,1]","[1]")
        self.assertIsNone(poly("Polynomial Euclidean division with ascending coefficient order: dividend=[1,2];divisor=[0]. Find remainder",("[1,2]","[0]")))
    def test_permutation(self):
        q="Permutation of a finite set in one-based image notation: image list=[2,1,4,3]. Find "
        self.check(perm,q+"permutation order","2","4","1")
        self.check(perm,q+"number of disjoint cycles including fixed points","2","4","1")
        self.check(perm,q+"permutation sign","1","-1","0")
        self.check(perm,q+"inverse image list","[2,1,4,3]","[1,2,3,4]")
        self.check(perm,"Integer power of a permutation in one-based image notation: image list=[2,1,4,3]; exponent=2. Find resulting image list","[1,2,3,4]","[2,1,4,3]")
        self.check(perm,"Composition of one-based permutations applying q first and p second: p=[2,1,4,3];q=[1,3,2,4]. Find composition images","[2,4,1,3]","[2,3,4,1]")
        self.assertIsNone(perm(q.replace("[2,1,4,3]","[2,1,4,4]")+"permutation order",("2","4")))
    def test_orbits(self):
        self.check(orbit,"Circular necklace coloring with indistinguishability under rotation: beads=6; colors=2. Find distinct necklaces","14","13","64")
        self.check(orbit,"Bracelet coloring identifying rotations and reflections: beads=6; colors=2. Find distinct bracelets","13","14","64")
        self.check(orbit,"Derangement of labeled objects: objects=4. Find number of derangements","9","24","12")
        self.check(orbit,"Permutation model with an exact number of fixed points: objects=5; fixed points=1. Find number of permutations","45","44","120")
        self.check(orbit,"Surjective function between labeled finite sets: domain size=4; codomain size=2. Find number of surjections","14","16","12")
    def test_walk(self):
        q="Nearest-neighbor random walk on integers with absorbing boundaries at zero and n: n=4; starting state=2; upward step probability=50%. Find "
        self.check(walk,q+"probability of absorption at upper boundary","50%","25%","75%")
        self.check(walk,q+"expected steps before absorption","4","2","8")
        q=q.replace("n=4","n=3").replace("state=2","state=1").replace("50%","2/3")
        self.check(walk,q+"probability of absorption at upper boundary","4/7","1/3","2/3")
        self.check(walk,q+"expected steps before absorption","15/7","3","2")
        self.check(walk,"Independent Bernoulli trials until a run of consecutive successes: run length=2; success probability=50%. Find expected trial count","6","4","2")
        self.check(walk,"Fixed sequence of independent Bernoulli trials with a target success run: run length=2;trial count=3;success probability=50%. Find probability of at least one target run","3/8","1/4","1/2")
    def test_graph(self):
        q="Loopless undirected multigraph given by adjacency multiplicities: adjacency matrix=[[0,2,2],[2,0,2],[2,2,0]]. Find "
        self.check(graph,q+"number of spanning trees","12","3","6")
        self.check(graph,q+"number of connected components","1","3","2")
        q="Undirected positive weighted graph with zero meaning absent edge: weight matrix=[[0,1,3],[1,0,2],[3,2,0]]. Find "
        self.check(graph,q+"minimum spanning tree weight","3","5","6")
        self.check(graph,q+"minimum spanning forest weight","3","5","6")
        self.assertIsNone(graph(q.replace("[[0,1,3],[1,0,2],[3,2,0]]","[[0,1,0],[1,0,0],[0,0,0]]")+"minimum spanning tree weight",("1","0")))
    def test_basis(self):
        q="Ordered independent real row vectors for unnormalized Gram-Schmidt: input vectors=[[1,1],[1,0]]. Find "
        self.check(basis,q+"orthogonalized row matrix","[[1,1],[1/2,-1/2]]","[[1,1],[1,0]]","[[1,1],[-1/2,1/2]]")
        self.check(basis,q+"squared parallelotope volume","1","2","4")
        q="Orthogonal decomposition using an independent real row basis: row basis matrix=[[1,1]];target vector=[3,1]. Find "
        self.check(basis,q+"projected vector","[2,2]","[1,1]","[3,1]")
        self.check(basis,q+"orthogonal residual squared norm","2","1","4")
    def test_iteration(self):
        q="Jacobi linear system iterations using simultaneous updates: coefficient matrix=[[2,1],[1,2]]; right-hand side vector=[4,4]; initial vector=[0,0]; iterations=2. Find resulting vector"
        self.check(iteration,q,"[1,1]","[2,2]","[2,1]")
        self.check(iteration,q.replace("Jacobi linear system iterations using simultaneous updates","Gauss-Seidel linear system iterations using ascending row order").replace("iterations=2","iterations=1"),"[2,1]","[1,1]","[2,2]")
        q="Power iteration with infinity-norm normalization at each step: square matrix=[[2,0],[0,1]];initial vector=[1,1];iterations=1. Find "
        self.check(iteration,q+"normalized iterated vector","[1,1/2]","[2,1]","[1,1]")
        self.check(iteration,q+"Rayleigh quotient of final vector","9/5","2","1")
    def test_survival(self):
        q="Kaplan-Meier risk-set table for a closed cohort: risk set sizes=[10,8];event counts=[2,2]. Find "
        self.check(surv,q+"Kaplan-Meier cumulative survival probability","60%","40%","80%")
        self.check(surv,q+"Kaplan-Meier cumulative event probability","40%","60%","80%")
        self.check(surv,q+"Nelson-Aalen cumulative hazard","9/20","2/5","3/5")
        self.check(surv,q+"Greenwood estimated survival variance","3/125","1/50","2/125")
        self.check(surv,"Kaplan-Meier dated event table for a closed cohort: event times=[1,3,5];risk set sizes=[10,8,6];event counts=[2,2,2]. Find estimated median survival time","5","3","1")
    def test_timeseries(self):
        q="Observed time series with sample-mean centering and denominator n: observations=[1,2,1,2];lag=1. Find "
        self.check(ts,q+"sample autocovariance at lag","-3/16","-3/4","0")
        self.check(ts,q+"sample autocorrelation at lag","-3/4","-3/16","0")
        q="Covariance-stationary AR(1) process with zero-mean white noise: intercept=2;autoregressive coefficient=1/2;innovation variance=3;lag=2. Find "
        self.check(ts,q+"unconditional mean","4","1","2")
        self.check(ts,q+"unconditional variance","4","1","3")
        self.check(ts,q+"autocovariance at lag","1","2","4")
        self.check(ts,q+"autocorrelation at lag","1/4","1/2","1")
        q="Holt linear trend smoothing with additive trend and initial level and trend before observations: observations=[10,12];initial level=8;initial trend=2;level smoothing parameter=50%;trend smoothing parameter=50%;forecast horizon=2. Find "
        self.check(ts,q+"final level and trend vector","[12,2]","[10,2]","[12,4]")
        self.check(ts,q+"forecast at specified horizon","16","14","12")
    def test_bounds(self):
        self.check(bound,"Markov inequality for a nonnegative random variable: mean=3;threshold=12. Find upper bound on probability of reaching or exceeding threshold","25%","50%","75%")
        self.check(bound,"Two-sided Chebyshev inequality for a random variable: variance=4;deviation=4. Find upper bound on probability of absolute deviation at least threshold","25%","50%","20%")
        self.check(bound,"One-sided Cantelli inequality: variance=4;deviation=4. Find upper bound on probability of upward deviation at least threshold","20%","25%","50%")
        q="Events with known marginal probabilities and no dependence assumptions: event probabilities=[1/2,1/4,1/8]. Find "
        self.check(bound,q+"union bound upper probability","7/8","1/2","3/4")
        self.check(bound,q+"union lower probability bound from marginals only","1/2","7/8","1/8")
        self.check(bound,"Second-order Bonferroni lower bound with pair intersections in lexicographic order: marginal probabilities=[1/2,1/3,1/3];pair intersection probabilities=[1/6,1/6,1/6]. Find union probability lower bound","2/3","1/2","5/6")
if __name__=="__main__":unittest.main()
