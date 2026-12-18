"""Independent positive, counterfactual, tie and malformed form cases."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class FormChecks(unittest.TestCase):
    def check(self, q, text, truth):
        choices = ("True: supported", "False: contradicted")
        for order in (choices, choices[::-1]):
            args = q, order, ({"本文": text},), "noul"
            p = propose(*args)
            if truth is None:
                self.assertIsNone(p)
                continue
            self.assertIsNotNone(p, q)
            self.assertEqual(order[p.index].split(":")[0], str(truth))
            self.assertTrue(verify(*args, p))
            self.assertFalse(verify(*args, replace(p, facts=("incorrect",))))

    def test_tally_reconciliation(self):
        q = "Premium grade pieces outnumber standard grade pieces."
        rows = ("Premium grade ... III (3 pcs)\nStandard grade ... II (2 pcs)\n"
                "Below Standard ... I (1 pcs)\nScrap bin ... II (2 pcs)\nTotal pieces sorted: 8")
        self.check(q, rows, True)
        self.check(q.replace("Premium grade", "Below-standard"), rows, False)
        self.check(q, rows.replace("III (3", "II (3"), None)
        self.check(q, rows.replace("sorted: 8", "sorted: 7"), None)
        self.check("The count of below-standard pieces represents less than 12.5% of the lot.", rows, False)
        self.check("More than two quality grades were used to classify pieces within at least one color group.",
                   rows, True)

    def test_mix_and_units(self):
        q = "Does the material composition indicate a blend of multiple fiber types?"
        self.check(q, "70% Wool, 30% Nylon", True)
        self.check(q, "100% Cotton", False)
        self.check(q, "80% Cotton, 30% Linen", None)
        self.check(q, "50% Cotton, 50% Cotton", None)
        self.check("The fabric composition includes synthetic fibers.", "Fiber content: 100% Nylon", True)
        self.check("The bolt contains at least 16 yards of fabric.", "Bolt length: 16 meters", None)
        self.check("The bolt contains at least 16 yards of fabric.", "Bolt length: 15.9 yards", False)
        self.check("Is the yardage on the bolt stated as a whole number?", "Bolt length: 5.5 yards", False)

    def test_item_code(self):
        q = "Does the item code exceed five characters?"
        self.check(q, "Item code: AB-120", None)
        self.check(q, "Item code: AB-1200", True)
        self.check(q, "Item code: AB-12", False)
        self.check(q, "Item code: AB-12\nItem code: AB-1000", None)
        self.check("The item code appears exactly once on the label.", "Item code: AB-12\nSKU AB-12", False)

    def test_tool_identity_and_readings(self):
        self.check("The tool's stock number begins with a letter prefix.", "Tool stock #: 9AS", False)
        self.check("The machine ID contains both letters and digits.", "Machine ID: A-13", True)
        q = "Was the spindle speed during verification testing set above 900 RPM?"
        self.check(q, "Verification:\nSpindle speed: 905 RPM", True)
        self.check(q, "Maintenance:\nSpindle speed: 905 RPM", None)
        self.check(q, "Verification:\nSpeed: 905 RPM\nSpeed: 890 RPM", None)
        q = "Was the wear measured on the tool's flank face greater than 0.1 inches?"
        self.check(q, 'Flank wear 0.100"', False)
        self.check(q, 'Target flank wear 0.025"', None)

    def test_water_and_clock(self):
        self.check("Did the attendant add more than 90 liters of water?", "Water quantity loaded: 100 l", True)
        self.check("Did the attendant add more than 90 liters of water?", "Water quantity loaded: 100 gal", None)
        q = "The completion timestamp is documented down to a precise time-of-day, not just a date."
        self.check(q, "Time completed: 14:11 UTC", True)
        self.check(q, "Time completed: 14:72 UTC", None)
        q = 'Task outcome is marked as "completed" rather than any alternative status.'
        self.check(q, "Task status: ☐ Completed ☒ Deferred", False)
        self.check(q, "Task status: ☑ Completed ☒ Deferred", None)
        self.check(q, "Task status: ☑ Completed ☐ Deferred", True)

    def test_weight_dimensions(self):
        q = "The fuel load accounts for more than half of the difference between empty weight and maximum gross weight."
        body = "Fuel load: 60 kg\nBasic empty weight: 310 kg\nMax gross weight: 425 kg"
        self.check(q, body, True)
        self.check(q, body.replace("425", "430"), False)
        self.check(q, body.replace("425 kg", "425 lbs"), None)
        self.check("The fuel load quantity is expressed in units of weight rather than volume.",
                   "Fuel load: 90 liters", False)
        self.check("The total number of beacon units loaded exceeds five.",
                   "Beacon inventory (7 units, prepared) 3 kg", True)

    def test_batch(self):
        q = "Does the total weight of all individual ingredients listed equal the stated total quantity of sand mixture being prepared?"
        body = ("Batch quantity: 80 kg\nSand composition ratios:\nSand: 76 kg 95%\n"
                "Clay binder: 4 kg 5%\nTotal: 80 kg 100%")
        self.check(q, body, True)
        self.check(q, body.replace("76 kg", "75 kg"), False)
        self.check(q, body.replace("76 kg", "76 lbs"), None)
        self.check(q, body.replace("5%\nTotal", "8%\nTotal"), None)
        self.check("The document identifies the binder type used in the mix.", body, True)
        q = "The mixing sequence instructions list adding water before introducing the binder additive."
        self.check(q, "Mixing procedure:\nAdd water\nAdd clay binder", True)
        self.check(q, "Mixing procedure:\nAdd clay binder\nAdd water", False)
        self.check(q, "Mixing procedure:\nAdd clay binder\nAdd water\nAdd clay binder", None)

    def test_scope_and_units(self):
        q = "Does the document specify the pressure relief valve set pressure as a numeric value?"
        self.check(q, "Pressure relief valve:\nSet point: 33 psi", True)
        self.check(q, "Inlet pressure:\nSet point: 33 psi", None)
        q = "The electrical supply to this system operates at 18 volts or higher."
        self.check(q, "12V supply to drive", False)
        self.check(q, "18V supply to drive", True)
        q = "The checklist records the inspection start time and end time in clock time."
        self.check(q, "Inspection date: June 6\nTime: 23:58 - 23:59", True)
        self.check(q, "Inspection date: June 6\nTime: 23:58 - 00:44", None)

    def test_diagnostics(self):
        q = "The diagnostic time exceeds one hour of labor."
        self.check(q, "Diagnostic time: 65 min", True)
        self.check(q, "Diagnostic time: 60 min", False)
        self.check(q, "Estimated diagnostic time: 70 min", None)
        q = "Battery load test results include cold cranking amp (CCA) measurements."
        self.check(q, "Battery load test: 300 CCA (rated 320 CCA)", True)
        self.check(q, "Battery load test: rated 320 CCA", None)
        doc = "DTC U0012 - Test\nStatus: Pending"
        q = "All retrieved diagnostic trouble codes showed active status rather than stored or pending status."
        self.check(q, doc, False)
        self.check(q, "Status: Pending", None)
        self.check(q, doc.replace("Pending", "Active"), None)
        q = 'At least one diagnostic trouble code has a "pending" or "stored" status designation.'
        self.check(q, doc, True)
        self.check(q, doc.replace("Pending", "Active"), None)
