# SPDX-License-Identifier: Apache-2.0
"""Independently constructed budgets, period changes and inconsistent records."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.budgets import propose


class BudgetTests(unittest.TestCase):
    def check(self, q, body, expected, choices=("True: yes", "False: no"), kind="noul"):
        proof = None
        for order in (choices, choices[::-1]):
            result = propose(q, order, [{"本文": body}], kind)
            if expected is None:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result, q)
            self.assertEqual(order[result.index].partition(":")[0], str(expected))
            self.assertTrue(result.rule.startswith("evalsafe.budgets."))
            self.assertTrue(result.facts[-1].startswith("input_sha256="))
            if proof:
                self.assertEqual(result.facts, proof.facts)
            proof = result
            self.assertIsNone(propose("Not true: " + q, order, [{"本文": body}], kind))

    def test_period(self):
        d = "Forecast period: January 1, 2028 - March 31, 2028"
        q = "Forecast spans exactly three months in one quarter."
        self.check(q, d, True)
        self.check(q, d.replace("March 31", "February 29"), False)
        self.check(q, d.replace("January 1", "January 15"), None)
        self.check(q, d + "\n" + d, None)

    projects = """Project ID Project Name Q1 Forecast % of Total
AA North $200 50%
BB South $200 50%
Project: AA | North
Personnel costs $110
- Staff (2 @ 3 hrs @ $15/hr) $90
- Lead (1 hrs @ $20/hr) $20
Equipment & Instrumentation $80
Contingency reserve (5%) $10
Project total $200
Variance note Q4: actual of $105 vs forecast of $100 (+$5) due to repairs.
Project: BB | South
Contingency reserve (8%) $16
Project total $200
Variance note Q4: forecast of $150 vs actual $120 (-$30) due to delay.
Forecast Assumptions
Contingency reserves: allocated at 5-8% of project direct costs based on risk
Forecast period: January 1, 2028 - March 31, 2028"""

    def test_prior_forecast_and_role_rates(self):
        d = self.projects
        q = "Does the forecast state previous quarter variance in dollars for every project?"
        self.check(q, d, True)
        self.check(q, d.replace("-$30", "+$30"), None)
        self.check(q, d.replace("Q4", "Q3"), None)
        self.check(q, d.replace("Project: AA", "Project: BB"), None)
        rates = "Are hourly rates distinct across roles?"
        self.check(rates, d, True)
        self.check(rates, d.replace("3 hrs", "5 hrs"), None)
        self.check(rates, d.replace("costs $110", "costs $120"), None)

    def test_project_rubric(self):
        q = "How are contingency reserve allocations structured for risk?"
        c = ("Standard: Same for all projects", "Variable: Different contingency rates for projects by risk")
        self.check(q, self.projects, "Variable", c, "choice")
        self.check(q, self.projects.replace("(8%)", "(5%)"), None, c, "choice")
        self.check(q, self.projects, None, c + ("Also: distinct contingency by risk for projects",), "choice")
        self.check(q, self.projects, None, (c[0], "Variable: no different contingency for projects by risk"), "choice")

    dashboard = """Budget variance analysis
YTD actual expenditure: $230
YTD planned expenditure: $200
Variance: +$30 (+15%)
Breakdown by Category:
Handling: $140 (planned: $100) +$40
Cleaning & Disposal: $90 (planned: $100) -$10
Contingency reserve remaining: $500"""

    def test_variance_denominator_and_sign(self):
        q = "Handling cost variance exceeds 35% of budget."
        self.check(q, self.dashboard, True)
        self.check(q.replace("35%", "40%"), self.dashboard, False)
        self.check(q, self.dashboard.replace("+$40", "-$40"), None)
        self.check("Cleaning costs below planned budget?", self.dashboard, True)
        self.check("Cleaning costs above planned budget?", self.dashboard, False)
        q = "Does the report quantify budget variance using both planned spend and actual expenditures?"
        self.check(q, self.dashboard, True)
        self.check(q, self.dashboard.replace("15%", "18%"), None)

    tracker = """Category: Seating - Living Room
