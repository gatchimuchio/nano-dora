import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.evalsafe.group_ledger import count_ledger,allocations,resolve
from modules import combined

TALLY="""---ITEM GROUPS---
BLUE:
  First grade ... IIII II (7 pcs)
  Second grade ... III (3 pcs)
  Below standard ... I (1 pcs)
RED:
  First grade ... IIII IIII (10 pcs)
  Second grade ... IIII (4 pcs)
  Below standard ... II (2 pcs)
TOTAL PIECES COUNTED: 27
"""
ALLOC="""OPTION X: Provider X
OPTION Y: Provider Y
----------
MONTHLY COST (Employee + Employer)
----------
Option X: $120/month (Employee: $30 | Employer: $90) — 75% employer contribution
Option Y: $200/month (Employee: $40 | Employer: $160) — 80% employer contribution
----------
"""
class GroupLedger(unittest.TestCase):
    def test_consistent_encoding(self):
        a=count_ledger(TALLY)
        self.assertIsNotNone(a)
        self.assertEqual(a.total,27)
        self.assertEqual(a.aggregate("label"),{"first grade":17,"second grade":7,"below standard":3})
        self.assertEqual(a.aggregate("group"),{"blue":11,"red":16})
        for b in [TALLY.replace("27","28"), TALLY.replace("(7 pcs)","(8 pcs)").replace("27","28"),
                  TALLY.replace("RED:","BLUE:"),TALLY.replace("Below standard ... II","Undefined row ... nonsense"),TALLY.replace("---ITEM GROUPS---","Notes:")]:
            self.assertIsNone(count_ledger(b))
    def test_queries(self):
        self.assertTrue(resolve("First-grade pieces are recorded as more numerous than second-grade pieces.",TALLY)[0])
        self.assertFalse(resolve("The first-grade count is recorded as exactly 18 pieces.",TALLY)[0])
        self.assertTrue(resolve("The total piece count across all categories and grades is documented on the tally sheet.",TALLY)[0])
        self.assertFalse(resolve("The total count of below-standard pieces across all color groups represents less than 5% of the entire incoming lot.",TALLY)[0])
        self.assertIsNone(resolve("The first-grade count is recorded as exactly 18 pieces after inspection.",TALLY))
        self.assertIsNone(resolve("The third-grade count is recorded as exactly 18 pieces.",TALLY))
    def test_allocation_complete(self):
        rows=allocations(ALLOC)
        self.assertEqual(len(rows),2)
        q="For each option, the employer subsidy is expressed as a percentage in addition to dollar amounts."
        self.assertTrue(resolve(q,ALLOC)[0])
        self.assertIsNone(resolve(q,ALLOC.replace("80%","75%")))
        self.assertIsNone(resolve(q,ALLOC.replace(" — 80% employer contribution","")))
        self.assertIsNone(resolve(q,ALLOC.replace("OPTION Y: Provider Y","OPTION Z: Provider Z")))
        self.assertIsNone(resolve(q,ALLOC.replace("$160","$150")))
        self.assertIsNone(resolve(q.replace("employer","employee"),ALLOC))
    def test_bound_evidence_and_choice_order(self):
        q="The first-grade count is recorded as exactly 17 pieces."
        c=("false: The count is not 17","true: The count is 17")
        m=({"本文":TALLY},)
        p=combined.propose(q,c,m,"noul")
        self.assertIsNotNone(p)
        self.assertEqual(p.index,1)
        self.assertTrue(combined.verify(q,c,m,"noul",p))
        self.assertFalse(combined.verify(q,c,({"本文":TALLY+"\nupdated"},),"noul",p))
        rev=combined.propose(q,c[::-1],m,"noul")
        self.assertEqual(rev.index,0)
        self.assertTrue(combined.verify(q,c[::-1],m,"noul",rev))

if __name__=="__main__":unittest.main()
