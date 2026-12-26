# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_joint_distribution_models import infer as joint
from mmlu_fault_tree_models import infer as fault
from mmlu_piecewise_rate_models import infer as bracket

class ExtendedQuantR31(unittest.TestCase):
    def check(self,f,q,c,*wrong):
        choices=(c,*wrong)
        proof=f(q,choices)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],0,(q,proof))
        self.assertEqual(f(q,choices[::-1])[0],len(choices)-1)
        self.assertIsNone(f(q,(c,c,*wrong)))
    def test_joint(self):
        q="Joint probability mass function model: x values=[0,1]; y values=[0,2]; probability matrix with x rows and y columns=[[1/4,1/4],[0,1/2]]. "
        self.check(joint,q+"Find marginal distribution of y","[1/4,3/4]","[1/2,1/2]")
        self.check(joint,q+"Find expected value of x*y","1","3/4","1/2")
        self.check(joint,q+"Find covariance of x and y","1/4","1/2","-1/4")
        self.check(joint,q+"Find variance of x+y","3/2","1","2")
        self.check(joint,q+"Find conditional probability of x=1 given y=2".replace("conditional ",""),"2/3","1/2","3/4")
        self.check(joint,q+"Find expected value of y given x=0","1","2","0")
        self.check(joint,q+"Are x and y independent","no","yes")
        self.assertIsNone(joint(q.replace("[[1/4,1/4],[0,1/2]]","[[1/4,1/4],[0,1/4]]")+"Find covariance of x and y",("0","1")))
    def test_fault(self):
        q="Reliability model: independent component success probabilities=[a=0.9,b=0.8,c=0.7]; system works iff a and (b or c). Find "
        self.check(fault,q+"system reliability","0.846","0.72","0.9")
        self.check(fault,q+"system failure probability","0.154","0.1","0.28")
        q="Reliability model: independent component success probabilities=[a=0.9,b=0.8]; system works iff (a and b) or a. Find system reliability"
        self.check(fault,q,"0.9","0.72","0.972")
        self.check(fault,"A system consists of 3 identical independent components, each with a reliability of 50%. The system works if at least 2 components work. Find system reliability","1/2","3/8","1/8")
        self.assertIsNone(fault(q.replace("a and b","a and c"),("0.9","0.8")))
    def test_bracket(self):
        q="Progressive tax model: lower bracket bounds=[0,10000,20000]; marginal rates=[0,0.1,0.2]; taxable income=25000. Find "
        self.check(bracket,q+"total tax","2000","5000","2500")
        self.check(bracket,q+"effective tax rate","8%","20%","10%")
        self.check(bracket,q+"income after tax","23000","20000","25000")
        self.check(bracket,q+"marginal tax rate on next dollar","20%","8%","10%")
        self.check(bracket,"Tiered charge model: lower bracket bounds=[0,100,200]; marginal rates=[2,3,5]; billable amount=250. Find total charge","750","1250","500")
        self.check(bracket,"Graduated commission model: lower bracket bounds=[0,1000]; marginal rates=[0.05,0.1]; sales=1500. Find total commission","100","150","50")
        self.assertIsNone(bracket(q.replace("taxable income","sales")+"total tax",("2000","5000")))
