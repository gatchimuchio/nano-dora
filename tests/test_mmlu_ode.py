import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_ode import infer

class ODEProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"ode_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_stable(self):
        q=r"Solve the initial value problem $y^{\prime \prime}-4y=0, y(0)=3, y^{\prime}(0)=\beta$. Then find $\beta$ so that the solution approaches zero as $t \rightarrow \infty$."
        self.check(q,("-6","6","-12"),0,"stable_mode")
        self.check(q.replace("y(0)=3","y(0)=6"),("-6","6","-12"),2,"stable_mode")
        self.assertIsNone(infer(q.replace("-4y","+4y"),("-6","6","-12")))
    def test_wr(self):
        q=r"If $y_1$ and $y_2$ are a fundamental set of solutions of $t y^{\prime \prime}+3 y^{\prime}+t e^t y=0$ and if $W\left(y_1,y_2\right)(2)=4$, find the value of $W\left(y_1,y_2\right)(4)$."
        q=q.replace("y_1,y_2","y_1, y_2")
        self.check(q,("1/2","1","2"),0,"abel_power")
        self.check(q.replace("+3 y","+2 y"),("1/2","1","2"),1,"abel_power")
    def test_threshold(self):
        q=r"Consider the initial value problem $y^{\prime \prime}+4 y^{\prime}+4 y=0, y(0)=a>0, y^{\prime}(0)=-3$ Find the critical value of $a$ that separates solutions that become negative from those that are always positive."
        self.check(q,("1.5","2.5","3"),0,"positive_threshold")
        self.check(q.replace("=-3","=-6"),("1.5","2.5","3"),2,"positive_threshold")
    def test_bounded(self):
        q=r"Find the value of $y_0$ for which the solution of the initial value problem $y^{\prime}-2y=6+5 \sin t, y(0)=y_0$ remains finite as $t \rightarrow \infty$."
        self.check(q,("-4","4","-3"),0,"bounded_forced")
    def test_repeat(self):
        q=r"Consider the initial value problem $y^{\prime \prime}+4 y^{\prime}+4y=0, y(0)=1, y^{\prime}(0)=-3$. Determine where the solution has the value zero."
        self.check(q,("0.5","1","2"),1,"repeated_zero")
        self.check(q.replace("=-3","=-4"),("0.5","1","2"),0,"repeated_zero")

if __name__=="__main__":
    unittest.main()
