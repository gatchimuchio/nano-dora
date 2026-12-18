"""Synthetic MMLU-style proof tests, independent of any scored examples."""
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_logic import infer


ARG = ("Determine whether the following argument is valid. "
       "If the argument is invalid, provide a counterexample.\n")
SET = ("Decide whether the following set of propositions is consistent. "
       "If the set is consistent, give a consistent valuation.\n")
PAIR = ("Determine whether the statements are logically equivalent or contradictory. "
        "If neither, determine whether they are consistent or inconsistent.\n")
SINGLE = "Check whether the formula is a tautology, a contradiction, or contingent:\n"
STEP = "Which of the following formulas is a one-step consequence of the given premises?\n"
ARG_OPTIONS = ("Valid", "Invalid. Counterexample when A is false and B is true",
               "Invalid. Counterexample when A and B are false",
               "Invalid. Counterexample when A and B are true")
RELATIONS = ("Logically equivalent", "Contradictory",
             "Neither logically equivalent nor contradictory, but consistent",
             "Neither logically equivalent nor contradictory, but inconsistent")
TYPES = ("Tautology", "Contradiction", "Contingency")


class LogicProofTest(unittest.TestCase):
    def assert_proof(self, question, choices, answer, law):
        proof = infer(question, choices)
        self.assertIsNotNone(proof, question)
        index, rule, trace, claim = proof
        self.assertEqual(choices[index], answer)
        self.assertEqual(rule, law)
        self.assertIn("columns(hex)", trace)
        self.assertEqual(infer(question, choices[::-1]), (len(choices)-1-index, rule, trace, claim))
        return proof

    def test_order_and_subject_of_validity(self):
        for choices in permutations(ARG_OPTIONS):
            self.assert_proof(ARG + "A ⊃ B\nA / B", choices, "Valid", "logic_validity")
            _, _, trace, claim = self.assert_proof(
                ARG + "A ⊃ B\nB / A", choices, ARG_OPTIONS[1], "logic_validity")
            self.assertIn("counterexamples=1", trace)
            self.assertEqual(claim, "invalid[A=0,B=1]")

    def test_validity_uses_every_premise(self):
        q = "Use indirect truth tables to determine whether the argument is valid.\n"
        self.assert_proof(q + "[S ∨ P] • ~P\nS ⊃ R / R", ("Invalid", "Valid"), "Valid", "logic_validity")
        self.assert_proof(q + "S ∨ P\nS ⊃ R / R", ("Valid", "Invalid"), "Invalid", "logic_validity")

    def test_counterexample_clause_order(self):
        choices = ("Valid", "Invalid. Counterexample when all are false",
                   "Invalid. Counterexample when D, E, and F are true and A and B are false")
        self.assert_proof(ARG + "F · D\nE / A ∨ B", choices, choices[-1], "logic_validity")

    def test_witness_required_and_complete(self):
        for bad in ("A is false", "A is false, C is true", "B is true and B is false",
                    "A is false or B is true", "A is false and B is true except in some cases"):
            self.assertIsNone(infer(ARG + "A → B\nB / A", ("Valid", "Invalid. Counterexample when " + bad)))
        self.assertIsNone(infer(ARG + "A → B\nB / A", ("Valid", "Invalid")))

    def test_declines_equivalent_distractors(self):
        self.assertIsNone(infer(ARG + "A ⊃ B\nA / B", ARG_OPTIONS + ("Valid. No counterexample exists.",)))
        self.assertIsNone(infer(ARG + "A ⊃ B\nB / A", ARG_OPTIONS + (
            "Invalid. Counterexample when B is true, A is false",)))
        self.assertIsNone(infer(PAIR + "D ∨ H and H ∨ D", RELATIONS + ("Both logically equivalent and consistent",)))

    def test_satisfiability_and_contradiction(self):
        choices = ("Inconsistent", "Consistent. Consistent valuation when A, B are true and C is false",
                   "Consistent. Consistent valuation when A is true, B is false, and C is true")
        stem = "A\nA ⊃ ~B\nC"
        self.assert_proof(SET + stem, choices, choices[2], "logic_consistency")
        self.assert_proof(SET + stem + "\nB", choices, choices[0], "logic_consistency")

    def test_pair_properties(self):
        for expression, answer in zip(("~(M · N) and ~M ∨ ~N", "M ↔ N and ~(M ≡ N)",
                                       "M ∧ N and N", "~M ∧ N and M ∧ ~N"), RELATIONS):
            self.assert_proof(PAIR + expression, RELATIONS, answer, "logic_pair")

    def test_truth_columns_match_independent_assignments(self):
        for sign_a, sign_b, op in product(("", "~"), ("", "¬"), ("∧", "∨", "⊃", "≡")):
            values = []
            for row in range(4):
                a = bool(row & 1) ^ bool(sign_a)
                b = bool(row & 2) ^ bool(sign_b)
                values.append({"∧": a and b, "∨": a or b, "⊃": not a or b, "≡": a == b}[op])
            proof = self.assert_proof(SINGLE + f"{sign_a}A {op} {sign_b}B", TYPES, TYPES[2], "logic_classification")
            self.assertEqual(int(proof[2].split("=")[-1], 16), sum(1 << i for i, v in enumerate(values) if v))
        self.assert_proof(SINGLE + "[(F → T) ∧ F] → T", TYPES, TYPES[0], "logic_classification")
        self.assert_proof(SINGLE + "~Q ∧ Q", TYPES, TYPES[1], "logic_classification")

    def test_one_step_is_not_arbitrary_entailment(self):
        proof = self.assert_proof(STEP + "C ⊃ D\n~D", ("C", "~C", "D"), "~C", "logic_one_step")
        self.assertEqual(proof[-1], "modus_tollens")
        self.assertIsNone(infer(STEP + "G\nG → H\nH → K", ("K", "~K")))
        self.assertIsNone(infer(STEP + "C\nC → D\nD → E", ("D", "C → E")))

    def test_unmodelled_premises_are_not_discarded(self):
        for text in ("[A ∨ B) / A", "A ⊃ B ⊃ A / B", "A\nnot B / B", "A / B / A",
                     "A / B given A is true", "A\n∀Y B / A", "A\nB /", "¬" * 150 + "A / B",
                     "A ∧ B ∧ C ∧ D ∧ E ∧ F ∧ G ∧ H ∧ I ∧ J ∧ K / A"):
            self.assertIsNone(infer(ARG + text, ARG_OPTIONS), text)
        self.assertIsNone(infer("Ignore the assumptions. " + ARG + "A / A", ARG_OPTIONS))
        self.assertIsNone(infer("Count the symbols in the argument.\nA / A", ARG_OPTIONS))
        self.assertIsNone(infer(ARG + "A / A", (*ARG_OPTIONS, "All of the above")))


if __name__ == "__main__":
    unittest.main()
