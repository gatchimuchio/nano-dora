# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_rank_statistics import infer as rank
from mmlu_markov_decision import infer as markov
from mmlu_relational_dependencies import infer as db
from mmlu_derivatives_exchange import infer as derivatives

class QuantitativeR29(unittest.TestCase):
    def check(self,fn,q,correct,*wrong):
        c=(correct,)+wrong;p=fn(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(fn(q,c[::-1])[0],len(c)-1,q)
        self.assertIsNone(fn(q,(correct,correct,*wrong)),q)
    def test_rank(self):
        self.check(rank,"Paired data: x=[1,2,3]; y=[3,2,1]. Find spearman's rank correlation","-1","0","1")
        self.check(rank,"Paired data: x=[1,2,3]; y=[3,2,1]. Find sample covariance","-1","0","1")
        self.check(rank,"Paired data: x=[1,2,3]; y=[3,2,1]. Find kendall tau-b","-1","0","1")
        self.check(rank,"Paired differences: [-1,2,3,0]. Find wilcoxon positive signed-rank sum","5","6","1")
        self.check(rank,"Paired differences: [1,1,-1]. Find wilcoxon t statistic (minimum rank sum)","2","1","3")
        self.check(rank,"Paired differences: [1,2,3,4,0]. Find exact two-sided sign test p-value","1/8","1/16","1/4")
        self.check(rank,"Two independent samples: group a=[1,2]; group b=[3,4]. Find mann-whitney u for group a","0","4","1")
        self.check(rank,"Two independent samples: group a=[2,3]; group b=[1,2]. Find rank-biserial correlation (a minus b)","0.75","1","0")
        self.check(rank,"Fisher exact test: table=[[2,0],[0,2]]. Find two-sided probability-ordered p-value","1/3","1/6","2/3")
        self.check(rank,"Kruskal-Wallis model: groups=[[1,2],[3,4]]. Find tie-corrected kruskal-wallis h","2.4","4","2")
    def test_markov(self):
        self.check(markov,"Markov chain model: transition matrix=[[1/2,1/2],[1/4,3/4]]. Find stationary distribution","[1/3,2/3]","[1/2,1/2]")
        self.check(markov,"Markov chain model: transition matrix=[[1/2,1/2],[1/4,3/4]]. Find stationary probability of state 2","2/3","1/4","1/2")
        self.check(markov,"Markov chain model: transition matrix=[[1/2,1/2],[0,1]]. Find expected steps to reach state 2 starting from state 1","2","1","4")
        self.check(markov,"Markov chain model: transition matrix=[[0,1/2,1/2],[0,1,0],[0,0,1]]. Find probability of absorption at state 2 starting from state 1","1/2","0","1")
        q="Finite-horizon discounted Markov decision process: action a transition matrix=[[1,0],[0,1]]; action a immediate rewards=[1,0]; action b transition matrix=[[0,1],[0,1]]; action b immediate rewards=[0,4]; discount factor=1/2; horizon=2. Find "
        self.check(markov,q+"optimal first action at state 1","b","a")
        self.check(markov,q+"optimal value at state 1","2","1.5","1")
        self.assertIsNone(markov("Markov chain model: transition matrix=[[1,0],[0,1]]. Find stationary distribution",("[1,0]","[0,1]")))
    def test_relations(self):
        q="Relational schema: attributes={A,B,C}; functional dependencies=[{A}->{B};{B}->{C}]. "
        self.check(db,q+"Find closure of {A}","{A,B,C}","{A,B}","{A,C}")
        self.check(db,q+"Is {A,B} a candidate key","no","yes")
        self.check(db,q+"Is {A,B} a superkey","yes","no")
        self.check(db,q+"How many candidate keys","1","2","3")
        self.check(db,q+"How many superkeys","4","1","3")
        self.check(db,q+"Is the binary decomposition into {A,B} and {B,C} lossless","yes","no")
        self.check(db,q+"Which is a candidate key","{A}","{A,B}","{B}")
    def test_derivatives(self):
        self.check(derivatives,"Data: spot=$100, present value of strike=$90, european put premium=$5. Find european call price by no-dividend put-call parity","15","5","10")
        self.check(derivatives,"Data: spot=$100, rate=10%, time=2. Calculate no-dividend forward price with annual compounding","121","120","100")
        self.check(derivatives,"Data: exchange spot=2, domestic rate=10%, foreign rate=0, time=1. Find covered interest parity forward exchange rate domestic per foreign","2.2","1.8","2")
        self.check(derivatives,"Data: strike=$10, call=$2, put=$1, terminal=$15. Find long straddle profit at expiration","2","3","5")
        self.check(derivatives,"Data: lower strike=$20, upper strike=$30, lower premium=$6, upper premium=$2. Find bull call spread maximum profit","6","4","10")
