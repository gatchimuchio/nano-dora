# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.conceptual_inference import find_conceptual_inference


class ConceptualInferenceTest(unittest.TestCase):
    def test_unresolved_analytical_signals(self):
        q='While purifying a mixture by chromatography, the chemist notes that the spots overlap. What does the observation mean?'
        c=('The observed chromatographic spots are well separated.',
            'The two compounds have similar retention on the plate.',
            'The magnetic field was changed.')
        self.assertEqual(find_conceptual_inference(q,c)[0][0],1)
        self.assertEqual(find_conceptual_inference(q,(*c,'The bands co-migrate in chromatography.')),())
        self.assertEqual(find_conceptual_inference(q.replace('overlap','are widely separated'),c),())

    def test_in_situ_side_chain_accounting(self):
        q='Which mechanism can explain regular branches from only ethylene feed in an ethylene polymerization with a tandem catalyst system?'
        c=('One site carries out ethylene oligomerization into terminal olefins, which the second site incorporates by copolymerization.',
           'The two catalysts act independently without incorporation.',
           'Ethylene must be replaced by unreactive alkanes.')
        self.assertEqual(find_conceptual_inference(q,c)[0][0],0)
        self.assertEqual(find_conceptual_inference(q.replace('only ethylene feed','two separate feeds'),c),())
