# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora import 判断
from nanodora.observation_scope import find_observation_scope as choose


class ObservationScopeTest(unittest.TestCase):
    stem = ("The visible marker is soluble mCherry. The observer asks about overlap with the green channel. "
            "Which observation requires the fewest assumptions?")
    claims = ("Red signal colocalizes with the green signal", "No green fluorescence",
              "Cytoplasmic localisation of red signal", "Membrane localization of the red signal")

    def test_permutations(self):
        for p in permutations(self.claims):
            proof, = choose(self.stem, p)
            self.assertEqual(p[proof[0]], self.claims[2])
            self.assertEqual(proof[2], "red")
            self.assertIn("conditional", " ".join(proof[-1]))

    def test_swap_roles(self):
        def swap(s):
            return (s.lower().replace("mcherry","gfp").replace("red", "tmp")
                    .replace("green","red").replace("tmp","green"))
        swapped=tuple(map(swap,self.claims))
        (row,)=choose(swap(self.stem),swapped)
        self.assertEqual(row[2],"green")
        self.assertEqual(swapped[row[0]],swap(self.claims[2]))

    def test_ambiguity(self):
        for extra in ("No red signal", "Nuclear localization of red signal",
                      self.claims[2], "Something else", "Nuclear localization of green signal"):
            self.assertFalse(choose(self.stem,self.claims+(extra,)))
        for change in ("already observed overlap", "prior to the first frame", "nuclear localization"):
            self.assertFalse(choose(change + ". " + self.stem, self.claims))

    def test_question_scope(self):
        for q in (self.stem.replace("overlap","colour"),self.stem.replace("green","red"),
                  self.stem.replace("mCherry","unknown"), self.stem.replace("soluble","targeted"),
                  self.stem.replace("fewest","most"), self.stem+" Why did this fail?"):
            self.assertFalse(choose(q,self.claims))

    def test_verified_api(self):
        out=判断({"問い": self.stem, "候補": list(self.claims)},科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(out["状態"],"COMMIT")
        self.assertEqual(out["採用"]["本文"],self.claims[2])
        self.assertEqual(out["科学計算根拠"]["law"],"first_visible_single_channel_distribution")
