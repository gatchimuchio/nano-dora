import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_microeconomics import infer

class Microeconomics(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"microeconomics_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_breakeven(self):
        q="Find the break-even point for the cost of production C and the revenue R received for each of the following: (a) C = $2x + $30,R = $5x (b) C = $4x + $30,R = $10x"
        c=("10 units, 5 units","5 units, 5 units","2 units, 8 units")
        self.check(q,c,0,"breakeven")
        self.check(q.replace("$2x + $30","$2x + $15"),c,1,"breakeven")
        self.assertIsNone(infer(q.replace("$5x","$1x"),c))
    def test_marginal(self):
        q="The total cost of producing x items is C(x) = 10 + x^2. What is the average cost if 5 items are made? What is the marginal cost of producing 5 items?"
        c=("Average Cost: $7/unit, Marginal Cost: $10","Average Cost: $9/unit, Marginal Cost: $10")
        self.check(q,c,0,"average_marginal")
        self.check(q.replace("10 +","20 +"),c,1,"average_marginal")
    def test_monopsony(self):
        q="A firm controls the labor market and acts as a monopsonist. The supply curve for workers is given by l = 20w, where l is the number of workers hired and w is their hourly wage. Assume also that firm's labor demand (marginal revenue product) curve is given by l = 100 - 10MRP_l. How many workers will firm hire to maximize his profits?"
        c=("50","25","100")
        self.check(q,c,0,"monopsony")
        self.check(q.replace("100 -","50 -"),c,1,"monopsony")
    def test_cross(self):
        q="You are told that the cross-price elasticity between goods C and D is -1.0. This means that"
        c=("goods C and D are substitute goods.","goods C and D are complementary goods.","goods C and D are independent goods.")
        self.check(q,c,1,"cross_sign")
        self.check(q.replace("-1.0","+0.5"),c,0,"cross_sign")
        self.check(q.replace("-1.0","0"),c,2,"cross_sign")
    def test_revenue(self):
        q="If a business wants to increase its revenue and it knows that the demand price elasticity of its product is equal to 0.5, it should"
        c=("increase price because demand is inelastic","decrease price because demand is elastic","increase price because demand is elastic")
        self.check(q,c,0,"revenue_elasticity")
        self.check(q.replace("0.5","2.0"),c,1,"revenue_elasticity")
        self.assertIsNone(infer(q.replace("0.5","1"),c))
    def test_arc(self):
        q="At Price = 4, quantity demanded, Q_D = 8. At Price = 8, QD = 4. Find the elasticity of demand using a) P = 4, Q_D = 8 as a base b) P = 8, Q_D = 4 as a base c) average values as a base."
        c=("a) demand is inelastic, b) demand is elastic, c) demand is unitarily elastic","a) demand is elastic, b) demand is inelastic, c) demand is unitarily elastic")
        self.check(q,c,0,"arc_elasticity")
        self.assertIsNone(infer(q.replace("as a base b) P = 8","as a base b) P = 9"),c))
    def test_linear_demand(self):
        q="A monopolist can produce at constant average and marginal costs of AC = MC = 4. The firm faces a market demand curve given by Q = 20 - 2P. Calculate the consumer surplus obtained by consumers under perfect competition (where price = marginal cost)?"
        c=("36","16","9")
        self.check(q,c,0,"linear_competitive_surplus")
        self.check(q.replace("MC = 4","MC = 6"),c,1,"linear_competitive_surplus")
        q=q.replace("consumer surplus obtained by consumers under perfect competition (where price = marginal cost)","profit-maximizing price for the firm")
        self.check(q,("7","8","10"),0,"linear_monopoly")
        self.assertIsNone(infer(q.replace("MC = 4","MC = 11"),("7","8","10")))
