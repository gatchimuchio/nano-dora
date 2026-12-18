# SPDX-License-Identifier: Apache-2.0
"""Small perturbations, dimensions and choice order for the motion solver."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_motion import infer


class MotionTests(unittest.TestCase):
    def expect(self, q, right, *wrong):
        proof = None
        for choices in permutations((right, *wrong)):
            h = infer(q, choices)
            self.assertIsNotNone(h, q)
            self.assertEqual(choices[h[0]], right)
            self.assertTrue(h[1].startswith("motion_"))
            if proof:
                self.assertEqual(h[1:], proof)
            proof = h[1:]
        self.assertIsNone(infer(q, (right, right, *wrong)))
        self.assertIsNone(infer("Not " + q, (right, *wrong)))

    def test_units(self):
        q = "A force of 6 N produced an acceleration of 300 cm/s^2. What was the mass?"
        self.expect(q, "2000 g", "2 N", "20 kg")
        self.expect(q.replace("6 N","6 dynes"), "0.02 g", "2 kg")
        self.assertIsNone(infer(q, ("2 kg","2000 g")))
        self.assertIsNone(infer(q.replace("6 N","6 m"), ("2 kg","5 g")))
        self.assertIsNone(infer(q.replace("300 cm","0 cm"), ("2 kg","5 g")))

    def test_vertical(self):
        q = "A ball is thrown vertically upward with an initial speed of 19.6 m/s. What is the velocity 1 s later?"
        self.expect(q, "9.8 m/s, upward", "9.8 m/s, downward", "9.8 m")
        self.expect(q.replace("upward","downward"), "29.4 m/s, downward", "29.4 m/s, upward")

    def test_impulse(self):
        q = ("A cart of mass 3 kg is at rest. A net force of 6 N is applied for 4 s. "
             "What is the final velocity? How far will it have moved in the 4 s interval?")
        self.expect(q, "8 m/s and 16 m", "8 m/s and 32 m", "4 m/s and 16 m")
        self.assertIsNone(infer(q.replace("4 s interval", "5 s interval"), ("8 m/s and 16 m", "8 m/s and 32 m")))

    def test_collision(self):
        q = ("A cart of mass 2 kg moves horizontally on a frictionless track with a speed of 9 m/s. "
             "When a block of mass 1 kg is dropped on the cart, what is the change in velocity?")
        self.expect(q, "-3 m/s", "3 m/s", "6 m/s")
        self.assertIsNone(infer(q.replace("frictionless", "rough"), ("-3 m/s", "3 m/s")))

    def test_orbit(self):
        q = "A satellite orbits 6400 km above Earth's surface; Earth's radius is 6400 km. What is the gravitational acceleration experienced by it?"
        self.expect(q, "2.45 m/s^2", "4.9 m/s^2", "0 m/s^2")
        self.expect(q.replace("6400 km above", "0 m above"), "9.8 N/kg", "2.45 N/kg")

    def test_rotation(self):
        q = "A wheel rotates at 60 rev/min and transmits 100 W. Compute the torque."
        self.expect(q, "15.92 N·m", "100 N·m", "1.67 N·m")
        self.expect(q.replace("60 rev/min", "50 rad/s"), "2 N·m", "2 N")
        q = ("A uniform solid cylinder starts from rest and rolls down a slope without slipping. "
             "Afterwards, what fraction of the total kinetic energy is rotational kinetic energy?")
        self.expect(q, "1/3", "1/2", "2/7")
        self.expect(q.replace("cylinder","sphere"), "2/7", "1/3")

    def test_power_and_energy(self):
        q = "A motor engine working at the rate of 120 W is moving a belt at a rate of 6 m/s. What force is it exerting?"
        self.expect(q, "20 N", "20 J", "720 N")
        q = "Lift a 90 N bag with an ideal pulley by pulling downward with 30 N of force. For every 6 m length of rope, the bag rises"
        self.expect(q, "2 m", "18 m", "6 m")

    def test_acceleration(self):
        q = ("The position is given by the equation x=4t^3-7t^2+1, where x is in m and t is in s. "
             "What is the acceleration at t=2 s?")
        self.expect(q, "34 m/s^2", "20 m/s^2")
        self.expect(q.replace("acceleration","velocity"), "20 m/s", "34 m/s")

    def test_height(self):
        q = ("If a ball is thrown into the air with a velocity of 50 ft/s, its height (in feet) after "
             "t seconds is given by y=50t-16t^2. Find the velocity when t=2.")
        self.expect(q, "-14 ft/s", "14 ft/s")
        self.expect(q.replace("velocity when t=2", "average velocity beginning when t=2 and lasting 1 s"),
                    "-30 ft/s","-14 ft/s")

    def test_spring(self):
        q = ("A mass of 4 kg hangs from a spring. A force of 100 N extends it to a length 25 cm greater "
             "than its natural length. What is the period of simple harmonic motion?")
        self.expect(q, "0.628 s", "0.628 Hz", "6.28 s")


    def reject(self, q, *choices):
        self.assertIsNone(infer(q, choices))
        self.assertIsNone(infer(q, choices[::-1]))

    def test_drop_direction_and_context(self):
        q = "A stone is released from rest. What is its velocity after falling 5 m?"
        self.expect(q, "9.9 m/s downward", "9.9 m/s upward")
        self.expect("Take upward as positive. " + q, "-9.9 m/s", "9.9 m/s")
        self.expect(q.replace("velocity", "speed"), "9.9 m/s", "-9.9 m/s")
        self.reject(q.replace("from rest", "from rest on the Moon"), "4 m/s", "9.9 m/s")
        self.reject(q.replace("from rest", "from rest with drag"), "5 m/s", "9.9 m/s")
        self.reject(q.replace("5 m", "2 x 100 m"), "6.26 m/s", "62.6 m/s")
        self.expect(q.replace("5 m", "2 x 10^2 m"), "62.6 m/s", "6.26 m/s")

    def test_component_and_opposing_force(self):
        q = ("A disk follows a circular path at constant speed of 6 m/s. "
             "If the radius of the circular track is 3 m, what is its acceleration?")
        self.expect(q, "12 m/s^2", "0 m/s^2")
        self.reject(q.replace("acceleration", "tangential acceleration"), "12 m/s^2", "0 m/s^2")
        q = ("A particle with a mass of 2 kg is initially at rest. "
             "If a force of 4 N is applied for 2 s, what kinetic energy is acquired?")
        self.expect(q, "16 J", "8 J")
        self.reject(q.replace("applied", "applied against friction"), "16 J", "8 J")
        self.reject(q.replace("A particle", "A particle on a rough surface"), "16 J", "8 J")

    def test_explicit_frequency_and_units(self):
        q = ("Two masses m_1 = 2 kg and m_2 = 2 kg slide on a horizontal frictionless surface "
             "and are connected by a spring whose force constant is k = 4 N/m. "
             "Find the frequency of oscillatory motion in Hz.")
        self.reject(q, "2 rad/s", "2 Hz")
        self.expect(q, "0.318 Hz", "2 rad/s")
        self.reject("A force of 10 nT produced an acceleration of 2 m/s^2. What was the mass?",
                    "5 kg", "1 kg")

    def test_nonuniform_friction_and_gradient(self):
        q = ("A body weighing 5 kg starts from rest down a hill inclined at 30 degrees. "
             "It slides 2 m down the hill and coasts for 1 m along level ground until it stops. "
             "Find the coefficient of kinetic friction")
        self.expect(q, "0.366", "1")
        self.reject(q + " on level ground if the hill is frictionless.", "0.366", "1")
        q = ("A child slides a block of mass 1 kg along a frictionless floor. Its initial speed is 2 m/s "
             "toward a spring of spring constant 4 N/m, what is the maximum compression?")
        self.expect(q, "1 m", "2 m")
        self.reject(q.replace("floor", "incline"), "1 m", "2 m")


if __name__ == "__main__":
    unittest.main()
