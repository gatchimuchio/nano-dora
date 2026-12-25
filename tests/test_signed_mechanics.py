# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.signed_mechanics import observe,find_signed_mechanics as find


class SignedMechanicsTest(unittest.TestCase):
    def check(self,q,c,expected):
        p=find(q,c)
        self.assertEqual(len(p),1,(q,p,observe(q)))
        self.assertEqual(c[p[0][0]],expected)
        self.assertEqual(find(q,c[::-1]),((len(c)-1-p[0][0],*p[0][1:]),))

    def test_signed_kinematics(self):
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = -4 m/s, acceleration = 3 m/s^2 and elapsed time = 2 s. "
        self.check(q+"Find the displacement.",("-2 m","2 m","-14 m","14 m"),"-2 m")
        self.check(q+"Find the final velocity.",("-2 m/s","2 m/s","-10 m/s","10 m/s"),"2 m/s")
        q=q.replace("acceleration = 3 m/s^2","final velocity = -2 m/s")
        self.check(q+"Find the acceleration.",("1 m/s^2","-1 m/s^2","2 m/s^2","-2 m/s^2"),"1 m/s^2")

    def test_quadratic_trajectory(self):
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = 2 m/s, acceleration = 1 m/s^2 and displacement = 6 m. Find the elapsed time."
        self.check(q,("1 s","2 s","3 s","4 s"),"2 s")
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = 4 m/s, acceleration = -2 m/s^2 and displacement = 3 m. Find the elapsed time."
        self.assertEqual(find(q,("1 s","2 s","3 s","4 s")),())
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = 4 m/s, final velocity = -2 m/s, acceleration = -2 m/s^2 and displacement = 3 m. Find the elapsed time."
        self.check(q,("1 s","2 s","3 s","4 s"),"3 s")

    def test_collision(self):
        q="A one-dimensional perfectly elastic collision has mass 1 = 2 kg, mass 2 = 1 kg, initial velocity 1 = 3 m/s and initial velocity 2 = -3 m/s. "
        self.check(q+"Find the final velocity of object 1.",("-1 m/s","1 m/s","5 m/s","-5 m/s"),"-1 m/s")
        self.check(q+"Find the final velocity of object 2.",("-1 m/s","1 m/s","5 m/s","-5 m/s"),"5 m/s")
        self.check(q+"Find the kinetic energy lost.",("0 J","3 J","6 J","12 J"),"0 J")
        q=q.replace("perfectly elastic","perfectly inelastic")
        self.check(q+"Find the common velocity.",("0 m/s","1 m/s","3 m/s","5 m/s"),"1 m/s")
        self.check(q+"Find the kinetic energy lost.",("0 J","3 J","6 J","12 J"),"12 J")
        q=q.replace("perfectly inelastic collision","collision with specified restitution").replace("-3 m/s.","-3 m/s and restitution coefficient = 0.5.")
        self.check(q+"Determine the final velocity of object 1.",("0 m/s","1 m/s","-1 m/s","3 m/s"),"0 m/s")

    def test_reject_scope_units_and_inconsistent_witness(self):
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = -4 m/s, acceleration = 3 m/s^2 and elapsed time = 2 s. Find the displacement."
        c=("-2 m","2 m","-14 m","14 m")
        for bad in (q.replace("3 m/s^2","3 m/s"),q.replace("2 s","-2 s"),
                    q.replace("2 s","2 s and final velocity = 10 m/s"),q.replace("3 m/s^2","3 m/s^2 and acceleration = 4 m/s^2"),
                    q.replace(" and elapsed time = 2 s",""),q.replace("constant-acceleration","variable-acceleration")):
            self.assertEqual(find(bad,c),(),bad)
        self.assertEqual(find(q,("-200 cm","-2 m","-14 m","14 m")),())

    def test_public_api(self):
        from nanodora import 判断
        q="A particle in one-dimensional constant-acceleration motion has initial velocity = -4 m/s, acceleration = 3 m/s^2 and elapsed time = 2 s. Find the displacement."
        result=判断({"問い":q,"候補":["-2 m","2 m","-14 m","14 m"]},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],"-2 m")


if __name__=="__main__":
    unittest.main()
