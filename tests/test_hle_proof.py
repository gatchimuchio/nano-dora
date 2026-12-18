"""Synthetic structured HLE examples. No exam text, labels or IDs are required."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.hle.proof import propose, verify
from prepare_hle_core_inputs import DECLINE_TEXT, parse_options


ASK = "How many surjective functions are there from a set of 5 elements to a set of 3 elements?"
COUNTS = ("60", "120", "150", "180", "243", DECLINE_TEXT)
SMALL = ("0", "1", "2", "3", "4", DECLINE_TEXT)
LOGIC = (r"$p \land \neg p$", "¬p ∨ q", "(p ∧ q) → p", "p ↔ q", "q ∧ (p ∨ q)", DECLINE_TEXT)


class HleExactProofTest(unittest.TestCase):
    def assert_result(self, question, choices, answer):
        proof = propose(question, choices, (), "choice")
        self.assertIsNotNone(proof, question)
        self.assertEqual(choices[proof.index], answer)
        self.assertTrue(verify(question, choices, (), "choice", proof))
        reflected = propose(question, choices[::-1], (), "choice")
        self.assertEqual(reflected, replace(proof, index=len(choices) - 1 - proof.index))
        return proof

    def test_structured_row(self):
        source = ASK + "\n" + "\n".join(f"{chr(65+i)}. {c}" for i, c in enumerate(COUNTS[:-1]))
        body, ordinary, _ = parse_options(source)
        self.assert_result(body, (*ordinary, DECLINE_TEXT), "150")

    def test_all_720_permutations_including_decline(self):
        for choices in permutations(COUNTS):
            self.assert_result(ASK, choices, "150")

    def test_same_operands_distinct_target(self):
        q = "Find the number of {} maps from a 3-element set to a 5-element set."
        choices = ("0", "15", "60", "120", "125", DECLINE_TEXT)
        self.assert_result(q.format("injective"), choices, "60")
        self.assert_result(q.format("onto"), choices, "0")
        self.assert_result(q.format("bijective"), choices, "0")
        self.assert_result(q.format("bijective").replace("5-", "3-"), ("6", *choices), "6")

    def test_brute_force_small_labelled_sets(self):
        for m, n in product(range(1, 6), range(1, 5)):
            sizes = [len(set(images)) for images in product(range(n), repeat=m)]
            for family, value in (("surjective", sizes.count(n)), ("injective", sizes.count(m)),
                                  ("bijective", sizes.count(m) if m == n else 0)):
                question = f"How many {family} maps exist from a {m}-element set to a {n}-element set?"
                options = tuple(str(value + i) for i in (-2, -1, 0, 1, 2)) + (DECLINE_TEXT,)
                self.assert_result(question, options, str(value))

    def test_rectangular_rank_and_nullity(self):
        q = "Let A = [[0,2,4],[0,3,6]]. Find the {} of A."
        self.assert_result(q.format("rank"), SMALL, "1")
        self.assert_result(q.format("nullity"), SMALL, "2")
        for prop in ("trace", "determinant"):
            self.assertIsNone(propose(q.format(prop), SMALL, (), "choice"))

    def test_uniform_sampling_matches_enumerated_histories(self):
        q = ("A box contains 3 red balls and 2 blue balls. 2 balls are drawn uniformly at random "
             "{} replacement. What is the probability that {} {} of them are {}?")
        for mode in ("with", "without"):
            histories = list(product(range(5), repeat=2) if mode == "with" else permutations(range(5), 2))
            for relation, check in (("exactly", int.__eq__), ("at least", int.__ge__), ("at most", int.__le__)):
                for count, color in product(range(4), ("red", "blue")):
                    events = [sum((i < 3) == (color == "red") for i in row) for row in histories]
                    answer = Fraction(sum(check(n, count) for n in events), len(histories))
                    options = tuple(str(answer + i) for i in (-2, -1, 0, 1, 2)) + (DECLINE_TEXT,)
                    self.assert_result(q.format(mode, relation, count, color), options, str(answer))
        simple = q.format("without", "exactly", 1, "red")
        choices = ("3/5", "1", "0", "2/5", "1/2", DECLINE_TEXT)
        for invalid in (simple.replace("2 balls are", "6 balls are"), simple.replace("blue", "red"),
                        simple.replace("of them", "of the drawn marbles"),
                        simple.replace("3 red balls", "3 red marbles"), simple.replace("are red", "are green")):
            self.assertIsNone(propose(invalid, choices, (), "choice"))
        self.assertIsNone(propose(simple, (*choices, "0.6"), (), "choice"))

    def test_bounded_compositions_by_enumeration(self):
        q = ("How many {} integer solutions are there to x + y + z = {}, "
             "where x <= 2, y ≤ 3 and z <= 4?")
        for lower, condition in enumerate(("non-negative", "positive")):
            counts = [sum(row) for row in product(*(range(lower, limit + 1) for limit in (2, 3, 4)))]
            for n in range(11):
                count = counts.count(n)
                options = tuple(str(count + i) for i in (-2, -1, 0, 1, 2)) + (DECLINE_TEXT,)
                self.assert_result(q.format(condition, n), options, str(count))
        uniform = "How many positive integer solutions to x + y = 5 with each variable at most 3?"
        self.assert_result(uniform, SMALL, "2")
        for problem in (uniform.replace("x + y", "x + x"), uniform.replace("3?", "3 modulo 2?"),
                        q.format("positive", 5).replace("x <=", "w <="),
                        q.format("positive", 5).replace("z <=", "x <=")):
            self.assertIsNone(propose(problem, ("5", "6", "7", *SMALL), (), "choice"))

    def test_unordered_set_partitions(self):
        q = "How many partitions of a set of 5 elements into 2 nonempty blocks{} are there?"
        choices = ("0", "5", "10", "15", "30", DECLINE_TEXT)
        self.assert_result(q.format(""), choices, "15")
        self.assert_result(q.format(", each of size at least 2"), choices, "10")
        self.assert_result(q.format(", each of size at least 3"), choices, "0")
        self.assertIsNone(propose(q.format("").replace("nonempty", "labelled"), choices, (), "choice"))

    def test_exact_rational_latex_and_pivot_sign(self):
        q = r"Compute the determinant of $\begin{pmatrix}0&\frac{1}{3}\\2&1\end{pmatrix}$."
        self.assert_result(q, ("2/3", "-2", "0", r"$\frac{-2}{3}$", "1", DECLINE_TEXT),
                           r"$\frac{-2}{3}$")
        self.assert_result("What is the trace of the matrix [[1,0],[2,3]]?", SMALL, "4")
        self.assert_result("Find the determinant of [[1,2],[2,4]].", SMALL, "0")

    def test_propositional_logic_distinct_targets(self):
        q = "Which of the following propositional formulas is {}?"
        self.assert_result(q.format("a tautology"), LOGIC, LOGIC[2])
        self.assert_result(q.format("a contradiction"), LOGIC, LOGIC[0])
        self.assert_result(q.format("unsatisfiable"), LOGIC, LOGIC[0])
        self.assert_result(q.format(r"logically equivalent to $p \to q$"), LOGIC, LOGIC[1])
        self.assert_result(q.format("equivalent to q"), LOGIC, LOGIC[4])
        self.assertIsNone(propose(q.format("satisfiable"), LOGIC, (), "choice"))

    def test_ambiguous_or_unparsed_formula_rejects_entire_set(self):
        q = "Which of the following statements is a tautology?"
        for replacement in ("p | !p", "p → q → r", "p → q ∧ r", "p ∧", "p)", "(", "None", "p ^ p"):
            self.assertIsNone(propose(q, (replacement, *LOGIC[1:]), (), "choice"), replacement)

    def test_reject_tampering(self):
        proof = self.assert_result(ASK, COUNTS, "150")
        for bad in (None, replace(proof, index=1), replace(proof, index=True),
                    replace(proof, facts=("result=150",)), replace(proof, rule="hle.fake")):
            self.assertFalse(verify(ASK, COUNTS, (), "choice", bad))
        self.assertFalse(verify(ASK.replace("5", "6"), COUNTS, (), "choice", proof))

    def test_scope_unsupported_conditions_and_unparsed_candidates(self):
        for q in (ASK[:-1] + " modulo 7?", "Assume unlabeled codomains. " + ASK,
                  ASK.replace("5", "999"), ASK.replace("5", "5²"), ASK.replace("5", "5$"),
                  "Find the rank of [[1,0],[1]].", "Find the rank of [[1,2],[0,2]] over GF(2)."):
            self.assertIsNone(propose(q, COUNTS + SMALL[:-1], (), "choice"))
        for choices in (COUNTS[:-1], COUNTS + (DECLINE_TEXT,), COUNTS + ("150.00",),
                        COUNTS + ("15²",), COUNTS + ("none of the above",), COUNTS + ("1/0",),
                        SMALL, ("150", "151", DECLINE_TEXT)):
            self.assertIsNone(propose(ASK, choices, (), "choice"))
        self.assertIsNone(propose(ASK, COUNTS, ({"本文": "another premise"},), "choice"))
        self.assertIsNone(propose(ASK, COUNTS, (), "score"))


if __name__ == "__main__":
    unittest.main()
