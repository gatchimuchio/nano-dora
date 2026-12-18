"""Synthetic arithmetic, predicate, contradictory record and unit checks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.metrics import propose


class MetricsTest(unittest.TestCase):
    def check(self, q, body, expected, kind="noul", choices=("True: yes", "False: no")):
        facts = None
        for order in (choices, choices[::-1]):
            proof = propose(q, order, ({"本文": body},), kind)
            if expected is None:
                self.assertIsNone(proof)
            else:
                self.assertIsNotNone(proof, q)
                self.assertEqual(order[proof.index].partition(":")[0], str(expected))
                if facts:
                    self.assertEqual(facts,proof.facts)
                facts = proof.facts

    def test_balance(self):
        doc = """Fiscal quarter ended 2024-03-31
Account balances as of 2024-03-31
Assets
Current assets:
Cash $18.00
Inventory $12.00
Total current assets $30.00
Fixed assets:
Land $34.00
Machinery $6.00
Total fixed assets $40.00
Total assets $70.00
Liabilities
Current liabilities:
Bills $4.00
Wages $6.00
Total current liabilities $10.00
Long-term liabilities:
Bank loan $12.00
Bonds $8.00
Total long-term liabilities $20.00
Total liabilities $30.00
Equity
Common stock $15.00
Retained earnings $25.00
Total equity $40.00
Total liabilities & equity $70.00
Variance notes:"""
        q = "Long-term debt obligations represent more than half of total liabilities."
        self.check(q,doc,True)
        self.check(q.replace("half","70%"),doc,False)
        self.check(q.replace("represent","do not represent"),doc,None)
        self.check(q.replace("Long-term","Short-term"),doc,None)
        self.check(q,doc.replace("Inventory $12","Inventory $13"),None)
        self.check(q,doc.replace("as of 2024-03-31","as of 2024-04-30"),None)
        q = "Current assets and fixed assets include separate subtotals that sum to total assets?"
        self.check(q,doc,True)
        self.check(q.replace("separate","no separate"),doc,None)
        self.check(q.replace("assets and","liabilities and"),doc,None)
        self.check(q.replace("assets?", "expenses?"),doc,None)
        score = ("1: Clearly labeled totals and layout make balance reconciliation unambiguous",
                 "9: Figures absent")
        s = "Check that the balance sheet balances and assets reconcile to liabilities plus equity."
        self.check(s,doc,1,"score",score)
        self.check(s.replace("balances","never balances"),doc,None,"score",score)
        self.check(s,doc,None,"score",("1: Missing "+score[0][3:],score[1]))

    def test_expenses(self):
        doc = """Revenue summary
Gross sales revenue $100.00
Other income $20.00
Total revenue $120.00
Less: Returns & allowances ($2.00)
Sales discounts ($3.00)
Net revenue $115.00
Expenditure breakdown
Cost of goods sold $50.00
Freight $10.00
Gross margin $55.00
Operating expenses:
Rent & facility costs $5.00
Wages $12.00
Total operating expenses $17.00
Net operating income $38.00
Other income/(expense):
Interest expense ($3.00)
Gain on asset disposal $1.00
Net other expense ($2.00)
Net income before taxes $36.00
Account balances as of 2025-06-30"""
        q = "Multiple separate revenue streams each supplied at least 17% of total revenue."
        self.check(q,doc,False)
        self.check(q.replace("17%", "16%"),doc,True)
        self.check(q,doc.replace("($3.00)", "$3.00"),None)
        self.check(q.replace("each supplied", "each failed to supply"), doc, None)
        self.check(q.replace("total revenue", "net income"), doc, None)
        sale = "Were gains recognized from asset disposals in this quarter?"
        self.check(sale, doc, True)
        self.check(sale.replace("this", "last"), doc, None)
        self.check(sale.replace("gains", "no gains"), doc, None)
        self.check(sale.replace("asset", "property tax"), doc, None)
        choices = ("Cents: All monetary amounts use exactly two decimal places",
                   "Whole units: No cents shown")
        q = "Evaluate decimal consistency of monetary amounts across the expense breakdown sections."
        self.check(q,doc,"Cents","choice",choices)
        self.check(q,doc.replace("$50.00","$50"),None,"choice",choices)
        self.check(q,doc.replace("$17.00","$12.00"),None,"choice",choices)

    def test_products(self):
        doc = ("Labor allocation\nClassification Employee ID Hours Worked Hourly Rate Extended\n"
               "Painter A-3 3.5 $4.00 $14.00\nLabor subtotal: $14.00\n"
               "Materials consumed\nItem description Quantity Unit Unit Cost Extended\n"
               "Blue Paint 6 pails EA $12.00 $72.00\nMaterials subtotal: $72.00\nEquipment & tool usage")
        q = "Are hourly pay rates listed for the job classifications?"
        self.check(q,doc,True)
        self.check(q,doc.replace("3.5","4.0"),None)
        self.check(q.replace("hourly","weekly"), doc, None)
        self.check(q.replace("listed", "never listed"), doc, None)
        self.check(q.replace("job","equipment"), doc, None)
        self.check("Every employee has an employee ID and a job classification.", doc, True)
        q = "Materials tracking includes blue paint consumption exceeding 6 pails during the reporting period."
        self.check(q,doc,False)
        self.check(q.replace("6","5"),doc,True)
        self.check(q.replace("pails","boxes"),doc,None)
        self.check(q,doc.replace("$72","$81"),None)
        self.check(q.replace("the reporting period", "the previous reporting period"), doc, None)

    def test_sorting(self):
        doc = ("Sorting tally sheet\nWorker: K. Kay #318 Date: May 14, 2025\n"
               "Shift: Day (7:30 AM - 2:30 PM) Time completed: 1:50 PM\nSignature: K. Kay")
        q = "Sorting was finished in one shift on a single day."
        self.check(q,doc,True)
        self.check(q,doc.replace("1:50","3:50"),None)
        self.check(q.replace("one shift", "two shifts"), doc, None)
        self.check(q.replace("was finished", "was not finished"), doc, None)
        self.check(q.replace("Sorting", "Dispatch"), doc, None)
        self.check(q,doc.replace("Signature: K.","Signature: C."),None)

    def test_leave_scope(self):
        from datetime import date, timedelta
        entries = ["Pay period: 06/01/2025 - 06/14/2025", "Employee: Poe, Jae Emp ID: Z1"]
        for offset in range(14):
            stamp = date(2025,6,1) + timedelta(days=offset)
            info = ("Sick leave 8 hrs PTO code: SL" if offset in (1,2) else
                    "0800-1600 8 hrs (Cashier) Break: 1200-1230")
            entries.append(stamp.strftime("%a %m/%d ")+info)
        doc = "\n".join(entries+["Supervisor certification:"])
        q = "Does the sheet show that any worker took paid sick leave on successive days in the pay period?"
        self.check(q,doc,True)
        self.check(q,doc.replace("Sick leave","Vacation").replace("SL","VAC"),False)
        self.check(q,doc.replace("06/03", "06/04"),None)
        self.check(q,doc.replace("SL","VAC"),None)
        self.check(q.replace("the pay period", "the prior pay period"), doc, None)
        self.check(q.replace("paid sick leave", "unpaid leave"), doc, None)
        self.check(q.replace("any worker", "no worker"), doc, None)
        self.check(q.replace("sick leave", "vacation"), doc, False)
        self.check("Does the sheet list the number of paid time off hours used on every PTO day?", doc, True)
        self.check("Every shift record lists start time, end time and total hours.", doc, True)