Item: Bench
Unit cost: $30
Quantity: 2
Line total: $60
Status: Approved - Order placed 1/4
Budget est.: $56 | Variance: +$4
Seating subtotal: $60
Category: Dining Chairs
Item: Stool
Unit cost: $8
Quantity: 3
Line total: $24
Status: Pending client approval
Budget est.: $33 | Variance: -$9
Dining chairs subtotal: $24
Budget summary - Living & dining areas
Seating - Living Room $60
Dining chairs $24
Total project costs: $84
Original budget allocation: $80
Current total: $84
Remaining budget: -$4
Items pending client approval: 1"""

    def test_estimates_and_authorizations(self):
        d = self.tracker
        self.check("Budget variance for living and dining areas combined shows net savings against original estimated total.",
                   d, True)
        self.check("Net remaining budget surplus after summing committed costs against the total budget.", d, False)
        self.check("Remaining balance is sufficient to cover all items awaiting client approval at estimated costs.", d, False)
        self.check("Most expensive line item costs more than two times the least expensive item.", d, True)
        self.check("Highest priced single line item costs more than three times the cheapest item.", d, False)
        self.check("Are there fewer seating pieces listed for the living area than for the dining area?", d, True)
        self.check("Dining chairs are recorded as multiple separate line items.", d, False)
        self.check("A category level total includes a variance summary comparing estimated and actual costs.", d, False)
        self.check("Separate fields for estimated cost, actual cost, and variance for each line item.", d, True)

    def test_invalid_extension(self):
        q = "Any category where every item exceeded estimated cost?"
        self.check(q, self.tracker, True)
        for old, new in (("Quantity: 3", "Quantity: 4"), ("+$4", "-$4"),
                         ("subtotal: $60", "subtotal: $65"), ("Item: Stool", "Item: Bench")):
            self.check(q, self.tracker.replace(old, new), None)

    training = """Approved annual training budget of $200. Total actual spending through Q2 is $110, representing 55% of the annual budget with six months remaining.
Budget variance by training category
1. Professional Certifications
Annual budget allocation: $100
Q1-Q2 projected: $50
Q1-Q2 actual: $40
Variance: -$10 (20% under budget)
2. Leadership Development
Annual budget allocation: $100
Q1-Q2 projected: $50
Q1-Q2 actual: $70
Variance: +$20 (40% over budget)
Remaining budget availability
Revised year-end forecast
Certifications: $94 (6% under annual budget)
Leadership: $120 (20% over annual budget)
Revised total forecast: $214 (over)
Corrective actions
1. Leadership program capacity planning
Implement waitlist management this month to control enrollment at budgeted levels (25 participants per cohort).
Recommend transferring $5 from Professional Certifications to Leadership Development to cover higher demand.
Conclusion"""

    def test_midpoint_and_forecast(self):
        q = "At the halfway point, total training spend is tracking above annual budget."
        self.check(q, self.training, True)
        self.check(q.replace("above", "below"), self.training, False)
        self.check(q, self.training.replace("$110", "$121"), None)
        q = "Professional certification programs are forecast to finish the year with remaining funds."
        self.check(q, self.training, True)
        self.check(q, self.training.replace("$214", "$215"), None)
        self.check("Is there enough unspent budget in other categories to cover projected leadership overruns through reallocation alone?",
                   self.training, False)
        self.check("Are budget reallocation requests among the corrective actions?", self.training, True)
        q = "Enrollment controls are proposed for the category with the largest unfavorable variance."
        self.check(q, self.training, True)
        self.check(q.replace("unfavorable", "favorable"), self.training, False)

    def test_price_trend(self):
        body = """Budget variance analysis
Transportation cost projections:
- Fuel averaging $4.30/gallon (May avg), up from $4.15 Q1 forecast
- Projecting Q3 fuel surcharge impact of additional $3K-$7K"""
        q = "Do fuel price projections indicate increasing pressure on carrier operating costs?"
        self.check(q, body, True)
        self.check(q.replace("increasing", "decreasing"), body, False)
        self.check(q, body.replace("$4.15", "$4.90"), None)
        self.check(q, body.replace("$3K", "$9K"), None)

    def test_rate_and_volume(self):
        d = self.training.replace("Leadership Development", "Music Training")
        d = d.replace("Variance: +$20", "Participants: 14 vs. 5 projected\n"
                      "Cost per trainee: $5 actual vs. $10 budgeted\nVariance: +$20")
        q = "Music training category is described as cost-inefficient on a per-participant basis relative to its budgeted unit cost."
        self.check(q, d, False)
        self.check(q.replace("inefficient", "efficient"), d, True)
        self.check(q, d.replace("$5 actual", "$12 actual"), None)
        self.check(q, d.replace("14 vs.", "11 vs."), None)

    def test_boundaries(self):
        q = "Does the forecast state previous quarter variance in dollars for every project?"
        self.check(q, self.projects.replace("AA North", "CC West $50 10%\nAA North"), None)
        self.check(q, self.projects.replace("Q1 Forecast", "Q2 Forecast"), None)
        q = "Forecast shows monthly phasing rather than a quarterly total for each project."
        self.check(q, self.projects, False)
        self.check(q, self.projects + "\nFebruary: $100", None)
        q = "Remaining balance is sufficient to cover all items awaiting client approval at estimated costs."
        tracker = self.tracker.replace("$80", "$117").replace("-$4", "$33")
        self.check(q, tracker, True)
        self.check(q, tracker.replace("approval: 1", "approval: 2"), None)
