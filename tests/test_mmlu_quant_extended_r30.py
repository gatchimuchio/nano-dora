# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_sampling_distribution_models import infer as sample
from mmlu_actuarial_models import infer as actuarial
from mmlu_signal_transforms import infer as signal
from mmlu_control_system_models import infer as control
from mmlu_relational_query_models import infer as query
from mmlu_network_protocol_calculations import infer as network
from mmlu_statistical_diagnostics import infer as diagnostics
from mmlu_dynamic_programming_models import infer as dp
from mmlu_capital_budget_models import infer as capital

class ExtendedQuantR30(unittest.TestCase):
    def check(self,f,q,c,*wrong):
        choice=(c,*wrong)
        proof=f(q,choice)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],0,(q,proof))
        self.assertEqual(f(q,choice[::-1])[0],len(choice)-1,q)
        self.assertIsNone(f(q,(c,c,*wrong)),q)
    def test_sample(self):
        self.check(sample,"A batch contains 10 items, of which 3 are defective. A random sample of 2 items is drawn without replacement. Find probability of exactly 1 defective item","7/15","1/3","1/5")
        q="Hypergeometric model: population=10; successes=3; draws=2. Find probability of "
        self.check(sample,q+"at least 1 successes","8/15","7/15","1/5")
        self.check(sample,q+"at most 1 successes","14/15","13/15","7/15")
        self.check(sample,"Multivariate hypergeometric model: category counts=[4,3,2]; sample category counts=[2,1,0]. Find joint probability","3/14","1/2","1/6")
        self.check(sample,"Independent Bernoulli trials: success probability=50%. Find probability that success number 2 occurs on trial 4","3/16","1/4","3/8")
        self.check(sample,"Beta-binomial model: alpha=1; beta=1; trials=4. Find probability of exactly 3 successes","1/5","1/4","1/6")
        self.check(sample,"Poisson thinning model: mean count=10; independent retention probability=30%. Find retained count variance","3","10","7")
        self.assertIsNone(sample(q.replace("draws=2","draws=20")+"exactly 1 successes",("0","1")))
    def test_actuarial(self):
        q="Life table model: survivors at consecutive ages=[1000,990,970,930]; first age=40. Find conditional probability "
        self.check(actuarial,q+"of survival from age 41 to age 43","31/33","93/100","97/99")
        self.check(actuarial,q+"of death before age 43 given alive at age 41","2/33","7/100","2/99")
        q="Finite life insurance model: annual conditional death probabilities=[1/10,1/5]; annual effective interest rate=10%; death benefit=100. Find "
        self.check(actuarial,q+"expected present value of end-of-year death benefit","2900/121","28","25")
        self.check(actuarial,q+"probability of at least one death over the horizon","28%","20%","30%")
        q="Insurance loss model: loss amounts=[0,100,1000]; probabilities=[1/2,1/4,1/4]; deductible=50; policy payment limit=500. Find "
        self.check(actuarial,q+"expected insurer payment","137.5","250","125")
        self.check(actuarial,q+"expected retained loss","137.5","100","237.5")
        self.assertIsNone(actuarial(q.replace("policy payment limit=500","policy payment limit=-5")+"expected insurer payment",("0","1")))
    def test_signal(self):
        self.check(signal,"Discrete Fourier transform: samples=[1,2,3,4]; bin=0. Find real part","10","4","1")
        self.check(signal,"Discrete Fourier transform: samples=[1,2,3,4]; bin=1. Find imaginary part","2","-2","0")
        self.check(signal,"Finite signal: samples=[1,2,3]. Find aperiodic autocorrelation at lag 1","8","6","14")
        self.check(signal,"Finite signal: samples=[1,2,3]. Find energy","14","6","8")
        q="Causal discrete-time difference equation: feedforward coefficients=[1]; feedback coefficients=[-1/2]; input samples=[2,0,0]; zero initial state; feedback is subtracted. Find "
        self.check(signal,q+"output samples","[2,1,1/2]","[2,-1,1/2]")
        self.check(signal,q+"output sample at index 2","1/2","1","2")
        self.check(signal,"FIR filter: coefficients=[1,-1,2]. Find Nyquist gain","4","2","0")
        self.assertIsNone(signal(q.replace("zero initial state; ","")+"output samples",("[2,1,1/2]","[2,1,0]")))
    def test_control(self):
        q="Control system: denominator coefficients in descending powers=[1,6,11,6]. "
        self.check(control,q+"Is the system asymptotically stable","yes","no")
        self.check(control,q+"Find number of right half-plane poles","0","1","3")
        self.check(control,q.replace("[1,6,11,6]","[1,2,-1]")+"Find number of right half-plane poles","1","2","0")
        self.check(control,"Negative feedback control: forward gain=8; feedback gain=1/2. Find closed-loop gain","8/5","4","8")
        self.check(control,"Negative feedback control: forward gain=8; feedback gain=1/2. Find forward-path gain sensitivity","1/5","5","1/4")
        q="Discrete state-space model: A=[[1,1],[0,1]]; B=[0,1]; initial state=[0,0]; scalar input samples=[1,2,3]. Find "
        self.check(control,q+"final state","[4,6]","[3,6]","[6,4]")
        self.check(control,q+"state after 2 steps","[1,3]","[1,2]","[2,3]")
        self.check(control,"First-order unity-feedback system with open-loop transfer function G(s)=3/(s+2). Find closed-loop pole","-5","5","-2")
        self.assertIsNone(control("Control system: denominator coefficients in descending powers=[1,0,1]. Is the system asymptotically stable",("yes","no")))
    def test_query(self):
        q="Relational algebra model with set semantics: R columns=[a,b]; R rows=[[1,2],[1,3],[2,4]]; S columns=[b,c]; S rows=[[2,8],[2,9],[3,10]]. Find number of rows in "
        self.check(query,q+"natural join","3","4","9")
        self.check(query,q+"cross join","9","3","12")
        self.check(query,q+"left outer natural join","4","3","5")
        q="Relational algebra model with bag semantics: R columns=[a,b]; R rows=[[1,2],[1,2],[1,3]]; S columns=[b,c]; S rows=[[2,8],[2,8]]. Find number of rows in "
        self.check(query,q+"natural join","4","1","2")
        q="SQL query model with set semantics: R columns=[a,b]; R rows=[[1,2],[1,3],[2,4]]. Find "
        self.check(query,q+"number of rows after projection onto [a]","2","3","1")
        self.check(query,q+"number of rows after selection where b>=3","2","1","3")
        self.check(query,q+"count distinct values of a","2","3","1")
        self.assertIsNone(query(q+"number of rows after projection onto [unknown]",("1","2")))
    def test_network(self):
        q="IPv4 subnet: 192.0.2.100/27. Find "
        self.check(network,q+"network address","192.0.2.96","192.0.2.64","192.0.2.0")
        self.check(network,q+"broadcast address","192.0.2.127","192.0.2.128","192.0.2.95")
        self.check(network,q+"subnet mask","255.255.255.224","255.255.255.240")
        self.check(network,q+"usable host addresses under traditional network and broadcast reservation","30","31","32")
        self.check(network,"A link has a bandwidth of 5 Mbps and an RTT of 40 ms. Find bandwidth-delay product in bytes","25000","200000","20")
        self.check(network,"A packet of size 1500 bytes is transmitted over a link at 3 Mbps. Find transmission delay in ms","4","0.5","2")
        self.check(network,"Store-and-forward network model: packet length=1000 bits; link bit rates in bps=[2000,4000]; propagation delays in seconds=[0.1,0.2]; no queuing or processing delays. Find end-to-end delay in seconds","1.05","0.75","0.3")
        self.assertIsNone(network(q.replace("/27","/31")+"first usable host",("192.0.2.100","192.0.2.101")))
    def test_diagnostics(self):
        self.check(diagnostics,"Scale reliability: item variances=[1,1,2]; total score variance=8. Find Cronbach's alpha","3/4","1/2","1")
        q="Logistic regression model: intercept=-1; coefficients=[2,1]; predictors=[1,-1]. Find "
        self.check(diagnostics,q+"log odds","0","1","-1")
        self.check(diagnostics,q+"predicted probability","0.5","0.25","0.75")
        self.check(diagnostics,"Probabilistic binary classifier: predicted positive probabilities=[0.8,0.3,0.6]; observed outcomes=[1,0,1]. Find Brier score","29/300","0.2","0.1")
        self.check(diagnostics,"Contingency table: observed counts=[[15,5],[5,15]]. Find Cramer's V","0.5","0.25","0.75")
        self.check(diagnostics,"Likelihood model: maximized log likelihood=-50; parameter count=3; sample size=24. Find AIC","106","100","94")
        self.assertIsNone(diagnostics(q.replace("predictors=[1,-1]","predictors=[1]")+"log odds",("0","1")))
    def test_dp(self):
        self.check(dp,'Find Levenshtein edit distance between "kitten" and "sitting"',"3","4","2")
        self.check(dp,'Find length of longest common subsequence between "abcd" and "acbd"',"3","2","4")
        self.check(dp,'Find length of longest common substring between "abcd" and "acbd"',"1","2","3")
        q="Coin change model: denominations=[1,2,5]; amount=5; unlimited coins. Find "
        self.check(dp,q+"minimum number of coins","1","2","3")
        self.check(dp,q+"number of unordered ways","4","5","8")
        self.check(dp,q+"number of ordered ways","9","8","5")
        q="Traveling salesman model: distance matrix=[[0,1,5],[2,0,2],[3,4,0]]; start city=1; city indices start at 1. Find "
        self.check(dp,q+"minimum tour length","6","7","9")
        self.check(dp,q+"minimum Hamiltonian path length starting at given city","3","5","6")
        self.assertIsNone(dp("Coin change model: denominations=[2,4]; amount=5; unlimited coins. Find minimum number of coins",("1","2")))
    def test_capital(self):
        q="Capital project: cash flows from time zero through final year=[-100,60,60]; annual discount rate=0%. Find "
        self.check(capital,q+"profitability index","1.2","1","2")
        self.check(capital,q+"net present value","20","120","100")
        self.check(capital,q+"equivalent annual annuity","10","20","60")
        self.check(capital,q+"discounted payback period with uniform within-year recovery","5/3","2","1")
        self.check(capital,"Data: original cost=$1000, salvage value=$100, life=5, year=1. Find sum-of-the-years-digits depreciation expense","300","180","360")
        self.check(capital,"Data: original cost=$1000, salvage value=$100, life=5, year=2. Find double declining balance depreciation expense","240","400","360")
        self.check(capital,"Data: book value=$400, sale price=$600, tax rate=25%. Find after-tax sale proceeds","550","450","600")
        self.check(capital,"Data: revenue=100, cash costs=40, depreciation=20, tax rate=25%. Find incremental operating cash flow","50","45","60")
        self.assertIsNone(capital(q.replace("[-100,60,60]","[-100,10,20]")+"discounted payback period with uniform within-year recovery",("2","3")))
if __name__=="__main__":unittest.main()
