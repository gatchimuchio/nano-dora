# SPDX-License-Identifier: Apache-2.0
import math
import unittest
from nanodora.physical_inference import find_physical_inference


class PhysicsModuleTest(unittest.TestCase):
    def test_interchange_valid_two_photon_kinematics(self):
        template=('An electron from the left has Lorentz factor {} and a positron from the right has Lorentz factor {}. '
                  'They annihilate into two photons of equal energy. Find the angle between the photons.')
        value=math.degrees(2*math.acos((math.sqrt(8)-math.sqrt(3))/5))
        q=template.format(3,2)
        answers=('122 degrees', f'{value:.1f} degrees','90 degrees')
        self.assertEqual(find_physical_inference(q,answers)[0][0],1)
        self.assertEqual(find_physical_inference(template.format(2,3),answers)[0][0],1)
        self.assertEqual(find_physical_inference(q.replace('equal','unequal'),answers),())
        self.assertEqual(find_physical_inference(q,(*answers,f'{math.radians(value):.3f} rad')),())

    def test_structure_not_syntax_of_named_algorithm(self):
        q='What allows parallel evaluation of the matrix exponential using a rational approximation?'
        x=find_physical_inference(q,('LU pivoting','Use a sum of shifted inverses','High-order Taylor expansion'))
        self.assertEqual(x[0][0],1)

    def test_smeft_assumptions(self):
        q='Which symmetries are necessarily respected in the Standard Model effective field theory? 1. Lorentz symmetry 2. Poincare symmetry 3. CPT symmetry 4. CP symmetry'
        x=find_physical_inference(q,('1, 2 and 3','1, 2 and 4','1 and 3'))
        self.assertEqual(x[0][0],0)
