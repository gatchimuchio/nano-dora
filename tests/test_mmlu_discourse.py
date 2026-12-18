# SPDX-License-Identifier: Apache-2.0
"""Counterfactual, binding and permutation checks for introductory logic."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_discourse import infer


class DiscourseTests(unittest.TestCase):
    def check(self, question, options, winner=None):
        evidence = None
        for choices in permutations(options):
            result = infer(question, choices)
            if winner is None:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result)
            self.assertEqual(choices[result[0]], winner)
            if evidence is None:
                evidence = result[1:]
            self.assertEqual(evidence, result[1:])

    def test_active_passive_and_alpha_equivalence(self):
        prefix = "Choose the best translation into predicate logic. Some musicians "
        key = ". (Mx: x is a musician; Kx: x is kind; Px: x is a person; Axy: x assists y)"
        a = "(∃x)[(Kx • Px) • (∃y)(My • Axy)]"
        b = "(∃x)[(Kx • Px) • (∃y)(My • Ayx)]"
        free = "(∃x)[(Kx • Px) • (∃y)(My • Axz)]"
        passive = prefix + "are assisted by kind people" + key
        self.check(passive, [a, b, free], a)
        self.check(prefix + "assist kind people" + key, [a, b, free], b)
        self.check(passive, [a, "(∃x)(∃y)[(Mx • (Ky • Py)) • Ayx]"])
        self.check(passive.replace("Some", "All"), [a, b])
        self.check(passive.replace("are", "are never"), [a, b])

    def test_ternary_roles(self):
        question = ("Select the best translation into predicate logic. Some students borrow books from libraries. "
                    "(Sx: x is a student; Tx: x is a book; Lx: x is a library; Bxyz: x borrows y from z)")
        a = "(∃x)(Sx • (∃y)(Ty • (∃z)(Lz • Bxyz)))"
        b = a.replace("Bxyz", "Bxzy")
        self.check(question, [a, b], a)
        self.check(question.replace("books from libraries", "libraries from books"), [a, b], b)
        self.check(question.replace("from libraries", "at libraries"), [a, b])

    def test_restricted_scope(self):
        question = ("Select the best reading with the following translation key: "
                    "Ax: x is an artist Tx: x is a teacher Oxy: x is older than y "
                    "(∀x)[Ax ⊃ (∃y)(Ty • Oxy)]")
        a = "Every artist is older than some teacher."
        b = "Some teacher is younger than every artist."
        c = "No artist is older than any teacher."
        self.check(question, [a, b, c], a)
        self.check(question.replace("(∃y)(Ty • Oxy)", "(∀y)(Ty ⊃ ~Oxy)"), [a, b, c], c)
        self.check(question.replace("older", "younger"), [a, b, c])

    def test_condition(self):
        q = "Select the best translation into predicate logic: Ada is calm only if Bob is early."
        a, b, c = "Ca ⊃ Eb", "Eb ⊃ Ca", "Ca ≡ Eb"
        self.check(q, [a, b, c], a)
        self.check(q.replace("only if", "if"), [a, b, c], b)
        self.check(q.replace("only if", "if and only if"), [a, b, c], c)
        self.check(q.replace("calm", "not calm"), [a, b, c])
        self.check(q.replace("is calm", "plays cello"), [a, "Pa ⊃ Eb"])

    def test_scope(self):
        q = "Which of the given formulas of PL is the best symbolization of the following sentence? "
        self.check(q+"Everybody admires Jules, or not.", ["A ∨ ~A", "A ∧ ~A"], "A ∨ ~A")
        self.check(q+"Ada plays neither chess nor darts.", ["~(C ∨ D)", "~(C ∧ D)"], "~(C ∨ D)")
        self.check(q+"Ada plays neither chess nor darts.", ["~(C ∨ D)", "~C ∧ ~D"])

    def test_mechanism_direction(self):
        q = "Which fallacy assumes that what is true of the whole is also true of each part?"
        names = ["Division", "Composition", "Appeal to force"]
        self.check(q, names, "Division")
        self.check(q.replace("the whole is also true of each part", "each part is also true of the whole"),
                   names, "Composition")
        self.check(q.replace("is also", "is not"), names)
        self.check("Which fallacy threatens a person to gain agreement?", names, "Appeal to force")
        self.check("Which fallacy threatens a person to gain sympathy?", names)

    def test_mechanism_description(self):
        q = "The false analogy fallacy is"
        a = "Drawing a conclusion from a comparison of things that are too dissimilar."
        b = a.replace("too dissimilar", "almost identical")
        self.check(q, [a, b], a)
        self.check(q, [b, "Repeating a conclusion without supporting it."])

    def test_disjunction(self):
        q = "A valid disjunctive syllogism has a major premise that"
        opts = ["contains two or more alternatives", "contains three or more alternatives"]
        self.check(q, opts, opts[0])
        self.check(q.replace("major", "minor"), opts)


if __name__ == "__main__":
    unittest.main()
