# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest
from unittest.mock import patch

from nanodora import 判断
from nanodora.two_site_symmetry import find_two_site_symmetry as find


class FrameTest(unittest.TestCase):
    groups = ("C_{2v}", "D∞h", "C∞v", "Cₛ")
    stem = "M combines with two equivalents of unit P to form adduct Z. Find the point group of Z."

    def test_shape_and_endpoint_exchange(self):
        for frame, group in (("linear AX2", "D∞h"), ("bent AX₂", "C_{2v}"),
                             ("linear AXY", "C∞v"), ("angular ABC", "Cₛ")):
            question = f"What is the point group of a {frame} molecule?"
            for order in permutations(self.groups):
                result, = find(question, order)
                self.assertEqual(order[result[0]], group)

    def test_conditional_geometry(self):
        result, = find(self.stem, self.groups)
        self.assertEqual(result[2], "c2v")
        self.assertIn("multiplicity alone cannot", " ".join(result[-1]))
        linear = self.stem.replace("adduct", "linear adduct")
        self.assertEqual(find(linear, self.groups)[0][2], "d∞h")

    def test_incomplete_or_conflicting(self):
        for replacement in ("excess", "three", "not two"):
            self.assertFalse(find(self.stem.replace("two", replacement), self.groups))
        for bad in (self.stem.replace("of Z", "of Q"), self.stem.replace("unit P", "unit M"),
                    self.stem.replace("adduct", "distorted adduct"),
                    self.stem.replace("Find", "Z is chiral. Find"),
                    self.stem.replace("Find", "U forms product Z. Find")):
            self.assertFalse(find(bad, self.groups))
        for options in (self.groups[1:], (*self.groups, "C₂ᵥ"), (*self.groups, "unknown")):
            self.assertFalse(find(self.stem, options))

    def test_verified_and_rechecked(self):
        query = {"問い": self.stem, "候補": list(self.groups)}
        result = 判断(query, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(result["採用"]["本文"], self.groups[0])
        self.assertEqual(result["科学計算根拠"]["law"], "ideal_two_site_point_group")
        with patch("nanodora.scientific._R8", ()):
            baseline = 判断(query, 科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(baseline.pop("科学計算根拠"))
        self.assertEqual(baseline, 判断(query))
