# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.ideal_reaction_equilibrium import _observation,find_ideal_reaction_equilibrium as find


class IdealReactionEquilibriumTest(unittest.TestCase):
    base="For an ideal gas mixture at constant volume with balanced reaction: H2 + I2 -> 2HI. Kc = 4. Initial concentrations are H2 = 1 M, I2 = 1 M and HI = 0 M. "
    def check(self,q,c,expected):
        p=find(q,c)
        self.assertEqual(len(p),1,(q,p,_observation(q)))
        self.assertEqual(c[p[0][0]],expected)
        self.assertEqual(find(q,c[::-1]),((len(c)-1-p[0][0],*p[0][1:]),))

    def test_molarity_and_extent(self):
        self.check(self.base+"Calculate the equilibrium concentration of HI.",("0.5 M","1 M","2 M","4 M"),"1 M")
        self.check(self.base+"Find the equilibrium concentration of H2 in mM.",("250","500","750","1000"),"500")
        self.check(self.base+"Determine the equilibrium extent concentration.",("0.5 M","1 M","2 M","4 M"),"0.5 M")

    def test_scaled_equation_and_reversed_initial_reaction(self):
        scaled=self.base.replace("H2 + I2 -> 2HI","2H2 + 2I2 -> 4HI").replace("Kc = 4","Kc = 16")
        self.check(scaled+"Calculate equilibrium concentration of HI.",("0.5 M","1 M","2 M","4 M"),"1 M")
        reversed_initial=self.base.replace("H2 = 1 M, I2 = 1 M and HI = 0 M","H2 = 0 M, I2 = 0 M and HI = 2 M")
        self.check(reversed_initial+"Find the equilibrium extent concentration.",("-0.5 M","0.5 M","0 M","-1 M"),"-0.5 M")
        self.check(reversed_initial+"Find the equilibrium concentration of HI.",("0.5 M","1 M","2 M","4 M"),"1 M")

    def test_non_equal_stoichiometry_and_initial_quotient(self):
        q="An ideal gas mixture at constant volume with balanced reaction: N2O4 -> 2NO2. Kc = 1. Initial concentrations are N2O4 = 0.5 M and NO2 = 1 M. "
        self.check(q+"Find the initial reaction quotient.",("1","2","3","4"),"2")
        self.check(q+"Calculate the equilibrium concentration of NO2.",("0.7808 M","0.5 M","1.0 M","1.2 M"),"0.7808 M")

    def test_reject_nonideal_unbalanced_partial_heterogeneous(self):
        q=self.base+"Calculate equilibrium concentration of HI."
        choices=("0.5 M","1 M","2 M","4 M")
        for bad in (q.replace("constant volume","constant pressure"),
                    q.replace("ideal gas","nonideal gas"),
                    q.replace("H2 + I2 -> 2HI","H2 + I2 -> HI"),
                    q.replace("H2 + I2","H2(s) + I2"),
                    q.replace(" and HI = 0 M",""),q.replace("I2 = 1 M","I2 = -1 M"),
                    q.replace("Kc = 4","Kc = 0"),q.replace("Kc = 4","Kc = 4 Pa")):
            self.assertEqual(find(bad,choices),(),bad)
        self.assertEqual(find(q,("1 M","1000 mM","2 M","4 M")),())

    def test_public_api(self):
        from nanodora import 判断
        q=self.base+"Calculate equilibrium concentration of HI."
        result=判断({"問い":q,"候補":["0.5 M","1 M","2 M","4 M"]},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],"1 M")
        self.assertEqual(result["科学計算根拠"]["law"],"ideal_reaction_equilibrium_concentration")


if __name__=="__main__":
    unittest.main()
