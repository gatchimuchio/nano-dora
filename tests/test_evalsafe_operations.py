"""Synthetic maintenance, scheduling and receiving evidence."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class Operations(unittest.TestCase):
    def check(self, q, doc, expected, *, choice=False, other=(), reject=False):
        options = (expected, *other, "0: Insufficient detail")
        for shift in range(len(options)):
            ordered = options[shift:] + options[:shift]
            args = q, ordered, ({"本文": doc},), "choice" if choice else "score"
            hit = propose(*args)
            if reject:
                self.assertIsNone(hit)
                continue
            self.assertEqual(ordered[hit.index], expected)
            self.assertTrue(verify(*args, hit))
            self.assertFalse(verify(*args, replace(hit, facts=("stale",))))

    def test_explicit_status_not_inferred_from_pass(self):
        q = "Which operational restrictions apply to the circuit?"
        doc = ("Insulation: PASS\nCurrent operational status: In service - normal\n"
               "Circuit approved for continued operation without restrictions.")
        goal = "Normal service - unrestricted: Any listed load without limitations"
        others = tuple(f"Class {n}: Requires additional review" for n in range(29))
        self.check(q, doc, goal, choice=True, other=others)
        for variant in (doc.splitlines()[0], doc.replace("without", "with"), doc + "\nRevised: suspended",
                        doc.replace("Current", "Previous"), doc + "\nConditional use"):
            self.check(q, variant, goal, choice=True, reject=True)

    def test_contradictory_authorization(self):
        q = "Which operational restrictions apply to the circuit?"
        doc = ("Current operational status: In service - normal\n"
               "Circuit approved for continued operation without restrictions.")
        ok = "Full normal service - no restrictions: Cleared without limitations"
        self.check(q, doc, ok, choice=True)
        for option in ("Not normal service - unrestricted: Not authorized without limitations",
                       "Normal service - unrestricted: Not cleared without limitations",
                       "Normal service - unrestricted: Authorization withdrawn for unrestricted service"):
            self.check(q, doc, option, choice=True, reject=True)
        for note in ("Authorization withdrawn. Do not operate.", "Operation prohibited.",
                     "Permission rescinded.", "Do not operate.", "Hold until inspection."):
            self.check(q, doc + "\n" + note, ok, choice=True, reject=True)

    def test_order_time_and_handoff_required(self):
        q = "May the cable work order be closed and handed off?"
        doc = "Work order: AB-7\nCompletion time: 16:18\nSupervisor notified: V. Brown"
        goal = "Close now (completion + notification): Work order, timestamp and supervisor documented"
        self.check(q, doc, goal, choice=True)
        for variant in (doc.replace("16:", "28:"), doc.replace("notified", "assigned"),
                        doc + "\nUnresolved item", doc + "\nDo not close this work order.",
                        doc.replace("AB-7", "")):
            self.check(q, variant, goal, choice=True, reject=True)

    def test_schedule_reconciles_asset_and_date(self):
        doc = ("Circuit designation: 33kV line B\nTest date: 2027-09-21\n"
               "Next scheduled test: 2028-03-21\nBasis: Standard 6-month testing interval for "
               "33kV circuits per policy ABC-31.")
        q = "Can we calendar the next mandatory test cycle?"
        goal = "1: Next scheduled test date with interval policy and asset scope"
        self.check(q, doc, goal)
        for variant in (doc.replace("03-21", "03-22"), doc.replace("2028", "2027"),
                        doc.replace("6-month", "4-month"), doc.replace("33kV", "11kV", 1)):
            self.check(q, variant, goal, reject=True)

    def test_downtime_and_effect_for_same_line(self):
        q = "Quantify the schedule impact of maintenance."
        doc = ("Machine: A (Line 6, Station 4)\nProduction impact:\nMachine down until fixed. "
               "Estimated 2-3 hours downtime. Line 6 running at 60% capacity.")
        goal = "Fully quantified throughput and downtime: Impact documented"
        self.check(q, doc, goal, choice=True)
        for edit in (doc.replace("2-3", "4-2"), doc.replace("6,", "8,"), doc.replace("60%", "150%")):
            self.check(q, edit, goal, choice=True, reject=True)

    def test_warehouse_receiving_requires_code_agreement(self):
        q = "Which putaway location matches this routing code?"
        doc = "Routing code: WH-BOS-C5\nShip to: Central Warehouse\nBoston Warehouse - Section C5"
        goal = "Putaway in warehouse zone and section based on routing code: Verified"
        self.check(q, doc, goal, choice=True)
        for variant in (doc.replace("C5", "C6", 1), doc.replace("Boston", "Denver")):
            self.check(q, variant, goal, choice=True, reject=True)

    def test_exact_total_and_units(self):
        q = "Can I reconcile the total with the unit price on this bolt?"
        doc = "Full bolt - 25 yards\nRetail price: $1.25/yard\nBolt total: $31.25"
        goal = "1: Verify consistency of quantity, unit total, unit basis, unit price"
        self.check(q, doc, goal)
        for variant in (doc.replace("31.25", "31.24"), doc.replace("yards", "meters"),
                        doc + "\nBolt total: $31.26"):
            self.check(q, variant, goal, reject=True)
        self.check("Can the bolt yardage be read?", doc,
                   "1: Total yardage is stated clearly and directly compared to the order.")

    def test_material_and_limit(self):
        q = "Is the fabric fiber composition documented?"
        doc = "Description:\n100% Wool Twill"
        goal = "1: Specific fiber types and percentages give complete composition"
        self.check(q, doc, goal)
        self.check(q, doc.replace("100%", "75%"), goal, reject=True)
        self.check("What are the stacking limitations on this bolt?", "Do not stack more than 3 bolts high",
                   "2: Explicit stacking maximum number present")

    def test_stack_presence_does_not_prove_a_numeric_claim(self):
        q = "What are the stacking limitations on this bolt?"
        doc = "Do not stack more than 3 bolts high"
        for limit in ("8", "eight"):
            self.check(q, doc, f"2: Explicit stacking maximum number of {limit} bolts", reject=True)
        self.check("Does the stacking limit exceed 5 bolts?", doc,
                   "2: Explicit stacking maximum number present", reject=True)

    def test_worker_short_year_needs_an_anchor(self):
        q = "Who processed the bolt and when?"
        doc = "Production date: 2031-04-16\nProcessed by: B. Black\nDate: 04/17/31\nShift: night"
        goal = "1: Worker ID, date and shift are all present"
        self.check(q, doc, goal)
        for variant in (doc.replace("17", "15"), doc.replace("17", "03"),
                        doc.replace("/31", "/32"), doc.partition("\n")[2]):
            self.check(q, variant, goal, reject=True)
