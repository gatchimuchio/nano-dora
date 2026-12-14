# SPDX-License-Identifier: Apache-2.0
import unittest

from minidora.科学専門能力_行列 import 解決 as legacy_matrix
from minidora.科学専門能力_確率統計 import solve_mean_free_path_added_scattering

from nanodora.typed_laws import find_typed_laws


class TypedLawsTest(unittest.TestCase):
    matrix_question = (
        'In quantum mechanics, consider matrices X = (0,-1,0;1,0,0;0,0,0) '
        'and Y = (1,0,0;0,0,0;0,0,0). Identify an expression that remains a quantum state.'
    )
    matrix_choices = (
        'e^X Y e^{-X} is a quantum state', '-Y is a quantum state',
        '2Y is a quantum state', 'X is a quantum state',
    )
    rate_question = (
        'An electron beam travels through a model material with mean free path lambda1. '
        'A new statistically independent positive scattering rate is added, with all existing rates and '
        'the speed unchanged. What is the relation of the new mean free path lambda2 to the old one?'
    )
    rate_choices = ('lambda1=lambda2', 'lambda1<lambda2', 'lambda2<lambda1', 'No conclusion')

    def test_restores_legacy_non_numeric_matrix_result(self):
        old = legacy_matrix(self.matrix_question, self.matrix_choices)
        self.assertIsInstance(old.value, str)
        ((index, law, value, evidence),) = find_typed_laws(self.matrix_question, self.matrix_choices)
        self.assertEqual((index, law, value), (old.index, old.解決器, old.value))
        self.assertIn('generator=X', evidence)

    def test_matrix_candidate_matches_whole_ordered_expression(self):
        answers = ('exp(-X) Y exp(X)', r'\(\exp(X)\,Y \exp(-X)\)',
                   'exp(X)Yexp(X)', 'exp(x)Yexp(-x)')
        self.assertFalse(find_typed_laws(self.matrix_question, answers))
        accepted = ('X+exp(X)Yexp(-X)', r'\(\exp(X)\cdot Y \exp(-X)\)',
                    'exp(X)Yexp(X)', 'exp(x)Yexp(-x)')
        self.assertEqual(find_typed_laws(self.matrix_question, accepted)[0][0], 1)

    def test_duplicate_and_inapplicable_matrix_hold(self):
        for competing in ('exp(X) Y exp(-X)', 'exp(-X) Y exp(X)', 'Y'):
            self.assertFalse(find_typed_laws(self.matrix_question, (self.matrix_choices[0], competing)))
        for changed in (
            self.matrix_question.replace('remains', 'is not'),
            self.matrix_question.replace('quantum state.', 'linear transformation.'),
            self.matrix_question.replace('X = (0,-1,0;1,0,0;0,0,0)', 'X = (0,1,0;1,0,0;0,0,0)'),
            self.matrix_question.replace('Y = (1,0,0;0,0,0;0,0,0)', 'Y = (1,0,0;0,1,0;0,0,0)'),
            self.matrix_question.replace('Y = (1,0,0;0,0,0;0,0,0)', 'Y = (1.0000000001,0,0;0,-0.0000000001,0;0,0,0)'),
            self.matrix_question.replace('Identify', 'X = (0,0,0;0,0,0;0,0,0). Identify'),
        ):
            self.assertFalse(find_typed_laws(changed, self.matrix_choices))

    def test_restores_legacy_non_numeric_inequality_and_recognizes_swap(self):
        old = solve_mean_free_path_added_scattering(self.rate_question, self.rate_choices)
        self.assertIsInstance(old.value, str)
        ((index, law, value, facts),) = find_typed_laws(self.rate_question, self.rate_choices)
        self.assertEqual((index, law, value), (old.index, old.解決器, old.value))
        self.assertIn('existing_rates=same', facts)
        swapped = ('lambda1>lambda2', self.rate_choices[0])
        self.assertEqual(find_typed_laws(self.rate_question, swapped)[0][0], 0)
        self.assertFalse(find_typed_laws(self.rate_question, (*swapped, 'lambda2<lambda1')))

    def test_rate_requires_positive_independent_change_and_preserved_conditions(self):
        for changed in (
            self.rate_question.replace('positive', 'unknown'),
            self.rate_question.replace('statistically independent', 'correlated'),
            self.rate_question.replace(' and the speed', ''),
            self.rate_question.replace('the speed unchanged', 'the speed unknowable'),
            self.rate_question.replace('lambda2 to the old one', 'lambda1 to the old one'),
        ):
            self.assertFalse(find_typed_laws(changed, self.rate_choices))


if __name__ == '__main__':
    unittest.main()
