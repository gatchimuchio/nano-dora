# SPDX-License-Identifier: Apache-2.0
"""Generated market contrasts, independent of published exercises."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_markets import infer


class MarketTests(unittest.TestCase):
    def check(self, q, win, *other):
        trace = None
        for c in permutations((win,*other)):
            p = infer(q,c)
            self.assertIsNotNone(p,(q,c))
            self.assertEqual(c[p[0]],win)
            self.assertTrue(p[1].startswith("markets_"))
            if trace:
                self.assertEqual(p[1:],trace)
            trace=p[1:]

    def test_shifts(self):
        q="What happens to equilibrium if the aggregate demand curve shifts to the left?"
        self.check(q,"Price falls and quantity falls","Price rises and quantity falls")
        self.check(q.replace("demand","supply"),"Price rises and quantity falls","Price falls and quantity falls")
        self.check(q+" Assume a vertical aggregate supply curve.",
                   "Price falls and quantity remains unchanged","Price falls and quantity falls")
        self.check("Both aggregate supply and aggregate demand decrease.",
                   "Price is ambiguous, but quantity falls","Price rises, quantity falls")
        self.assertIsNone(infer(q,("Price falls and quantity falls","Quantity falls and price falls")))

    def test_controls(self):
        for instrument in ("floor","ceiling"):
            for position in ("above","below"):
                q=f"The market has a price {instrument} {position} equilibrium."
                answers=["A shortage","A surplus","No change in the quantity of goods demanded or supplied"]
                binding=(position=="above")== (instrument=="floor")
                expected=answers.pop(int(position=="above") if binding else 2)
                self.check(q,expected,*answers)

    def test_fiscal_signs(self):
        q="Which policy is appropriate for an inflationary gap? Fiscal policy real GDP unemployment"
        self.check(q,"Increase taxes. Decrease Increase","Increase taxes. Increase Decrease",
                   "Decrease taxes. Increase Decrease")
        self.check(q.replace("inflationary","recessionary"),"Decrease taxes. Increase Decrease",
                   "Increase taxes. Increase Decrease")
        self.check("Which action would shift the aggregate demand curve to the right?",
                   "A decrease in income taxes","An increase in income taxes")
        self.assertIsNone(infer("Which action would shift the aggregate demand curve to the right?",
                                ("An increase in government spending","A decrease in income taxes")))

    def test_deposit_generation_and_ambiguity(self):
        q="A bank has $800 in checking deposits and is required to reserve $160. Reserve ratio and excess reserves?"
        self.check(q,"20 percent $640 in excess reserves","20 percent $160 in excess reserves")
        self.check(q+" Money multiplier?","20% $640 M = 5","20% $640 M = 4")
        self.assertIsNone(infer(q.replace("$160","$900"),("20 percent $640 in excess reserves","0")))
        for rate in ("4%", "four percent", "4 percent"):
            self.check(f"The reserve requirement is {rate}. The Fed buys $2 million in an open market. "
                       "Effect on the money supply?", "Increase by $50 million","Decrease by $50 million")

    def test_commercial_arithmetic(self):
        self.check("A factory sells parts for $8. Its cost is $3 plus a fixed cost of $100. "
                   "At break even, find units and sales revenue.","20 units and $160","20 units and $100")
        self.check("A worker is paid $5 for each clock sold and a 10% commission on accessories. "
                   "He sells 30 clocks and $500 worth of accessories. Find total income.","$200","$150")
        self.check("A price-taker charges $12. Total cost = 2q^2 + 4q + 2. Find maximum profit.",
                   "6","8","10")

    def test_income_accounts(self):
        q="Reported pretax income was $1200. Ending inventory $400 overstated. Depreciation expense $50 "
        self.check(q+"understated. Correct pretax income?", "$750","$850")
        self.check(q+"overstated. Correct pretax income?", "$850","$750")
        self.check("Consumption $2000, savings $1000, $600 taxes. Find personal income and disposable income.",
                   "Personal income: $3600, disposable income: $3000","Personal income: $3000, disposable income: $2400")
        self.assertIsNone(infer(q+"understated. Correct pretax income?",("$750","$750.00")))

    def test_price_index(self):
        self.check("A basket costs $90 in the base period and $135 in the current period. Consumer price index?",
                   "Equals 150 in the current period", "Equals 50 in the current period")
        self.check("Real GDP per capita grows at 5 percent a year. Time to double?",
                   "14 years","15 years","20 years")

    def test_short_run(self):
        self.check("Which change to market demand curve for labor will shift to the left?",
                   "A decrease in the number of firms","An increase in the number of firms")
        self.check("Which intersection describes marginal cost and average variable cost?",
                   "The minimum of average variable cost","The minimum of marginal cost")
        self.check("The firm is perfectly competitive. Its price is below minimum ATC in the long run.",
                   "Price rises as firms exit the industry","Price falls as firms enter the industry")
        self.assertIsNone(infer("Normal goods always have a feature, except",
                                ("positive income elasticity","negative income elasticity")))


if __name__ == "__main__":
    unittest.main()
