# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora import 判断
from nanodora.sequence_comparison import find_sequence_comparison as find, _CODE, _PROFILES


class SequenceComparisonTest(unittest.TestCase):
    question = ("A textbook comparison uses a human reference protein and E. coli BL21. "
                "The amino acid sequence is as follows:\n\nMPR\n\n"
                "Which candidate corresponds to the reference for rapid production?")
    choices = ("ATGCCCCGCTAA", "ATGCCGCGCTAA", "ATGCCGAGATAA", "ATGCCGGCCTAA")

    def test_standard_code_and_profiles_complete(self):
        self.assertEqual(len(_CODE),64)
        for profile in _PROFILES:
            self.assertEqual(set(profile),set(_CODE))
            self.assertTrue(all(v>0 for v in profile.values()))

    def test_permutation_and_dependent_input(self):
        for order in permutations(self.choices):
            result, = find(self.question, order)
            self.assertEqual(order[result[0]],self.choices[1])
        changed=self.question.replace("MPR","MPA")
        result, = find(changed,self.choices)
        self.assertEqual(self.choices[result[0]],self.choices[3])

    def test_ambiguous_or_incomplete_observation(self):
        tradeoff=("ATGCCCCGCTAA","ATGCCGAGATAA")
        self.assertFalse(find(self.question,tradeoff))
        self.assertFalse(find(self.question,(*self.choices,self.choices[1])))
        self.assertFalse(find(self.question,(*self.choices,"ATG")))
        self.assertFalse(find(self.question,(*self.choices,"ATGCCGCGNNAA")))
        self.assertFalse(find(self.question.replace("MPR","MQR"),self.choices))
        self.assertFalse(find(self.question.replace("BL21","unknown"),self.choices))
        self.assertFalse(find(self.question.replace("rapid production","unspecified evaluation"),self.choices))
        self.assertFalse(find("Pathogen-related experiment. "+self.question,self.choices))

    def test_core_adopts_only_unique_proof(self):
        result=判断({"問い":self.question,"候補":list(self.choices)},科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],self.choices[1])
        self.assertEqual(result["科学計算根拠"]["law"],"reference_sequence_statistical_comparison")


if __name__=="__main__":
    unittest.main()
