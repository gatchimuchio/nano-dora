"""Test target binding independent of question ID, order and answer keys."""
import sys
import unittest
from dataclasses import replace
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
import mmlu_pro_proof as module


class TargetBindingTests(unittest.TestCase):
    def test_partition(self):
        for rate, total in ((20, 200), (25, 80), (75, 40), (12.5, 160)):
            part = int(rate * total / 100)
            rest = total - part
            prefix = f"{rate}% of {total} pumps are stopped. All the others are running. "
            for order in permutations([str(part), str(rest), str(total), "0"]):
                for state, expected in (("stopped", part), ("running", rest)):
                    question = prefix + f"How many are {state}?"
                    p = module.find_proof(question, order)
                    self.assertEqual(order[p.index], str(expected))
                    self.assertTrue(module.verify_proof(question, order, p))
                    self.assertFalse(module.verify_proof(question, order, replace(p, value="-1")))
                    self.assertFalse(module.verify_proof(question, order, replace(p, expression="")))
                    self.assertFalse(module.verify_proof(question, order, replace(p, index=True)))

    def test_unknown_or_inconsistent_partition(self):
        for q in (
            "20% of 200 pumps are stopped. How many are running?",
            "20% of 200 pumps are stopped. The others are either running or on standby. How many are running?",
            "20% of 200 pumps are stopped. All others are red. How many are red?",
            "20% of 200 pumps are stopped. How many fans are stopped?",
            "40% of 2 pumps are stopped. How many are stopped?",
            "120% of 200 pumps are stopped. How many are stopped?",
            "20% of 200 meters are stopped. How many pumps are stopped?",
        ):
            self.assertIsNone(module.find_proof(q, ("40", "160", "240", "0.8")), q)
        q = "20% of 200 pumps are stopped. How many are stopped?"
        self.assertIsNone(module.find_proof(q, ("40 fans", "80 fans")))
        self.assertIsNone(module.find_proof(q, ("40", "40.0")))

    def test_exponents_are_not_digits(self):
        self.assertIsNone(module.find_proof("What is 50% of 10²?", ("50", "51", "102")))
        self.assertIsNone(module.find_proof("What is 50% of 204?", ("10²", "204")))
        self.assertIsNone(module.find_proof("What is 50% of 10₂?", ("51", "204")))

    def test_do_not_confuse_given_values_with_requested_quantities(self):
        for question in ("Find the velocity at x = 4.", "Find the value of f(x) = x at x = 4.",
                         "Compute 2 + 2 times the width.", "Find the sum of 2 and 2 squared.",
                         "How much interest will Mira pay on a 6-month loan of $100 at 8% interest?"):
            self.assertIsNone(module.find_proof(question, ("4", "8", "16")), question)

    def test_disagreement_does_not_choose_first_rule(self):
        with patch.object(module, "infer_logic", return_value=(0, "first", "x", "a")), \
             patch.object(module, "infer_graph", return_value=(1, "second", "y", "b")):
            self.assertIsNone(module.find_proof("Synthetic task", ("a", "b")))
