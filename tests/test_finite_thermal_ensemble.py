# SPDX-License-Identifier: Apache-2.0
import math
import unittest
from nanodora.finite_thermal_ensemble import observe,find_finite_thermal_ensemble as find


class FiniteThermalEnsembleTest(unittest.TestCase):
    prefix="A finite canonical ensemble has thermal energy = 2 eV; energy levels = [0, 2, 4] eV; degeneracies = [1, 2, 1]. "
    def check(self,q,c,expected):
        p=find(q,c)
        self.assertEqual(len(p),1,(q,p,observe(q)))
        self.assertEqual(c[p[0][0]],expected)
        self.assertEqual(find(q,c[::-1]),((len(c)-1-p[0][0],*p[0][1:]),))

    def test_finite_partition(self):
        q=self.prefix+"Calculate the partition function."
        self.check(q,("1.8711","2.234","3.871","4"),"1.8711")
        q=q.replace("2 eV; energy","1 eV; energy")
        self.check(q,("1.289","1.871","2","4"),"1.289")
        self.assertAlmostEqual(observe(q).value,1+2*math.exp(-2)+math.exp(-4))

    def test_thermodynamic_outputs(self):
        self.check(self.prefix+"Find the mean energy.",("1.076 eV","2.152 eV","0.5 eV","3 eV"),"1.076 eV")
        self.check(self.prefix+"Find the probability of energy level 2 eV.",("0.3932","0.6068","0.5","0.25"),"0.3932")
        self.check(self.prefix+"Find the entropy in k_B.",("1.1644","0.582","2","0"),"1.1644")
        self.check(self.prefix+"Find the heat capacity in k_B.",("0.3932","0.7864","1.0","2.0"),"0.3932")
        self.check(self.prefix+"Find the Helmholtz free energy.",("-1.253 eV","1.253 eV","0 eV","-4 eV"),"-1.253 eV")

    def test_negative_energy_reference_and_temperature(self):
        q="A canonical ensemble has temperature = 300 K; energies = [-1,0] eV; degeneracies = [1,1]. Find the mean energy."
        self.check(q,("-1 eV","1 eV","0 eV","0.5 eV"),"-1 eV")
        self.assertEqual(find(q.replace("300 K","-1 K"),("-1 eV","1 eV","0 eV","0.5 eV")),())

    def test_reject_partial_duplicate_or_competing_state(self):
        q=self.prefix+"Calculate the partition function."
        for bad in (q.replace("; degeneracies = [1, 2, 1]",""),q.replace("[0, 2, 4]","[0, 2, 2]"),
                    q.replace("[1, 2, 1]","[1, 2]"),q.replace("2 eV;","2 eV; thermal energy = 1 eV;"),
                    q.replace("2 eV;","2 Pa;"),q.replace("[1, 2, 1]","[1, 0, 1]")):
            self.assertEqual(find(bad,("1.8711","2.234","3.871","4")),())
        self.assertEqual(find(q,("1.8711","1.871","3","4")),())

    def test_public_api(self):
        from nanodora import 判断
        q=self.prefix+"Calculate the partition function."
        result=判断({"問い":q,"候補":["1.8711","2.234","3.871","4"]},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],"1.8711")
        self.assertEqual(result["科学計算根拠"]["law"],"finite_canonical_ensemble_partition")


if __name__=="__main__":
    unittest.main()
