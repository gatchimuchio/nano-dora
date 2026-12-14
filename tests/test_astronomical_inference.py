# SPDX-License-Identifier: Apache-2.0
import math
import unittest
from nanodora.astronomical_inference import find_astronomical


class AstroModelTest(unittest.TestCase):
    def test_optical_aperture_binds_wavelength_and_radius(self):
        q=('A circular aperture of radius b is illuminated with light of wavelength lambda in the far field. '
           'Assume angles are small. Find the angular separation between the first two minima.')
        c=('0.507 * lambda / b','0.507 * b / lambda','0.507','0.610 * lambda / b')
        self.assertEqual(find_astronomical(q,c)[0][0],0)
        self.assertEqual(find_astronomical(q.replace('circular','rectangular'),c),())

    def test_conformal_area_finite_and_at_coordinate_boundary(self):
        q='Consider a conformal metric: ds^2 = 7/(9-x^2-y^2)(dx^2+dy^2). Find the area of the disk of coordinate radius r=2.'
        c=(f'{7*math.pi*math.log(9/5):.6f}','0','infinite')
        self.assertEqual(find_astronomical(q,c)[0][0],0)
        self.assertEqual(find_astronomical(q.replace('r=2','r=3'),c)[0][0],2)
