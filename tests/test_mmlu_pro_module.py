import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))

from mmlu_pro_proof import find_proof, verify_proof


class MMLUProProofTests(unittest.TestCase):
    def test_explicit_arithmetic_selects_unique_numeric_choice(self):
        choices = ("310", "323", "340")
        proof = find_proof("What is 17 × 19?", choices)
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 1)
        self.assertEqual(proof.value, "323")
        self.assertEqual(proof.rule, "explicit_arithmetic")
        self.assertTrue(verify_proof("What is 17 × 19?", choices, proof))

    def test_explicit_expression_handles_grouping_and_fractional_answers(self):
        question = "Evaluate (3 + 5) / 4."
        choices = ("1", "2", "3")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index, proof.value), (1, "2"))

    def test_percentage_of(self):
        proof = find_proof("What is 20% of 250?", ("25", "50", "75"))
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index, proof.value), (1, "50"))

    def test_word_sum_and_product(self):
        sum_proof = find_proof("What is the sum of 11 and 22?", ("31", "32", "33"))
        product_proof = find_proof("What is the product of 7 and 8?", ("54", "56", "58"))
        self.assertEqual((sum_proof.index, sum_proof.value), (2, "33"))
        self.assertEqual((product_proof.index, product_proof.value), (1, "56"))

    def test_mean_and_median(self):
        mean_proof = find_proof("What is the mean of 2, 4, and 6?", ("3", "4", "5"))
        median_proof = find_proof("What is the median of 1, 3, 8, and 10?", ("4", "5.5", "8"))
        self.assertEqual((mean_proof.index, mean_proof.value), (1, "4"))
        self.assertEqual((median_proof.index, median_proof.value), (1, "11/2"))

    def test_ambiguous_equivalent_choices_abstain(self):
        self.assertIsNone(find_proof("What is 1 / 2?", ("1/2", "0.5", "1")))

    def test_negative_and_unrelated_prompts_abstain(self):
        self.assertIsNone(find_proof("Which is NOT the answer to 17 + 19?", ("34", "36", "38")))
        self.assertIsNone(find_proof("What is the capital when the year is 17+19?", ("36", "40", "44")))

    def test_non_numeric_choices_and_mixed_units_abstain(self):
        self.assertIsNone(find_proof("What is 2 + 2?", ("four", "five", "six")))
        self.assertIsNone(find_proof("What is 2 + 2?", ("4 m", "5 cm", "6 km")))

    def test_division_by_zero_and_code_like_input_abstain(self):
        self.assertIsNone(find_proof("Evaluate 1 / 0.", ("0", "1", "2")))
        self.assertIsNone(find_proof("What is __import__('os').system('whoami')?", ("0", "1", "2")))

    def test_proof_is_bound_to_question_and_ordered_choices(self):
        question = "Compute 5 + 6."
        choices = ("10", "11", "12")
        proof = find_proof(question, choices)
        self.assertIsNotNone(proof)
        self.assertFalse(verify_proof(question, choices[::-1], proof))
        self.assertFalse(verify_proof(question + " ", choices, proof))
        self.assertFalse(verify_proof(question, choices, replace(proof, index=0)))


if __name__ == "__main__":
    unittest.main()
