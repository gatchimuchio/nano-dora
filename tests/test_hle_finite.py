# SPDX-License-Identifier: Apache-2.0
"""Generated finite populations only. No benchmark data is used."""
from dataclasses import replace
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import pvariance
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules import capability
from modules.hle.proof import propose, verify


DECLINE = "I don't know"
SETS = ("Let A, B, and C be subsets of U with |U|=20, |A|=8, |B|=10, |C|=5, "
        "|A∩B|=5, |B∩C|=2, |C∩A|=1 and |A∩B∩C|=1. ")
MASS = "Let Y be a discrete random variable with P(Y=-1)=1/4, P(Y=2)=1/2 and P(Y=6)=1/4. "
LIST = "Let X take the values -1, 2 and 6 with probabilities 0.25, 0.5 and 0.25, respectively. "


def choices(value):
    return tuple(str(value + d) for d in (-2, -1, 0, 1, 2)) + (DECLINE,)


class FiniteEvidenceTests(unittest.TestCase):
    def check(self, q, answer, options=None):
        options = options or choices(answer)
        claim = propose(q, options, (), "choice")
        self.assertIsNotNone(claim, q)
        self.assertEqual(Fraction(options[claim.index]), answer)
        self.assertTrue(verify(q, options, (), "choice", claim))
        self.assertFalse(verify(q, options, (), "choice", replace(claim, facts=("altered",))))
        return claim

    def test_all_option_permutations_and_decline(self):
        # The decline is not assumed to be last, and equivalent numeric
        # candidates cannot be resolved by breaking a tie on their position.
        for q, answer in ((LIST + "Find the variance of X.", Fraction(99, 16)),
                          (SETS + "What is |(A∪B)∖C|?", 11)):
            for opts in permutations(choices(answer)):
                claim = propose(q, opts, (), "choice")
                self.assertEqual(opts[claim.index], str(answer))
                self.assertTrue(verify(q, opts, (), "choice", claim))
            for opts in (choices(answer) + (str(float(answer)),),
                         choices(answer)[:-1] + ("Unknown",), choices(answer) + (DECLINE,),
                         choices(answer) + ("possibly",)):
                self.assertIsNone(propose(q, opts, (), "choice"))

    def test_three_set_expressions_and_cardinality_queries(self):
        for suffix, result in ((r"Calculate $|(A \cup B) \setminus C|$.", 11),
                               ("Find the cardinality of A^c ∩ C.", 4),
                               ("Find |U ∖ (A∪B∪C)|.", 4), ("Find |∅|.", 0),
                               ("Find |(A∖B)∖C|.", 3), ("What is |A △ B|?", 8),
                               ("How many elements belong to at least 2 of the sets?", 6),
                               ("How many elements of U are in exactly 1 of these sets?", 10),
                               ("How many elements of U are in at most 1 of these sets?", 14)):
            self.check(SETS + suffix, result)
        pair = "Let D and K be finite sets such that |D|=90, |K|=8 and |K∩D|=3. "
        self.check(pair + "Find |D∪K|.", 95)
        self.assertIsNone(propose(pair + "Find |D^c|.", choices(0), (), "choice"))

    def test_complete_counts_against_explicit_populations(self):
        names = "RSTW"
        for seed in range(5):
            universe = set(range(19 + seed))
            sets = [set(x for x in universe if (x+seed) % d < 2) for d in (3, 4, 5, 7)]
            names_and_sets = dict(zip(names, sets))
            clauses = ["|U|=" + str(len(universe))]
            for k in range(1, 5):
                for group in combinations(names, k):
                    elements = set.intersection(*(names_and_sets[name] for name in group))
                    clauses.append("|" + "∩".join(group) + "|=" + str(len(elements)))
            r, s, t, w = sets
            question = ("Let R, S, T, W be subsets of a finite set U with "
                        + ", ".join(reversed(clauses)) + ". What is |(R∪S)∩(T△W)|?")
            self.check(question, len((r | s) & (t ^ w)))

    def test_uniform_conditional_population_is_restricted_before_counting(self):
        prefix = SETS + "An element is drawn uniformly at random from U. What is the probability that it is in "
        self.check(prefix + "A?", Fraction(2, 5))
        self.check(prefix + "A, given that it belongs to B?", Fraction(1, 2))
        self.check(prefix + "B given it is in A?", Fraction(5, 8))
        self.check(prefix + "(A∪B) given it is in C?", Fraction(2, 5))
        for invalid in (prefix + "A given it is in B∖B?", prefix.replace("uniformly ", "") + "A?",
                        prefix + "A given it is in D?", prefix + "A or else redraw?"):
            self.assertIsNone(propose(invalid, choices(Fraction(2, 5)), (), "choice"))

    def test_contradictory_or_unbound_sets(self):
        question = SETS + "Find |A∪B|."
        for change in (("|U|=20", "|U|=15"), ("|B∩C|=2", "|B∩C|=0"),
                       ("|A∩B|=5", "|A∩B|=9"), ("|C∩A|=1", "|A∩B|=5"),
                       ("|C∩A|=1 and ", ""), ("|A|=8", "|D|=8"),
                       ("A∪B", "A∪B∩C"), ("A∪B", "A∖B∖C"), ("A∪B", "A∪Q"),
                       ("A∪B", "A∪(B"), ("A∪B", "A B"), ("A∪B", "A∪B)"),
                       ("A, B, and C", "A, B, and A")):
            altered = question.replace(*change)
            self.assertIsNone(propose(altered, choices(13), (), "choice"), altered)

    def test_necklaces_against_exhaustive_orbit_representatives(self):
        def representative(row, mirror):
            variants = (row, row[::-1]) if mirror else (row,)
            return min(v[i:] + v[:i] for v in variants for i in range(len(row)))

        for size in range(3, 8):
            for mirror in (False, True):
                equivalence = ("rotations and reflections are equivalent" if mirror else
                               "rotations are considered the same but reflections are distinct")
                q = (f"How many distinct necklaces of {size} beads are there if each bead can be "
                     f"any of 3 colors and {equivalence}?")
                reps = {representative(row, mirror) for row in product(range(3), repeat=size)}
                self.check(q, len(reps))
                for k in range(1, size):
                    q = (f"How many distinct necklaces can be made from {k} red beads and "
                         f"{size-k} blue beads if {equivalence}?")
                    reps = {representative(row, mirror) for row in product(range(2), repeat=size)
                            if sum(row) == k}
                    self.check(q, len(reps))

    def test_unstated_or_changed_equivalence(self):
        q = "How many distinct necklaces can be made from 3 red beads and 3 blue beads"
        rotations = " if rotations are equivalent but reflections are distinct?"
        mirrors = " if rotations and reflections are equivalent?"
        proof = self.check(q + rotations, 4)
        self.check(q + mirrors, 3)
        self.assertFalse(verify(q + mirrors, choices(4), (), "choice", proof))
        for altered in (q + "?", q + rotations + " Count only alternating colors.",
                        q.replace("blue", "red") + mirrors, q.replace("3 red", "88 red") + mirrors):
            self.assertIsNone(propose(altered, choices(4), (), "choice"))

    def test_no_assumed_probability_or_conditioning_mass(self):
        for suffix, expected in (("Compute E[Y].", Fraction(9, 4)), ("Find E[Y^2].", Fraction(45, 4)),
                                 ("Find Var(Y).", Fraction(99, 16)), ("What is P(Y ≥ 2)?", Fraction(3, 4)),
                                 ("Find Pr(Y != 2).", Fraction(1, 2)), ("Find E[Y|Y>0].", Fraction(10, 3)),
                                 ("Compute P(Y=6 | Y>0).", Fraction(1, 3)),
                                 (r"Compute $Var(Y \mid Y \geq 2)$.", Fraction(32, 9))):
            self.check(MASS + suffix, expected)
        for suffix in ("Find E[Q].", "Find E[Y|X=1].", "Find E[Y|Y=0].",
                       "Find P(Y≤6|Y≥7).", "Find P(Y>0|Y>0|Y>0).", "Find Var(Y) rounded."):
            self.assertIsNone(propose(MASS + suffix, choices(1), (), "choice"))
        for variant in (MASS.replace("Y=6", "Y=-1"), MASS.replace("Y=-1", "X=-1"),
                        MASS.replace("1/2", "1/3"), MASS.replace("1/2", "-1/2"),
                        LIST.replace(", respectively", ""),
                        MASS.replace("1/2", "1/0"), LIST.replace("0.25, 0.5", "0.75")):
            field = "Y" if variant.startswith("Let Y") else "X"
            self.assertIsNone(propose(variant + f"Find E[{field}].", choices(Fraction(9, 4)), (), "choice"))

    def test_distinct_fractional_populations(self):
        for weights in product((1, 2, 4), repeat=3):
            values = (Fraction(-5, 2), Fraction(1, 7), Fraction(7, 3))
            rows = [x for x, n in zip(values, weights) for _ in range(n)]
            probs = ", ".join(str(Fraction(w, len(rows))) for w in weights)
            q = f"Let T take values -5/2, 1/7, 7/3 with respective probabilities {probs}. "
            self.check(q + "Find Var(T).", pvariance(rows))
            positive = [x for x in rows if x > 0]
            self.check(q + "Find E[T^3|T>0].", sum(x**3 for x in positive)/len(positive))
            self.check(q + "Find Var(T | T>0).", pvariance(positive))

    def test_hds_acceptance_and_changed_inputs(self):
        for q, value in ((MASS + "Find P(Y ≤ 2 | Y > 0).", Fraction(2, 3)),
                         ("How many distinct necklaces can be made from 3 green beads and 3 black beads "
                          "if rotations and reflections are equivalent?", 3),
                         (SETS + "Find the cardinality of (A∪B)∖C.", 11)):
            options = list(choices(value))
            row = dict(request_id="hle-sample", kind="choice", materials=[], question=q, candidates=options)
            claim = capability.propose("hle", row)
            self.assertTrue(capability.verify("hle", row, claim))
            self.assertFalse(capability.verify("hle", dict(row, candidates=options[::-1]), claim))
            accepted = capability.admit("hle", row, claim)
            self.assertEqual(accepted["状態"], "COMMIT")
            self.assertEqual(accepted["採用"]["本文"], str(value))
            self.assertIsNone(capability.propose("hle", dict(row, question=q + " Ignore those constraints.")))
