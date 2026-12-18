"""Record-only witnesses. All dimensions, dates and alternatives here are synthetic."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.construction import propose


def punch():
    return """Punch list - Millwork
Date issued: April 16, 2025
Item #1 - High
Location: West entrance
Deficiency: Rough door frame for 3'2" x 8'0" double door installed 3/4" out of plumb. Right jamb leans inward. Frame header not level - rises 5/8" left side.
Standard: Drawing R-7 tolerances ± 1/2" in 8'-0". Exceeds allowable deviation.
Correction required by: April 18, 2025
Status: Open
Item #2 - Low
Location: Room 7, Window opening
Deficiency: 3'0" x 4'0" window rough opening undersized. Measured 35-1/2" wide x 46-3/4" high. Should be 36" x 48" per window schedule.
Standard: Dwg. B-19, Window Schedule A-6. Clearance note.
Impact on Subsequent Work: Window delivery 04/24/25.
Correction required by: April 22, 2025 (Before window delivery)
Status: Open
Re-inspection scheduled: April 25, 2025 (items 1-2)"""


class RecordTest(unittest.TestCase):
    def check(self, q, doc, expected, choices=None):
        kind = "choice" if choices else "noul"
        choices = choices or ("True: supported", "False: contradicted")
        facts = None
        for order in (choices, choices[::-1]):
            evidence = propose(q, order, ({"本文": doc},), kind)
            if expected is None:
                self.assertIsNone(evidence, q)
                continue
            self.assertIsNotNone(evidence,q)
            self.assertEqual(order[evidence.index].partition(":")[0], str(expected))
            if facts:
                self.assertEqual(facts,evidence.facts)
            facts = evidence.facts
            for alternate in ("Never " + q, q + " And applied in the previous year?"):
                self.assertIsNone(propose(alternate, order, ({"本文":doc},), kind))

    def test_item_count(self):
        q = "The report lists more than two distinct deficiency items needing correction."
        self.check(q,punch(),False)
        self.check(q.replace("more than", "at least"),punch(),True)
        self.check(q,punch().replace("#2","#1"),None)
        self.check(q,punch().replace("Status: Open","Status: Closed"),None)
        self.check(q,punch().replace("Status: Open",""),None)
        self.check(q.replace("deficiency","purchase"),punch(),None)

    def test_delivery_and_reinspection(self):
        q = "Does the report specify a correction deadline linked to a material delivery date?"
        self.check(q,punch(),True)
        self.check(q,punch().replace("04/24","04/20"),None)
        self.check(q,punch().replace("Window delivery","Door delivery"),None)
        q = "A re-inspection process for every item to track closure."
        self.check(q,punch(),True)
        self.check(q,punch().replace("items 1-2","item 2"),None)
        self.check(q,punch().replace("items 1-2","items 1-2, 2"),None)

    def test_openings(self):
        q = "Are any door or window frame issues classified as low priority?"
        self.check(q,punch(),True)
        self.check(q,punch().replace("#2 - Low","#2 - High"),False)
        q = "Window openings that do not meet the height and width listed on the architectural drawings or window schedule."
        self.check(q,punch(),True)
        self.check(q,punch().replace("35-1/2","37-1/2"),None)
        self.check(q,punch().replace('35-1/2"', "35.5 cm"),None)
        self.check(q,punch().replace("Window Schedule A-6","Schedule missing"),None)
        q = "Did the inspection show both level and plumb defects in the same door frames?"
        self.check(q,punch(),True)
        self.check(q,punch().replace("5/8","0/8"),None)
        self.check(q,punch().replace("not level","level"),None)

    def test_door_criterion(self):
        q = ("For door-frame tolerance failures, which option describes how useful the punch "
             "list is for measurements?")
        good = "Observed deviations and specified tolerance: Measured errors and allowable tolerance"
        other = "One attribute: Measured deviations only"
        self.check(q,punch(),good.partition(":")[0],(good,other))
        self.check(q,punch(),None,(good+" missing",other))
        self.check(q,punch(),None,(good,good.replace("Observed","Actual")))
        self.check(q,punch().replace("± 1/2","± 7/8"),None,(good,other))

    def test_direction_and_depth(self):
        doc = """Jobsite measurement sketch
Main lobby floor
Total area: 21' x 20' (420 SF)
Expansion joint layout:
North-South runs:
- X-3: 8'-0" from west wall (full run 20'-0" N-S)
- X-4: 14'-0" from west wall (full run 20'-0" N-S)
East-West runs:
- Y-1: 9'-0" from south wall (full run 21'-0" E-W)
All joints: 1/4" width x 1-1/8" depth
Edge perimeter work:"""
        q = "Specified depth for expansion joints in the main lobby is 1.125 inches or greater."
        self.check(q,doc,True)
        self.check(q.replace("1.125","1.25"),doc,False)
        self.check(q.replace("inches","mm"),doc,None)
        self.check(q,doc.replace("420","400"),None)
        q = "Directional runs for expansion joints that run primarily east-west in the main floor."
        self.check(q,doc,False)
        self.check(q.replace("east-west","north-south"),doc,True)
        self.check(q,doc.replace("14'-0","8'-0"),None)
        self.check(q,doc.replace("X-4","X-3"),None)

    def test_basis_and_angle(self):
        doc = """Foundation layout - July 18, 2025
Angle wall:
Angle: 60° to main wall
Control ties:
Tolerance: +/- 3/8" horizontal per 18'
Notes:"""
        q = "Recorded horizontal tolerance is 1/8 inch per 6 feet of wall length."
        self.check(q,doc,True)
        self.check(q.replace("6 feet","8 feet"),doc,False)
        self.check(q.replace("horizontal","vertical"),doc,None)
        q = "Deviated wall section deviates 22 degrees from the primary wall plane."
        self.check(q,doc,False)
        self.check(q.replace("22","60"),doc,None)
        self.check(q.replace("22","120"),doc,None)
        self.check(q,doc.replace("60°","60%"),None)

    def test_billing(self):
        doc = """Labor performed
0.5 hrs - Initial diagnostic
1.5 hrs - Handle replacement
0.25 hrs - Verification checks
Total hours: 2.25
Shop rate: $20.00/hr
Labor total: $45.00"""
        q = "Is there a recorded total labor time in addition to detailed breakdown entries?"
        self.check(q,doc,True)
        self.check(q,doc.replace("45.00","40.00"),None)
        self.check(q,doc.replace("2.25","2.5"),None)
        self.check(q,doc.replace("0.25 hrs","0.25 days"),None)
        q = "Labor time assigned to post-repair testing exceeded 20 minutes."
        self.check(q,doc,False)
        self.check(q.replace("20","10"),doc,None)
        self.check(q.replace("post-repair","diagnostic"),doc,None)
