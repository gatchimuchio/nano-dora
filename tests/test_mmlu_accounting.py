# SPDX-License-Identifier: Apache-2.0
"""Synthetic ledger exercises, permutations, changed facts and conflicts."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_accounting import infer


class AccountingTests(unittest.TestCase):
    def expect(self, q, expected, *others):
        proof = None
        for c in permutations((expected,*others)):
            result = infer(q,c)
            self.assertIsNotNone(result,q)
            self.assertEqual(c[result[0]],expected)
            self.assertTrue(result[1].startswith("accounting_"))
            if proof is not None:
                self.assertEqual(proof,result[1:])
            proof = result[1:]
        self.assertIsNone(infer(q, (expected,*others,expected)))
        self.assertIsNone(infer("Not "+q, (expected,*others)))

    def test_inventory_reverses_cogs_order(self):
        q = ("Shop has 4 mugs on hand. Quantity cost per unit inventory, Jan 1 3 $2 "
             "purchase, Feb 2 5 $6 Find inventory value under FIFO.")
        self.expect(q,"$24","$12","$21")
        self.expect(q.replace("FIFO","LIFO"),"$12","$24")
        self.expect(q.replace("FIFO","average cost"),"$18","$24")
        self.assertIsNone(infer(q.replace("4 mugs","9 mugs"),("$24","$36")))
        self.assertIsNone(infer(q.replace("Feb 2","Jan 1"),("$24","$12")))
        self.assertIsNone(infer(q.replace("FIFO","perpetual LIFO"),("$12","$24")))
        self.assertIsNone(infer(q,("$24","24.00")))

    def test_periodic_pool(self):
        q = ("Inventory at July 1 consisted of 4 units at a total cost of $20. Periodic inventory. "
             "Unit cost total cost July 8 6 $10 $60 Shop sold 2 units on July 3 for $70. "
             "What is weighted average cost of goods sold for July?")
        self.expect(q,"$16","$10")
        self.assertIsNone(infer(q.replace("$60","$50"),("$14","$16")))
        self.assertIsNone(infer(q.replace("sold 2","sold 5"),("$40","$25")))

    def test_turnover(self):
        q = "How to compute the inventory turnover rate?"
        c = ("Divide cost of goods sold by average inventory","Divide average inventory by sales")
        self.expect(q,*c)
        self.assertIsNone(infer(q.replace("rate","rate at retail"),c))
        q = ("Inventory turnover is 3 times on cost of goods sold (COGS) of $360. "
             "Ratio changed to 4 times while COGS remains the same.")
        self.expect(q,"$30 is released","$30 is additionally invested")
        self.expect(q.replace("4 times","2 times"),"$60 is additionally invested","$60 is released")

    def test_open_to_buy(self):
        q = ("April 1 inventory of $200, with a planned inventory of $160 for April 30. "
             "Shop plans sales for the month of $140 and $20 in planned markdowns. "
             "It has a $30 commitment to purchase inventory. Find open-to-buy.")
        self.expect(q,"$90","$120")
        self.expect(q.replace("$20 in","$10 in"),"$80","$90")
        self.assertIsNone(infer(q.replace("April 30","May 31"),("$90","$120")))

    def test_budget(self):
        q = ("April budget: sales $300 cost of goods sold 130 merchandise inventory-April 1 10 "
             "merchandise inventory-April 30 40 accounts payable for purchases-April 1 50 "
             "accounts payable for purchases-April 30 20 Compute cash disbursements for April purchases.")
        self.expect(q,"190","160")
        self.expect(q.replace("30 20","30 90"),"120","190")
        self.assertIsNone(infer(q.replace("April purchases","May purchases"),("190","160")))

    def test_partners(self):
        q = ("Partners: Ana invested $6 and Bob invested $4. Profits for the year were $80. "
             "Divide according to initial investments.")
        split = "Ana's share is $48 and Bob's share is $32"
        equal = "Both Ana and Bob receive equal shares"
        self.expect(q,split,equal)
        self.expect(q.replace("$6","$4"),equal,split)
        self.assertIsNone(infer(q.replace("Bob","Ana"),(split,equal)))

    def test_balance(self):
        q = "Prepare a balance sheet: cash, $75; accounts payable, $30; inventory, $48."
        self.expect(q,"Total assets $123","Total assets $93")
        self.expect(q.replace("payable","receivable"),"Total assets $153","Total assets $123")
        self.assertIsNone(infer(q.replace("inventory","other"),("Total assets $123","Total assets $75")))

    def test_allocation(self):
        q = ("Allocate $90 overhead on the basis of square feet. "
             "Department areas are 2 sq. ft. 3 sq. ft. 5 sq. ft.")
        self.expect(q,"$18, $27, $45","$45, $27, $18")
        self.assertIsNone(infer(q.replace("square feet","staff"),("$18, $27, $45","$45, $27, $18")))

    def test_target(self):
        q = ("Selling price is $40. A 25% contribution margin is desired. "
             "Variable selling and distribution costs of $8 per unit apply. "
             "What is target variable manufacturing cost?")
        self.expect(q,"$22","$30")
        self.expect(q.replace("25%","50%"),"$12","$22")
        self.assertIsNone(infer(q.replace("Variable selling","Fixed selling"),("$22","$30")))

    def test_mix(self):
        q = ("Store sells boxes for $9 per unit. Unit variable cost of $5. "
             "They sell one crate for every two boxes sold. Crates have a unit variable cost of $8 "
             "and sell for $10 per unit. Fixed costs are $31. For this sales mix, "
             "how many boxes must be sold to break even?")
        self.expect(q,"8","6")
        self.expect(q.replace("$31","$30"),"6","8")
        self.assertIsNone(infer(q.replace("how many boxes","how many crates"),("8","4")))

    def test_floor(self):
        q = ("Purchased on January 1 at a cost of $80. Useful life of four years "
             "and a salvage value of $30. Depreciate using double-declining balance. "
             "Carrying amount at the end of the second year?")
        self.expect(q,"$30","$20")
        self.expect(q.replace("second","first"),"$40","$30")
        self.expect(q.replace("$30","$10"),"$20","$30")

    def test_accrual(self):
        q = ("Cash-basis figures for month ended June 30. Credit sales of $80. "
             "Collections of $12 relating to June credit sales. Accrued salaries of $50. "
             "How much will income for month ended June 30 increase on the accrual basis?")
        self.expect(q,"$18","$68")
        self.assertIsNone(infer(q.replace("increase","decrease"),("$18","$68")))
        self.assertIsNone(infer(q.replace("to June","to May"),("$18","$68")))

    def test_prepaid(self):
        q = ("On August 30, year 3, a business with a calendar year-end paid $50 for services "
             "performed evenly over a five-month period from September 1, year 3, through January 31, year 4. "
             "It expensed the $50 cash payment in August, year 3, to its services expense account. "
             "It did not record any additional journal entries in year 3. "
             "Find the adjusting journal entry for this prepayment in year 3 financial statements.")
        c = ("Debit prepaid services and credit services expense for $10",
             "Debit services expense and credit prepaid services for $10",
             "Debit prepaid services and credit services expense for $40")
        self.expect(q,*c)
        self.assertIsNone(infer(q.replace("five-month","six-month"),c))
        self.assertIsNone(infer(q.replace("year 4","year 5"),c))
