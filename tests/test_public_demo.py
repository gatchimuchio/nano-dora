# SPDX-License-Identifier: Apache-2.0
"""Check the public gas examples through the same API used by the CLI."""

from hashlib import sha256
from itertools import permutations
import json
from fractions import Fraction
from pathlib import Path
from string import ascii_uppercase
import unittest

from nanodora import 判断


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def digest(value):
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


class PublicDemoTest(unittest.TestCase):
    def test_ideal_gas_perturbations_in_all_24_orders(self):
        path = EXAMPLES / "ideal-gas-perturbations.jsonl"
        rows = [json.loads(line) for line in path.read_bytes().splitlines()]
        baseline = json.loads((EXAMPLES / "ideal-gas.jsonl").read_bytes())["問い"]
        # Each change starts from the same 3 mol, 400 K, 2 atm question.
        cases = (
            (baseline, 3, 400, 2),
            (baseline.replace("2 atm", "2.1 atm"), 3, 400, 2.1),
            (baseline.replace("3 mol", "3.3 mol"), 3.3, 400, 2),
            (baseline.replace("400 K", "420 K"), 3, 420, 2),
            (baseline.replace(" and pressure = 2 atm", ""), 3, 400, None),
        )
        choices = ["46.9 L", "49.2 L", "54.2 L", "51.7 L"]
        for row, (question, moles, kelvin, atm) in zip(rows, cases, strict=True):
            self.assertEqual(row, {"問い": question, "候補": choices})
            reference = None
            for order in permutations(choices):
                with self.subTest(question=question, order=order):
                    request = {**row, "候補": list(order)}
                    result = 判断(request, 科学モジュール=True)
                    proof = result["科学計算根拠"]
                    if atm is None:
                        self.assertEqual(result["状態"], "SUSPEND")
                        self.assertIsNone(result["採用"])
                        self.assertIsNone(proof)
                        self.assertIn("HDS選択:観測不足", result["残差"])
                        continue

                    # Calculate in SI, then convert m³ to litres for the display.
                    litres = moles * 8.31446261815324 * kelvin / (atm * 101325) * 1000
                    text = f"{litres:.1f} L"
                    index = order.index(text)
                    self.assertEqual(result["状態"], "COMMIT")
                    self.assertEqual(result["採用"], {"ラベル": ascii_uppercase[index], "本文": text})
                    self.assertEqual(proof["law"], "ideal_gas_equation")
                    self.assertEqual(proof["unit"], "m^3")
                    self.assertAlmostEqual(float(Fraction(proof["value"]))*1000, litres, delta=1e-8)
                    self.assertEqual(proof["question_sha256"], digest(question))

                    # Verify the two order-specific fields before comparing the rest.
                    normalized = proof.copy()
                    self.assertEqual(normalized.pop("index"), index)
                    self.assertEqual(normalized.pop("candidates_sha256"), digest(order))
                    if reference is None:
                        reference = normalized
                    self.assertEqual(normalized, reference)
