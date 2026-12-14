# SPDX-License-Identifier: Apache-2.0
import unittest

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from nanodora.quantity_laws import find_quantity_laws


class MechanicalQuantityTest(unittest.TestCase):
    def evaluate(self, question, options):
        kernel = 公開HDSコンパイラ().問題コンパイル束(question, options)
        return find_quantity_laws(kernel, question, options)

    def test_solve_unknown_on_squared_side(self):
        q = "A nonrelativistic cart has mass = 4 kg and kinetic energy = 20 J. Calculate the speed."
        c = ("3.16 m/s", "3.0 m/s", "10 m/s", "20 m/s")
        p, = self.evaluate(q,c)
        self.assertEqual(p[:2], (0, "classical_translational_energy"))
        self.assertAlmostEqual(p[2]**2, 10)
        self.assertFalse(self.evaluate(q,(*c,"316 cm/s")))

    def test_mixed_units_and_wrong_scope(self):
        q = "An ideal spring has spring constant = 500 N/m and extension = 5 cm. Calculate elastic energy."
        c = ("0.625 J", "12.5 J", "2.5 J", "6.25 J")
        self.assertEqual(self.evaluate(q,c)[0][2], .625)
        self.assertFalse(self.evaluate(q.replace("ideal", "nonlinear"),c))
