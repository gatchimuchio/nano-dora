"""Synthetic alternatives and records, including contradictory observations."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class DetailTest(unittest.TestCase):
    def check(self, q, doc, goal, *, other=(), reject=False):
        choices = (goal, "Uncertain: Missing records", *other)
        for order in (choices, choices[::-1]):
            args = q, order, ({"本文": doc},), "choice"
            proof = propose(*args)
            if reject:
                self.assertIsNone(proof, doc)
                continue
            self.assertIsNotNone(proof, q)
            self.assertTrue(proof.rule.startswith("evalsafe.details."))
            self.assertEqual(order[proof.index], goal)
            self.assertTrue(verify(*args, proof))
            self.assertFalse(verify(*args, replace(proof, facts=("tampered",))))
            self.assertIsNone(propose("Which is incorrect? " + q, *args[1:]))
            self.assertIsNone(propose(q + " Also compare 15 units.", *args[1:]))

    def test_named_section_and_endpoints(self):
        doc = "Location: Kitchen service aisle\n(Prep room to Receiving area)"
        q = "Where is the area located according to this sign?"
        assigned = "Named kitchen section: Defined kitchen sub-area, named section"
        landmarks = "Route between landmarks: Between two landmarks"
        self.check(q, doc, assigned, other=(landmarks,))
        self.check(q, doc.replace("Kitchen ", ""), landmarks, other=(assigned,))
        for variant in (doc + "\nLocation: Front office", doc.replace("Prep room", "Receiving area"),
                        doc.replace("service", "closed"), doc + "\nAlso affected: garden"):
            self.check(q, variant, assigned, reject=True)
        self.check(q, doc, assigned.replace("Named", "Not named"), reject=True)
        self.check(q, doc, assigned, other=(assigned.replace("Named", "Specific"),), reject=True)

    def test_location_category(self):
        q = "Which field describes the cable's physical location?"
        doc = "Physical location: East Substation, Yard Section B"
        goal = "Named substation with area: Substation and equipment section"
        other = "Vault orientation: Entry approach"
        self.check(q, doc, goal, other=(other,))
        for variant in (doc.replace(" Section B", ""), doc + "\nRelocated elsewhere.",
                        doc + "\nPhysical location: North campus", doc.replace("East", "Unknown")):
            self.check(q, variant, goal, reject=True)
        self.check(q, doc, goal + " with depth", reject=True)

    def test_mark_types(self):
        doc = ('Physical marking applied:\nBrand: Left shoulder, "LM" pattern applied with hot iron\n'
               'Ear tags: Blue visual tag #12 (right ear), RFID tag #AB-81 (left ear)\n'
               'Animal description:\nColor: Black')
        q = "What identification methods physically marked this animal?"
        hot = "Heated brand and two ear tags: Hot brand with visual and electronic tags"
        cold = "Freeze brand and two ear tags: Cold brand with visual and electronic tags"
        self.check(q, doc, hot, other=(cold,))
        self.check(q, doc.replace("hot", "freeze"), cold, other=(hot,))
        for variant in (doc.replace("left ear", "right ear"), doc.replace("RFID", "unreadable"),
                        doc.replace("hot", "cold or hot"), doc + "\nEar tattoo also applied",
                        doc.replace("Ear tags:", "Previous identification:\nEar tags:")):
            self.check(q, variant, hot, reject=True)
        self.check(q, doc, cold.replace("Cold", "Hot"), reject=True)
        self.check(q, doc, hot + " but no electronic tags", reject=True)

    def test_imperial_metric_agreement(self):
        q = "What is the offset wall run distance before returning parallel?"
        doc = "Offset wall:\nRun: 4'-6\" then return parallel\nNotes:"
        inches = "54 inches or approximately 1350 mm: Segment returns parallel"
        feet = "Four feet or approximately 1200 mm: Offset returning parallel"
        self.check(q, doc, inches, other=(feet,))
        self.check(q, doc.replace("4'-6", "4'-0"), feet, other=(inches,))
        self.check(q, doc, feet, reject=True)
        self.check(q, doc, inches.replace("1350", "600"), reject=True)
        self.check(q, doc.replace("4'-6", "3'-18"), inches, reject=True)
        self.check(q, doc.replace("Run:", "Total run:"), inches, reject=True)
        self.check(q, doc, inches.replace("inches", "yards"), reject=True)

    def test_sample(self):
        q = "What evidence supports this quality complaint to the envelope supplier?"
        doc = ("Incident ref: A16  Date: June 21, 2024\nCausation:\nExamined envelopes from same "
               "carton (Stock #: E-7, Lot: X4) and observed weak adhesive on 20% of test sample "
               "(6 of 30 checked).\nImmediate corrective action:\nReview carton\n"
               "This is the second incident involving Lot X4 stock this week. Recommend supplier "
               "contact regarding adhesive quality issues. Previous incidents: A15 (06/20).")
        goal = ("Quantified trend: Multiple dated incidents and numerical defect rates "
                "provide a pattern for supplier review")
        self.check(q, doc, goal)
        self.check(q, doc.replace("20%","approximately 20%").replace("6 of 30","5 of 26"), goal)
        for variant in (doc.replace("20%", "30%"), doc.replace("6 of 30","9 of 5"),
                        doc.replace("second", "third"), doc.replace("A15", "A16"),
                        doc.replace("06/20", "06/22"), doc.replace("Lot X4", "Lot Y3")):
            self.check(q, variant, goal, reject=True)
        self.check(q, doc, goal + " with 120 incidents", reject=True)

    def test_appointment(self):
        doc = ("Time: 9:40 AM - 10:10 AM (30 min)\nClient: Kim, Sam\n"
               "Service code: SC-17 (Hair - Scissors)\nService price: $35\n"
               "Barber: T. Greene (Station 8)\nService specifications:\n"
               "- No clippers on sides per client request\nAppointment status: Confirmed\nPayment method: Cash")
        q = "How well does this appointment entry support quick scanning of constraints?"
        goal = ("Quick summary: Client, service, time, barber, station, status, price, "
                "payment and constraints visible at a glance")
        self.check(q, doc, goal)
        for variant in (doc.replace("30 min", "20 min"), doc.replace("Cash", "Unknown"),
                        doc + "\nUse clippers", doc.replace("Confirmed", "Tentative")):
            self.check(q, variant, goal, reject=True)

    def test_quantitative_projection(self):
        q = "What evidence supports demand volume projections?"
        doc = ("Demand pattern analysis (based on Q3 technical data):\nVolume trends:\n"
               "- Regional volume tracking 7% below forecast through August\n"
               "- Central throughput projected to reach 995 items/week by September (vs baseline of 1100)\n"
               "Capacity requirements:")
        goal = ("Trend estimate: Observed trends with quantified rates of change "
                "but lack formal confidence bounds")
        self.check(q, doc, goal)
        for variant in (doc.replace("September", "July"), doc.replace("7%", "$7"),
                        doc + "\nConfidence interval exists", doc.replace("995", "unknown")):
            self.check(q, variant, goal, reject=True)
