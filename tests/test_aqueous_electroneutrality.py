# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.aqueous_electroneutrality import find_aqueous_electroneutrality as find

class AqueousElectroneutralityTests(unittest.TestCase):
    def check(self,q,choices,expected):
        p=find(q,choices)
        self.assertEqual(len(p),1,(q,p))
        i,*proof=p[0]
        self.assertEqual(choices[i],expected)
        self.assertEqual(find(q,choices[::-1]),((len(choices)-i-1,*proof),))
        return p[0]
    def test_weak_acid_and_buffer(self):
        q="An ideal pure monoprotic acid equilibrium model with total acid concentration = 0.1 M, water ion product = 1e-14, Ka = 1e-5. "
        self.check(q+"Calculate the pH.",("2.00","3.002","5.00","7.00"),"3.002")
        self.check(q+"Calculate the proton concentration.",("0.995 mM","2 mM","10 mM","100 mM"),"0.995 mM")
        self.check(q+"Calculate total dissociated fraction.",("0.995%","0.1%","10%","100%"),"0.995%")
        q="An ideal monoprotic acid equilibrium model with total acid concentration = 0.1 M, water ion product = 1e-14, Ka = 1e-5, spectator monovalent cation concentration = 0.05 M. Determine the pH."
        self.check(q,("3.00","4.00","5.0002","6.00"),"5.0002")

    def test_polyprotic(self):
        q="An ideal diprotic acid equilibrium model with total acid concentration = 0.1 M, water ion product = 1e-14, Ka1 = 1e-3, Ka2 = 1e-7. "
        self.check(q+"Calculate the pH.",("1.001","2.0217","3.0","4.0"),"2.0217")
        self.check(q+"Find the 2-fold deprotonated acid concentration.",("0.100 uM","0.01 uM","1 uM","10 uM"),"0.100 uM")
        q="An ideal triprotic acid equilibrium model with total acid concentration = 0.1 M, water ion product = 1e-14, Ka1 = 1e-2, Ka2 = 1e-4, Ka3 = 1e-6. Calculate the pH."
        self.check(q,("0.5","1.5668","2.5","3.5"),"1.5668")

    def test_partition(self):
        q="An ideal two-phase partition model has partition coefficient = 2, phase 1 volume = 100 mL and phase 2 volume = 50 mL. "
        self.check(q+"Calculate the fraction extracted.",("25%","50%","75%","100%"),"50%")
        q="An ideal two-phase partition model with partition coefficient = 2, phase 1 volume = 100 mL, phase 2 volume = 50 mL and initial solute amount = 1 mmol. Calculate the phase 2 concentration."
        self.check(q,("1 mM","5 mM","10 mM","100 mM"),"10 mM")
        q="An ideal repeated equilibrium extraction model has partition coefficient = 2, phase 1 volume = 100 mL, phase 2 volume = 50 mL and number of extractions = 3. Calculate the fraction remaining."
        self.check(q,("12.5%","25%","50%","75%"),"12.5%")

    def test_membrane_signed(self):
        q="An ideal single-ion Nernst membrane equilibrium has ion charge number = 1, temperature = 300 K, inside ion concentration = 0.01 M and outside ion concentration = 0.1 M. Calculate the inside relative to outside equilibrium potential."
        cs=("59.53 mV","-59.53 mV","5.95 mV","-5.95 mV")
        self.check(q,cs,"59.53 mV")
        self.check(q.replace("charge number = 1","charge number = -1"),cs,"-59.53 mV")

    def test_reject(self):
        q="An ideal pure monoprotic acid equilibrium model with total acid concentration = 0.1 M, water ion product = 1e-14, Ka = 1e-5. Calculate the pH."
        cs=("2","3","4","5")
        for bad in (q.replace("water ion product = 1e-14, ",""),
                    q.replace("Ka = 1e-5","Ka = 1e-5 and counterion concentration = 0.1 M"),
                    q.replace("Ka = 1e-5","Ka = -1e-5"),q.replace("Ka = 1e-5","Ka = 1e-5 M")):
            self.assertEqual(find(bad,cs),(),bad)
        q="An ideal repeated equilibrium extraction model has partition coefficient = 2, phase 1 volume = 100 mL, phase 2 volume = 50 mL and number of extractions = 2.5. Calculate the fraction remaining."
        self.assertEqual(find(q,("12.5%","25%","50%","75%")),())

    def test_public_api(self):
        from nanodora import 判断
        q="An ideal repeated equilibrium extraction model has partition coefficient = 2, phase 1 volume = 100 mL, phase 2 volume = 50 mL and number of extractions = 3. Calculate the fraction remaining."
        result=判断({"問い":q,"候補":["12.5%","25%","50%","75%"]},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT",result)
        self.assertEqual(result["採用"]["本文"],"12.5%")
        self.assertEqual(result["科学計算根拠"]["law"],"ideal_partition_repeated_remaining")
if __name__=="__main__":unittest.main()
