# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.dynamics_inference import find_dynamics


class DynamicsTest(unittest.TestCase):
    def test_symbolic_image_work_sign_units_and_factor(self):
        q='An external charge q is at a distance d from the center of a grounded conducting sphere of radius R. Find the potential energy.'
        c=('U=-kq^2R/(2*(d^2-R^2))','U=-kq^2R/(d^2-R^2)','U=kq^2R/(2*(d^2-R^2))')
        self.assertEqual(find_dynamics(q,c)[0][0],0)
        self.assertEqual(find_dynamics(q,(*c,'U=k*q^2*R/(2*(R^2-d^2))')),())
        self.assertEqual(find_dynamics(q.replace('grounded','isolated'),c),())

    def test_inertial_frame_clock_role(self):
        q=('The cart and station are inertial frames. From the reference frame of the cart, the station is moving at 120 000 km/s. '
           'What distance the cart travels in the station reference frame when 20 seconds pass in the cart reference frame?')
        c=('2 400 000 km','2 619 500 km','3 100 000 km')
        out=find_dynamics(q,c)
        self.assertEqual(out[0][0],1)
        self.assertEqual(find_dynamics(q.replace('20 seconds pass in the cart','20 seconds pass in the station'),c),())

    def test_travel_and_decays_at_another_scale(self):
        q='A spacecraft must travel 100 light-years at a constant speed of 0.8*c. How long does this journey take from the point of view of the crew?'
        self.assertEqual(find_dynamics(q,('60 years','75 years','125 years'))[0][0],1)
        decay=r'A neutral particle has \tau_0=2\times10^{-13}s, its proper lifetime. What minimum resolution can resolve at least 50% of the decays? Its mass is 4 GeV and energy is 5 GeV.'
        self.assertEqual(find_dynamics(decay,('3.12*1e-5 m','3.12*1e-3 m','2.4*1e-5 m'))[0][0],0)
