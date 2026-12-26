"""Original synthetic problem forms and operator invariants, no benchmark items."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))

import mmlu_portfolio_models as portfolio
import mmlu_inferential_models as inference
import mmlu_os_algorithms as osmodel
import mmlu_operational_models as ops
from mmlu_pro_proof import find_proof, verify_proof
from mmlu_model_support import time_result


CASES = (
    (portfolio,"CAPM with risk-free rate = 4%, beta = 1.25, market return = 12%. Find required return",
     ("11%","14%","15%"),1),
    (portfolio,"For WACC, equity weight = 60%, cost of equity = 10%, cost of debt = 5%, tax rate = 20%. Find WACC",
     ("6.4%","7.6%","8%"),1),
    (portfolio,"A portfolio has weights = [0.3,0.7], expected returns = [0.1,0.2]. Find portfolio expected return",
     ("16%","17%","18%"),1),
    (portfolio,"A portfolio has two assets; asset 1 weight = 50%, asset 1 standard deviation = 20%, asset 2 standard deviation = 20%, correlation = 1. Find portfolio standard deviation",
     ("10%","20%","30%"),1),
    (portfolio,"A long call option has strike price = $35, stock price at expiration = $43, premium = $3. Find profit at expiration",
     ("$3","$5","$8"),1),
    (portfolio,"A bond has annual coupon rate = 10%, par value = $1000, yield to maturity = 10%, matures in 4 years and coupons paid annually. Find bond price",
     ("$900","$1000","$1100"),1),
    (portfolio,"A bond has annual coupon = $60 and market price = $750. Find current yield",
     ("6%","8%","10%"),1),
    (inference,"Observed counts = [12,8,10], expected counts = [10,10,10]. Calculate chi-square statistic",
     ("0.4","0.8","1.2"),1),
    (inference,"The 4 x 3 contingency table is for independent categories. Find degrees of freedom",
     ("6","8","12"),0),
    (inference,"A contingency table = [[12,8],[8,12]]. Calculate chi-square statistic",
     ("1.2","1.6","2.0"),1),
    (inference,"One-way ANOVA: group A = [1,2,3], group B = [3,4,5]. Calculate F-statistic",
     ("3","4","6"),2),
    (inference,"For a Welch two-sample test, n1=4,n2=4,mean1=5,mean2=2,s1=2,s2=2. Find standard error",
     ("1.41","2.00","2.83"),0),
    (inference,"For a two-sided z-test, z-statistic = 1.96. Find p-value",
     ("0.025","0.050","0.10"),1),
    (inference,"Cohen's d with mean1=15, mean2=11, pooled standard deviation = 8. Find Cohen's d",
     ("0.25","0.50","2"),1),
    (osmodel,"FIFO page replacement with 3 frames, initially empty. Reference string: [1,2,3,1,4,1]. Find number of page faults",
     ("3","4","5"),2),
    (osmodel,"LRU page replacement with 3 frames, initially empty. Reference string: [1,2,3,1,4,1]. Find number of page faults",
     ("3","4","5"),1),
    (osmodel,"Disk scheduling SSTF with initial head position = 20, request queue = [15,30,37]. Find total head movement",
     ("22","27","31"),1),
    (osmodel,"FCFS CPU scheduling processes (arrival, burst): [(0,4),(1,3),(3,1)]. Find average waiting time",
     ("7/3","3","8/3"),0),
    (osmodel,"Non-preemptive SJF CPU scheduling processes (arrival, burst): [(0,4),(1,3),(3,1)]. Find average waiting time",
     ("5/3","2","3"),0),
    (ops,"EOQ with annual demand = 1000, ordering cost = $5, annual holding cost per unit = $1. Find economic order quantity",
     ("50 units","100 units","200 units"),1),
    (ops,"Daily demand = 30 units, lead time = 4 days, safety stock = 20 units. Find reorder point",
     ("120","140","160"),1),
    (ops,"PERT activity optimistic time = 2, most likely time = 5, pessimistic time = 8. Find variance",
     ("1","2","4"),0),
    (ops,"Critical path project activities (name,duration,predecessors): [(a,3,-),(b,5,a),(c,2,a),(d,4,b+c)]. Find project duration",
     ("10","12","14"),1),
    (ops,"Payoff matrix (row,column): [[(3,3),(0,5)],[(5,0),(1,1)]]. Find number of pure-strategy Nash equilibria",
     ("0","1","2"),1),
)


class GeneralModelTests(unittest.TestCase):
    def test_independent_synthetic_tasks(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                p=mod.infer(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                self.assertEqual(mod.infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
                self.assertIsNone(mod.infer(q,c+(c[i],)))

    def test_operator_invariants(self):
        self.assertEqual(portfolio.capm(F(2,100),F(3,2),F(10,100)),F(14,100))
        self.assertEqual(portfolio.portfolio_variance_two(F(1,2),F(1),F(1),F(-1)),0)
        self.assertEqual(portfolio.bond_price(F(100),F(1,10),F(1,10),F(4),2),100)
        a=inference.anova(((F(1),F(2)),(F(4),F(5))))
        self.assertEqual(a,(F(9),F(1),1,2))
        c,df,expected=inference.contingency_test(((F(3),F(1)),(F(1),F(3))))
        self.assertEqual((c,df),(F(2),1))
        self.assertEqual(expected,((F(2),F(2)),(F(2),F(2))))
        self.assertEqual(osmodel.page_faults((1,2,3,1,4,1),3,"optimal"),4)
        self.assertEqual(osmodel.scheduling(((0,4),(1,2)),"rr",2),((2,1),(6,3),(0,1)))
        self.assertEqual(ops.game_nash((((2,1),(0,0)),((0,0),(1,2)))),((0,0),(1,1)))

    def test_clock_dimensions(self):
        self.assertEqual(time_result("clock","",F(1),("1000 ms","2 seconds","1 ms"),"time in seconds")[0],0)
        self.assertIsNone(time_result("clock","",F(1),("1 second","1000 ms","2 seconds"),"time in seconds"))
        self.assertIsNone(time_result("clock","",F(2),("2 hours","1 hour","3 hours"),"time in minutes"))
        self.assertEqual(time_result("clock","",F(4),("4 days","4 days^2","5 days squared"),"time in days",power=2)[0],1)
        self.assertIsNone(time_result("clock","",F(3),("3 seconds","3 ms","2 seconds"),"time units not stated"))

    def test_invalid_models(self):
        for mod,q in (
            (portfolio,"CAPM with market return = 12%, beta = 1.25. Find required return"),
            (portfolio,"WACC with equity weight = 60%, debt weight = 60%, cost of equity = 10%, cost of debt = 5%, tax rate = 20%. Find WACC"),
            (portfolio,"A bond has coupon rate = 10%, par value = $1000, ytm = 10%, matures in 4 years. Find bond price"),
            (inference,"Observed counts = [12,8,10], expected counts = [10,12,10]. Calculate chi-square statistic"),
            (osmodel,"LRU page replacement with 3 frames. Reference string: [1,2,3,1,4,1]. Find number of page faults"),
            (ops,"Critical path activities (name,duration,predecessors): [(a,3,b),(b,5,a)]. Find project duration"),
        ):
            with self.subTest(q=q):
                self.assertIsNone(mod.infer(q,("1","2","3")))

    def test_integrated_proof(self):
        # Existing proof precedence is preserved, including conflicting solvers.
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                with patch("mmlu_pro_proof.infer_portfolio_models",return_value=None),patch("mmlu_pro_proof.infer_inferential_models",return_value=None),patch("mmlu_pro_proof.infer_os_algorithms",return_value=None),patch("mmlu_pro_proof.infer_operational_models",return_value=None):
                    old=find_proof(q,c)
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                if old is not None:self.assertEqual(p,old)
                self.assertTrue(verify_proof(q,c,p))


if __name__=="__main__":unittest.main()
