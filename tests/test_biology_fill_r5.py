# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.biology_fill_r5 import find_biology_fill_r5


_STEM = (
    "A cellular regulatory enzyme works as a dimer. In heterozygotes variant Q acts as a dominant-negative allele. "
    "Which effect is most consistent with variant Q?"
)
_OPTIONS = (
    "The altered protein disappears, but the wild-type phenotype is unchanged.",
    "The altered protein inhibits wild-type protein in the mixed complex.",
    "The altered protein gains a new unrelated function.",
    "The altered protein aggregates, with no indication of an effect on its partner.",
)


class DominantNegativeTests(unittest.TestCase):
    def test_association_model_does_not_invent_allelic_damage(self):
        q=_STEM.replace("works as a dimer", "has an oligomerization domain and works as a dimer")
        c=("Normal function", "Protein degradation and loss-of-function of the wild-type allele",
           "Protein aggregation and a loss-of-function phenotype")
        self.assertEqual(find_biology_fill_r5(q,c)[0][:2],(2,"dominant_negative_assembly_phenotype_model"))
        self.assertFalse(find_biology_fill_r5(_STEM,c))

    def test_uses_phenotype_and_is_choice_order_invariant(self):
        (proof,) = find_biology_fill_r5(_STEM, _OPTIONS)
        (reversed_proof,) = find_biology_fill_r5(_STEM, _OPTIONS[::-1])
        self.assertEqual(proof[0], 1)
        self.assertEqual(reversed_proof[0], len(_OPTIONS)-1-proof[0])
        self.assertEqual(proof[1:], reversed_proof[1:])

    def test_does_not_equate_mutant_loss_with_trans_interference(self):
        changed = _OPTIONS[:1] + ("The altered protein is degraded quickly.",) + _OPTIONS[2:]
        self.assertFalse(find_biology_fill_r5(_STEM, changed))
        changed = _OPTIONS[:1] + ("The altered protein does not inhibit wild-type protein.",) + _OPTIONS[2:]
        self.assertFalse(find_biology_fill_r5(_STEM, changed))

    def test_tied_explanations_abstain_and_scope_stays_descriptive(self):
        conflicting = _OPTIONS + ("Inactive dimers contain wild-type subunits.",)
        self.assertFalse(find_biology_fill_r5(_STEM, conflicting))
        self.assertFalse(find_biology_fill_r5(_STEM.replace("variant Q?", "variant T?"), _OPTIONS))
        self.assertFalse(find_biology_fill_r5(_STEM + " The setting is viral infection.", _OPTIONS))
        self.assertFalse(find_biology_fill_r5(_STEM.replace("Which effect", "Which effect is incorrect and"), _OPTIONS))


if __name__ == "__main__":
    unittest.main()
