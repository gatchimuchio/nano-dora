import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_finance import infer


class FinanceProofs(unittest.TestCase):
    def check(self,q,c,expected,rule):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual((p[0],p[1]),(expected,"finance_"+rule))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-expected,*p[1:]))

    def test_strip(self):
        q="Consider two 3 year bonds: one has a 8% coupon and sells for 103.00; the other has a 6% coupon and sells for 97.00. What is the price of a 3-year zero-coupon bond."
        self.check(q,("97.0","79.0","103.0"),1,"strip")
        self.check(q.replace("103.00","105.00"),("73.0","79.0","103.0"),0,"strip")
        self.assertIsNone(infer(q.replace("3-year zero","4-year zero"),("73.0","79.0")))

    def test_coupon(self):
        q="Ms. Baker owns four 5(1/2)% coupon bonds, with a par value of $200 each, on which she receives annual interest. On the date that the annual interest falls due, she clips the coupons from the bonds and presents them at her bank for payment. How much does she receive?"
        self.check(q,("$10","$44","$40"),1,"coupon")
        self.check(q.replace("four","five"),("$55","$44","$40"),0,"coupon")
        self.assertIsNone(infer(q,("$44","$44.00","$40")))

    def test_mixed_shares(self):
        q="Mr. Ames owns 20 shares of River common stock paying a dividend of $.50 per share, and 50 shares of its 5% $20 par-value preferred stock. How much in dividends does he receive?"
        self.check(q,("$60","$70","$50"),0,"mixed_shares")
        self.check(q.replace("20 shares","40 shares",1),("$60","$70","$50"),1,"mixed_shares")

    def test_preferred_cost(self):
        q="River Inc.'s $100 par value preferred stock just paid its $5 per share annual dividend. The preferred stock has a current market price of $80 a share. The firm's marginal tax rate (combined federal and state) is 30 percent, and the firm plans to maintain its current capital structure relationship into the future. The component cost of preferred stock to River Inc. would be closest to."
        self.check(q,("5 percent","6.3 percent","7 percent"),1,"preferred_cost")
        self.assertIsNone(infer(q,("6.2 percent","6.3 percent","7 percent")))

    def test_multiplier(self):
        q="Assume that the marginal propensity to consume increased from 0.5 in year 2 to 0.75 in year 3. Based on this information, which of the following is a correct conclusion?"
        c=("From year 2 to year 3, the spending multiplier increased from 2 to 4.","From year 2 to year 3, the spending multiplier increased from 2 to 3.","From year 3 to year 2, the spending multiplier increased from 2 to 4.")
        self.check(q,c,0,"multiplier")
        self.assertIsNone(infer(q.replace("0.75","1.0"),c))

    def test_allocation(self):
        q="River Corporation is going to pay a total dividend of $8,000 for the year. The Corporation has 100 shares of 5%, $100 par value preferred stock outstanding, as well as 1,000 shares of common stock outstanding. Find the dividends per share for each class of stock."
        c=("$5 for preferred stock, $7.50 for common stock","$5 for preferred stock, $8 for common stock","$7.50 for preferred stock, $5 for common stock")
        self.check(q,c,0,"dividend_allocation")
        self.assertIsNone(infer(q.replace("$8,000","$200"),c))

    def test_basis(self):
        q="Baker owned 1000 shares of River Corp. common stock that were purchased in year 1 at $12 per share. In year 4 Baker received a 20% non-taxable dividend of River common stock. In year 5 the stock split 2-for-1. In the current year Baker sold 400 shares. What is Baker's basis in the 400 shares of stock sold?"
        c=("$2,000","2400","$4,800")
        self.check(q,c,0,"stock_basis")
        self.assertIsNone(infer(q.replace("Baker's basis in the 400","Baker's basis in the 500"),c))

    def test_dividend_tax(self):
        q="In corporation XY sales in year 20XX amount to $1,000,000; the cost of goods sold is $400,000; administrative expenses are $100,000; depreciation $200,000; all other expenses are $100,000; retained earnings are $50,000; when the corporation income tax rate is 40%, how much dividend is declared? How much could be declared if the tax rate fell to 30%?"
        self.check(q,("$80,000 and $90,000","$70,000 and $90,000","$70,000 and $80,000"),1,"dividend_tax")


if __name__ == "__main__":
    unittest.main()
