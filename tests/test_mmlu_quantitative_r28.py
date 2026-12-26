# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic, choice-permuted, and rejection fixtures."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_managerial_costs import infer as managerial
from mmlu_financial_risk_metrics import infer as fin
from mmlu_industrial_organization import infer as io
from mmlu_sampling_precision import infer as sampling
from mmlu_transaction_schedules import infer as db
from mmlu_forecast_models import infer as forecast
from mmlu_binary_algorithms import infer as bit
from mmlu_data_structures import infer as ds
from mmlu_inventory_planning import infer as inventory

class QuantitativeR28(unittest.TestCase):
    def check(self,fn,q,correct,*wrong):
        c=(correct,)+wrong
        proof=fn(q,c)
        self.assertIsNotNone(proof,q)
        self.assertEqual(proof[0],0,(q,proof))
        self.assertEqual(fn(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(fn(q,(correct,correct,*wrong)))
    def test_costs(self):
        a="A firm has selling price=$20, variable cost=$12, fixed cost=$120. Calculate "
        self.check(managerial,a+"break-even units","15","12","18")
        self.check(managerial,a+"break-even sales revenue","$300","$240","$360")
        self.check(managerial,a.replace(". Calculate",", units=50. Calculate")+"operating income","$280","$400")
        self.check(managerial,a.replace(". Calculate",", units=50. Calculate")+"degree of operating leverage","10/7","2","1")
        self.check(managerial,a.replace(". Calculate",", target net income=$45, tax rate=25%. Calculate")+"units for target after-tax income","23","20","22")
        a="Data: actual material price=$4, standard material price=$5, actual quantity used=20. Determine material price variance"
        self.check(managerial,a,"$20 favorable","$20 unfavorable","$10 favorable")
        self.check(managerial,"Data: actual hours=100, standard hours allowed=80, standard wage rate=$6. Determine signed labor efficiency variance","120","-120")
        self.check(managerial,"Data: operating income=$1200, average invested capital=$10000, required return=8%. Calculate residual income","400","800","1200")
        self.check(managerial,"Data: cost pool=$100, total driver=40, used driver=8. Find allocated overhead","20","25","30")
        self.assertIsNone(managerial(a,("20","-20")))
    def test_financial(self):
        def test(data,t,v,w,k):self.check(fin,"Financial data: "+data+". Find "+t,v,w,k)
        test("current assets=$180, current liabilities=$60","current ratio","3","2","1")
        test("cash=$10, marketable securities=$30, receivables=$50, current liabilities=$30","quick ratio","3","2","4")
        test("net income=$100, average equity=$400","return on equity","25%","10%","50%")
        test("net income=$120, preferred dividends=$20, common shares=50","basic earnings per share","2","3","4")
        test("days=360, average inventory=60, cogs=360, average receivables=30, credit sales=360, average payables=20, credit purchases=360","cash conversion cycle","70 days","100 days","40 days")
        test("modified duration=5, yield change=1%, convexity=20","approximate percentage change in bond price","-4.9%","-5%","5%")
        test("mean=10%, risk-free rate=2%, volatility=4%","sharpe ratio","2","4","0.5")
        test("covariance=0.02, market return variance=0.01","beta","2","0.5","1")
    def test_industry(self):
        s="Monopoly model: demand intercept=100, demand slope=2, marginal cost=20. Find "
        self.check(io,s+"equilibrium quantity","20","40","10")
        self.check(io,s+"consumer surplus","400","800","200")
        self.check(io,s+"deadweight loss","400","200","800")
        self.check(io,s.replace(". Find",", fixed cost=50. Find")+"monopoly profit","750","800","400")
        s="Symmetric Cournot model: demand intercept=100, demand slope=2, marginal cost=20, firm count=3. Find "
        self.check(io,s+"total output","30","10","20")
        self.check(io,s+"equilibrium price","40","20","60")
        self.check(io,"Consider a cournot duopoly market with inverse demand p=100-2q and constant marginal cost of 20. Find total output","80/3","40","20")
        self.check(io,"Stackelberg duopoly: demand intercept=100, demand slope=2, marginal cost 1=20, marginal cost 2=20. Find follower output","10","20","5")
        self.assertIsNone(io(s+"total profit",("100","500")))
    def test_sampling(self):
        self.check(sampling,"Data: n=100, sigma=20. Find standard error of the sample mean","2","1","4")
        self.check(sampling,"Data: n=100, p=0.5. Find standard error of proportion","0.05","0.1")
        self.check(sampling,"Data: n=100, sigma=20, confidence=95%, mean=50. Find z confidence interval lower bound","46.08","48","45")
        self.check(sampling,"Data: alpha=5%, test count=4. Find bonferroni adjusted significance level","1.25%","5%","2%")
        self.check(sampling,"Data: cluster size=5, icc=0.2. Find cluster sampling design effect","1.8","1.5","2")
        self.check(sampling,"Stratified sampling model: population stratum sizes=[100,200]; stratum standard deviations=[4,2]; total sample size=20. Find neyman allocation for stratum 1","10","5","15")
    def test_transactions(self):
        s="Transaction schedule: r1(x), w1(x), r2(x), w2(y), c1, c2. "
        self.check(db,s+"Is the schedule conflict serializable","yes","no")
        self.check(db,s+"Is the schedule recoverable","yes","no")
        self.check(db,s+"Is the schedule cascadeless","no","yes")
        self.check(db,s+"Which serial order is conflict-equivalent to the schedule","T1,T2","T2,T1")
        self.check(db,s+"What is the strongest recovery classification","recoverable","cascadeless","strict","nonrecoverable")
        self.check(db,"Schedule: r1(x),w2(x),r2(y),w1(y),c1,c2. Is the schedule conflict serializable","no","yes")
        self.assertIsNone(db("Schedule: r1(x),w2(x). Is the schedule recoverable",("yes","no")))
    def test_forecast(self):
        self.check(forecast,"Simple moving average model: actuals=[1,3,5,9]; window=2. Find next period forecast","7","5")
        self.check(forecast,"Weighted moving average model: actuals=[1,5]; weights in observation order=[1/4,3/4]. Find next forecast","4","3")
        self.check(forecast,"Simple exponential smoothing model: observations=[10,20]; initial forecast=0; alpha=0.5. Calculate next forecast","12.5","10","15")
        self.check(forecast,"Forecast evaluation: actuals=[4,8]; forecasts=[3,6]. Calculate mean absolute percentage error","25%","20%","10%")
        self.check(forecast,"Forecast evaluation: actuals=[4,8]; forecasts=[3,6]. Calculate mean squared error","2.5","1.5","3")
        self.check(forecast,"Price index model: base prices=[2,3]; current prices=[4,3]; base quantities=[3,4]; current quantities=[1,4]. Find laspeyres price index (base 100)","133.3333","120","150")
    def test_binary(self):
        self.check(bit,"Using 8-bit two's complement: encode -5","11111011","00000101","11111101")
        self.check(bit,"Decode 8-bit two's complement bit pattern 11111011","-5","5","251")
        self.check(bit,"In 4-bit two's complement arithmetic: 0111 + 0001. Find signed overflow","yes","no")
        self.check(bit,"In 4-bit two's complement arithmetic: 1111 + 0001. Find carry out","yes","no")
        self.check(bit,"Compute bitwise xor of 1100 and 1010","0110","1110","1000")
        self.check(bit,"Perform an arithmetic right shift of 1011 by 1 bit","1101","0101","0110")
        self.check(bit,"Compute even parity bit for 10101","1","0")
        self.check(bit,"CRC: data=1101; generator=1011. Find crc remainder","001","000","111")
        self.check(bit,"Endianness model: bytes in ascending address order=[0x12,0x34]; byte order=little-endian. Find unsigned integer value","13330","4660")
    def test_data_structures(self):
        s="Linear probing hash table model: table size=5; hash function=k mod 5; keys=[1,6,11]. Find "
        self.check(ds,s+"slot index for key 11","3","1","2")
        self.check(ds,s+"total insertion probes","6","3","4")
        self.check(ds,"Binary search tree model: keys=[3,1,2,6,4]. Find preorder traversal","[3,1,2,6,4]","[1,2,3,4,6]")
        self.check(ds,"Binary search tree model: keys=[3,1,2,6,4]. Find height in edges","2","3","1")
        self.check(ds,"Min-binary heap model: keys=[4,5,1,2]. Find heap array","[1,2,4,5]","[1,2,5,4]")
        self.check(ds,"Insertion sort model: array=[4,3,2,1]. Find number of shifts","6","4","3")
        self.check(ds,"Bubble sort model: array=[3,2,1]. Find array after 1 complete pass","[2,1,3]","[1,2,3]")
    def test_inventory(self):
        self.check(inventory,"Data: demand=1000, production=2000, setup=20, holding=2. Find economic production quantity","200","400","100")
        self.check(inventory,"Data: demand=1000, production=2000, setup=20, holding=2. Find maximum inventory under economic production quantity","100","200","50")
        self.check(inventory,"Data: buy=5, sale=12, salvage=2. Find newsvendor critical ratio","70%","30%","60%")
        self.check(inventory,"Data: mean=100, sd=10, order point=100. Find normal lead-time cycle service level","50%","100%","0%")
        self.check(inventory,"Discrete newsvendor model: demand outcomes=[1,2,3]; probabilities=[1/4,1/2,1/4]; critical ratio=3/5. Find optimal integer order quantity","2","3","1")
