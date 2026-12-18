"""Independent test sentences. No item labels or dataset access."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_language import infer

P = "Choose the best translation into predicate logic: "
S = "Select the best translation into propositional logic: "


class LanguageTest(unittest.TestCase):
    def check(self, q, answer, *others):
        reference = None
        for options in permutations((answer, *others)):
            p = infer(q, options)
            self.assertIsNotNone(p, q)
            self.assertEqual(options[p[0]], answer)
            self.assertTrue(p[1].startswith("language_"))
            reference = reference or p[1:]
            self.assertEqual(reference, p[1:])

    def test_implication_direction_and_scope(self):
        q = "Mina's arriving is a {} condition for Ren's leaving."
        self.check(S + q.format("necessary"), "R ⊃ M", "M ⊃ R", "~M ⊃ R")
        self.check(S + q.format("sufficient"), "M ⊃ R", "R ⊃ M", "~M ⊃ R")
        self.check(S + q.format("necessary and sufficient"), "M ≡ R", "M ⊃ R", "R ⊃ M")
        self.check(S + q.format("necessary").replace("is a", "is not a"), "~(R ⊃ M)", "~M ⊃ R", "R ⊃ ~M")
        self.check(S + q.format("necessary").replace("arriving", "not arriving"), "R ⊃ ~M", "~(R ⊃ M)", "~M ⊃ R")

    def test_sentential_operators(self):
        self.check(S + "Mia runs only if Lee walks.", "M → L", "L → M", "M ∨ L")
        self.check(S + "Mia runs if Lee walks.", "L → M", "M → L", "M ∨ L")
        self.check(S + "If either Ava runs or Ben wins, then Cal doesn't sing.",
                   "(A ∨ B) ⊃ ~C", "A ∨ (B ⊃ ~C)", "A → B")
        self.check(S + "Mia runs unless Lee walks.", "M ∨ L", "M ∧ L")

    def test_user_key_controls_roles(self):
        key = " (b: Mina; a: Ren; Pxy: x greets y)"
        self.check(P + "Mina greets Ren." + key, "Pba", "Pab", "~Pba")
        self.check(P + "Mina is greeted by Ren." + key, "Pab", "Pba", "~Pab")
        self.check(P + "Mina doesn't greet Ren." + key, "~Pba", "Pba", "Pab")
        self.assertIsNone(infer(P + "Mina greets Ren." + key.replace("b:", "a:"), ("Pab", "Paa")))
        self.assertIsNone(infer(P + "Mina greets Finn." + key, ("Pba", "Pab")))

    def test_preposition_binding(self):
        key = " (a: Arlo; r: Riga; d: Dublin; Fxyz: x flies from y to z)"
        self.check(P + "Arlo flies to Riga from Dublin." + key, "Fadr", "Fard", "Fdra")
        self.check(P + "Arlo flies from Riga to Dublin." + key, "Fard", "Fadr", "Fdra")

    def test_quantifier_binding(self):
        key = " (Dx: x is a doctor; Cx: x is a clinic; Wxy: x works at y)"
        self.check(P + "All doctors work at some clinic." + key,
                   "(∀x)[Dx ⊃ (∃y)(Cy • Wxy)]", "(∀x)[Dx ⊃ (∀y)(Cy • Wxy)]", "Wxy")
        self.assertIsNone(infer(P + "All doctors never work at some clinic." + key,
                                ("(∀x)[Dx ⊃ (∃y)(Cy • Wxy)]", "Wxy")))

    def test_direct_form(self):
        self.check(P + "No frogs are red.", "(∀x)(Fx ⊃ ~Rx)", "~(∀x)(Fx ⊃ Rx)")
        self.check(P + "Not all frogs are red.", "~(∀x)(Fx ⊃ Rx)", "(∀x)(Fx ⊃ ~Rx)")
        self.check(P + "Tara and Victor are happy.", "Ht ∧ Hv", "Ht ∨ Hv")
        self.check(P + "Nora is kind if and only if Brent is either a coach or a mentor.",
                   "Kn ≡ (Cb ∨ Mb)", "Kn ⊃ (Cb ∨ Mb)")

    def test_abstain_on_ambiguity_or_unhandled_clauses(self):
        self.assertIsNone(infer(S+"Amy flies if Art reads.", ("A → A", "A ∨ A")))
        self.assertIsNone(infer(S+"Mia runs if Lee walks.", ("L → M", "L ⊃ M")))
        self.assertIsNone(infer(S+"Mia runs only if Lee walks and Ben is awake.", ("M → L", "L → M")))
        self.assertIsNone(infer(P+"Some frogs never sing.", ("(∃x)(Fx • Sx)", "(∃x)(Fx • Nx)")))
        self.assertIsNone(infer(P+"Not all birds are blue.", ("~(∀x)(Bx ⊃ Bx)", "Bb")))
        self.assertIsNone(infer("Does Joe like wine?", ("Lj", "Wj")))

    def test_direct_consequence_vs_chain(self):
        q = ("Which of the following propositions is an immediate (one-step) "
             "consequence in PL of the given premises?\nP ⊃ Q\nQ ⊃ R\nP")
        self.check(q, "Q", "R", "~Q")
        self.assertIsNone(infer(q, ("Q", "P ⊃ R", "~Q")))
        self.assertIsNone(infer(q + "\n~Q", ("Q", "R", "~Q")))

    def test_priority_of_explicit_question(self):
        q = ("Determine whether the statements are logically equivalent or contradictory. "
             "If neither, determine whether they are consistent or inconsistent.\n")
        self.check(q + "A and ~A", "Contradictory", "Inconsistent", "Both contradictory and inconsistent")
        self.check(q + "~A ⊃ B and A ∨ B", "Logically equivalent",
                   "Both logically equivalent and consistent", "Contradictory")
        self.check(q + "B and A ∨ B", "Neither logically equivalent nor contradictory, but consistent",
                   "Contradictory", "Logically equivalent")

    def test_conditional_extraction(self):
        q = "Identify the antecedent of the following conditional proposition: Rina leaves {} Mark works."
        self.check(q.format("if"), "Mark works.", "Rina leaves.")
        self.check(q.format("only if"), "Rina leaves.", "Mark works.")
        self.assertIsNone(infer(q.format("if and only if"), ("Mark works.", "Rina leaves.")))

    def test_syllogism_and_invalid_converse(self):
        q = "In a conditional syllogism, when the minor premise {} the consequent"
        no = "no valid conclusion can be drawn"
        self.check(q.format("denies"), "the conclusion must deny the antecedent", no)
        self.check(q.format("affirms"), no, "the conclusion must affirm the antecedent")

    def test_reverse_translation_scope_and_key(self):
        q = ("Use the following key to translate the given formula of PL into English sentences.\n"
             "A: Petra writes notes.\nB: Tim reads letters.\n")
        answer = "If Petra writes notes, then Tim doesn't read letters."
        converse = "If Tim doesn't read letters, then Petra writes notes."
        self.check(q + "A ⊃ ~B", answer, converse, "Tim reads letters unless Petra writes notes.")
        self.check(q + "~B ⊃ A", converse, answer)
        self.assertIsNone(infer(q + "A ⊃ ~C", (answer, converse)))
        self.assertIsNone(infer(q + "A ⊃ ~B", (answer, "Petra writes notes only if Tim does not read letters.")))

    def test_agree_with_truth_table_solver_when_both_apply(self):
        import mmlu_logic
        for question, options in (
            ("Which of the following formulas is an immediate consequence of the given premises?\nP → Q\nP",
             ("Q", "~Q")),
            ("Determine whether the statements are logically equivalent or contradictory. "
             "If neither, determine whether they are consistent or inconsistent.\nA and ~A",
             ("Contradictory", "Logically equivalent")),
        ):
            self.assertEqual(infer(question, options)[::3], mmlu_logic.infer(question, options)[::3])
