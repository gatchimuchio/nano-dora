"""Independent synthetic report snippets and counterfactuals."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class LedgerTest(unittest.TestCase):
    def check(self, question, body, expected):
        choices = ("False: contradicted", "True: supported")
        for current in (choices, choices[::-1]):
            args = question, current, ({"本文": body},), "noul"
            result = propose(*args)
            if expected is None:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result, question)
            self.assertEqual(current[result.index].partition(":")[0], str(expected))
            self.assertTrue(verify(*args, result))
            self.assertFalse(verify(*args, replace(result, facts=("bad",))))

    def test_roster(self):
        doc = ("ATTENDANCE ROSTER\nInstructor: Mona Hess\nLocation: Arts, Room 4B\n"
               "Meeting Days/Time: Tue/Thu 10:00-10:25 AM\nAttendance Period: April 1 - April 3, 2025\n"
               "Legend:\nP = Present\nE = Excused Absence\nF = Unexcused Absence\n\n"
               "Student Name | 4/1 | 4/3\nYu, Pat | F | P\nCole, Tal | E | E\nEnrollment Count: 2")
        q = "Did any student accumulate two or more unexcused absences?"
        self.check(q, doc, False)
        self.check(q, doc.replace("E | E", "F | F"), True)
        self.check(q, doc.replace("E | E", "F | ?"), None)
        self.check(q, doc.replace("Enrollment Count: 2", "Enrollment Count: 3"), None)
        self.check("Every scheduled class meeting has an attendance mark recorded.", doc, True)
        self.check("Every scheduled class meeting has an attendance mark recorded.",
                   doc.replace("Tue/Thu", "Tue/Wed/Thu"), None)
        self.check("Is the instructor's name in the administrative header of the roster?", doc, True)
        self.check("Is the instructor's name missing from the administrative header of the roster?", doc, None)

    def test_camera_durations(self):
        q = "Was the setup time for the drone camera under one hour?"
        self.check(q, "Setup time: Track 2min, Drone 57min", True)
        self.check(q, "Setup time: Track 2min, Drone 1hr 5min", False)
        self.check(q, "Setup time: Drone 2min, Drone 3min", None)
        self.check(q, "Setup time: Drone 22sec", None)

    def test_ground_rate_bound(self):
        q = "The frame rate of the ground-based camera exceeded 25 fps."
        doc = ("Setup #1 - Dolly\nCamera: A\nSettings: Raw 30fps, f/2\n"
               "Setup #2 - Crane\nCamera: B\nSettings: Digital 30fps, f/4")
        self.check(q, doc, True)
        self.check(q.replace("25", "30"), doc, False)
        self.check(q, doc.replace("Raw 30", "Raw 15"), None)

    def test_units_and_coordinates(self):
        q = "The angled wall starts before the midpoint."
        doc = "CP-2 @ NE corner = Datum\nTotal run: 10'-0\"\nAngle wall:\nBegins @ 4'-11\" from CP-2"
        self.check(q, doc, True)
        self.check(q, doc.replace("4'-11", "5'-0"), False)
        self.check(q, doc.replace("4'-11", "4'-20"), None)
        self.check(q, doc.replace("from CP-2", "from CP-1"), None)
        q = "The magnetic bearing of the wall is in the southwest quadrant."
        self.check(q, "Wall run: S 58°30' W (magnetic)", True)
        self.check(q, "Wall run: S 58°30' E (magnetic)", False)
        self.check(q, "Wall run: S 58°70' W (magnetic)", None)

    def test_assessment_totals(self):
        q = "The highest individual assessment score exceeded 20 points."
        doc = ("01 | Neil | alpha\nTotal participants: 1\n"
               "No. | Name | A | B | Total Score | Status\n01 | Neil | 10/10 | 10/12 | 20/22 | PASS")
        self.check(q, doc, False)
        self.check(q.replace("20", "15"), doc, True)
        self.check(q, doc.replace("20/22", "21/22"), None)
        self.check(q, doc.replace("10/10", "11/10"), None)
        self.check(q, doc.replace("01 | Neil | alpha", "01 | Dan | alpha"), None)

    def test_receipts(self):
        q = "Is revenue, as the sum of variant totals, consistent with total revenue?"
        doc = ("Merchandise Sales (Direct):\nBlack Variant: 3 units @ $1.20 = $3.60\n"
               "Blue Variant: 4 units @ $0.50 = $2.00\nTotal Sales: 7 units = $5.60")
        self.check(q, doc, True)
        self.check(q, doc.replace("5.60", "6.00"), False)
        self.check(q, doc.replace("1.20", "1.30"), None)
        self.check(q, doc.replace("Blue", "Black"), None)

    def test_reconcile_units(self):
        q = "Inventory reconciliation compares beginning count less distributed and damaged with ending count."
        doc = ("Inventory reconciliation:\nSamples:\nBeginning count: 12 samples\n"
               "Distributed to customers: 7 samples\nEnding count: 4 samples\nDamaged/unsalvageable: 1 samples\n"
               "Cards:\nBeginning count: 12 cards\nDistributed to customers: 12 cards\n"
               "Ending count: 0 cards\nDamaged/unsalvageable: 0\nMerchandise sales (direct):")
        self.check(q, doc, True)
        self.check(q, doc.replace("7 samples", "6 samples"), False)
        self.check(q, doc.replace("7 samples", "7 boxes"), None)

    def test_repair(self):
        q = "The power rating of the drive is expressed in kilowatts rather than horsepower."
        self.check(q, "Model: DC Drive\nRated capacity: 15 HP", False)
        self.check(q, "Model: DX Drive\nRated capacity: 3 kW", True)
        self.check(q, "Model: DX Drive\nRated capacity: 3 volts", None)
        self.check(q, "Model: DX Drive\nRated capacity: 3 kW\nRated capacity: 4 HP", None)

    def test_stock_and_parts(self):
        q = "Structural lumber total linear footage exceeds 18 feet."
        text = "Structural materials:\n4x6 PT lumber: 2 pcs @ 8 ft\n2x3 PT lumber: 1 pc @ 2 ft"
        self.check(q, text, False)
        self.check(q, text.replace("2 pcs", "3 pcs"), True)
        self.check(q, text.replace("2 ft", "2 m"), None)
        q = "Is floor wax exhausted from inventory?"
        self.check(q, "Current inventory status:\nFloor wax - 1/2 gallon left", False)
        self.check(q, "Current inventory status:\nFloor wax - Empty", True)
        self.check(q, "Current inventory status:\nFloor wax - TBC", None)

    def test_incident_scope(self):
        q = "Did the report identify the primary cause as stock rather than machine failure?"
        doc = "Damaged envelope incident report\nPrimary cause is defective envelope stock."
        self.check(q, doc, True)
        self.check(q, doc.replace("envelope incident", "forklift incident"), None)
        self.check(q, doc.replace("Primary", "Secondary"), None)
        q = "The printer model and asset number are listed."
        doc = "Printer Information\nModel: Red 100\nAsset Tag: A-123"
        self.check(q, doc, True)
        self.check(q, doc.replace("A-123", "Unknown"), None)

    def test_camera_presence_does_not_certify_agreement_or_minimum(self):
        doc = ("Setup #1 - Dolly\nCamera: A\nSettings: Raw 15fps, f/2\n"
               "Setup #2 - Crane\nCamera: B\nSettings: Digital 30fps, f/4")
        q = "Does the log record the frame rate for each camera?"
        self.check(q, doc, True)
        self.check(q, doc.replace("30fps", "0fps"), None)
        self.check(q, doc.replace("30fps", "30fps, 24fps"), None)
        self.check(q, doc.replace("Setup #2", "Setup #1"), None)
        for query in ("The frame rate for each camera exceeds 25 fps.",
                      "The log records the same frame rate for each camera.",
                      "The log records matching frame rates for each camera.",
                      "Does the log record a frame rate above twenty fps for each camera?",
                      "The log does not record the frame rate for each camera.",
                      "The frame rate for each camera is lower than 17 fps."):
            self.check(query, doc, None)

    def test_sheeting_is_not_area_coverage(self):
        body = "Weather protection:\n4 mil poly sheeting: 5 ft x 5 ft roll"
        q = "Does the materials list include poly sheeting for weather protection?"
        self.check(q, body, True)
        self.check(q, body.replace("5 ft", "0 ft"), None)
        self.check(q, body.replace("4 mil", "Finishing:\n4 mil"), None)
        for qualifier in (" over 500 square feet", " exceeding 500 sq ft",
                          " covering at least three hundred square feet", " without a second layer"):
            self.check(q[:-1]+qualifier+"?", body, None)
        self.check("Is weather protection sheeting greater than 500 square feet?", body, None)

    def test_reorder_scope(self):
        header = "Depleted items requiring immediate reorder:\n"
        entry = "Trash bags\nCurrent stock: 4 bags"
        q = "Are trash bags listed for immediate reorder?"
        self.check(q, header+entry, True)
        for heading in ("Reserves:", "Back stock", "Notes:", "Inventory:", "Other:",
                        "Excluded goods:", "Remaining equipment"):
            self.check(q, header+"Napkins\nCurrent stock: Empty\n\n"+heading+"\n"+entry, None)
        self.check(q, header+"No "+entry, None)
        self.check(q.replace("trash", "30 trash"), header+entry, None)
        self.check(q.replace("listed", "not listed"), header+entry, None)

    def test_count_words_in_reconciled_sales(self):
        doc = ("Merchandise Sales (Direct):\nRed Variant: 1 units @ $7 = $7\n"
               "Green Variant: 4 units @ $3 = $12\nTotal Sales: 5 units = $19\n"
               "Transaction Batch: R-2")
        breakdown = "Are sales totals broken down by product variant rather than one aggregate total"
        self.check(breakdown + "?", doc, True)
        self.check(breakdown + " for at least three product variants?", doc, None)
        self.check(breakdown + "?", doc.replace("Green", "Red"), None)
        revenue = "Is the sum of variant totals exactly consistent with total revenue"
        self.check(revenue + "?", doc, True)
        self.check(revenue + "?", doc.replace("$19", "$18"), False)
        self.check(revenue + " above $100?", doc, None)
        single = "Are recorded promotional sales linked to a single transaction batch (one batch ID)"
        self.check(single + "?", doc, True)
        self.check(single + "?", doc + "\nTransaction Batch: R-9", None)
        self.check(single + " with exactly two sales?", doc, None)

    def test_counts_keep_comparison_orientation(self):
        q = "The number of door openings equals or exceeds the number of window openings"
        door = "Door opening\nW: 3'-0\""
        window = "Window opening\nW: 4'-0\""
        doc = "\n".join((door, window, window))
        self.check(q + ".", doc, False)
        self.check(q + ".", doc + "\n" + door, True)
        self.check(q + " by at least one.", doc, None)
        self.check(q.replace("door", "other").replace("window", "door").replace("other", "window"), doc, None)

    def test_combined_entry_refers_to_document_structure(self):
        doc = ("Materials - Siding and Trim:\nSiding panels: 4 pcs\n\nStructural materials:\n"
               "2x4 PT lumber: 5 pcs @ 7 ft")
        q = ("The requisition provides separate structural and exterior materials "
             "rather than grouping both under one entry")
        self.check(q + ".", doc, True)
        self.check(q + " for every one of three buildings.", doc, None)
        self.check(q + ".", doc.replace("Structural materials:", "Other:"), None)
