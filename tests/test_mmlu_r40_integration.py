# SPDX-License-Identifier: Apache-2.0
"""R40 end-to-end checks on independently authored ordinary prose."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from nanodora import 判断,支援設定

CASES=[['Some blue mosses are coated plants. All coated plants are coastal species. No coastal species are rare organisms. '
  'Which conclusion must follow?',
  ['All blue mosses are coastal species',
   'Some blue mosses are coastal species',
   'Some blue mosses are rare organisms',
   'No blue mosses are rare organisms'],
  1],
 ['Some samples are blue. All blue are both solid and dense. No dense are porous. Which conclusion follows?',
  ['Some samples are not porous', 'All samples are solid', 'Some samples are porous'],
  0],
 ['Some badges are red. All red are either flat or round but not both. All red are flat. Which statement must be true?',
  ['Some badges are round', 'Some badges are not round', 'All badges are flat'],
  1],
 ['Some vouchers are approved. Only verified records are approved. Which conclusion must follow?',
  ['Some vouchers are verified records', 'All vouchers are verified records', 'No vouchers are verified records'],
  0],
 ['Some flowers are shrubs. All flowers that are shrubs are woody. Which conclusion must be true?',
  ['All flowers are woody', 'Some flowers are woody', 'No shrubs are woody'],
  1],
 ['If the pump is active, then the tank is full. The tank is not full. Which conclusion follows?',
  ['The pump is active', 'The pump is not active'],
  1],
 ['The gate is open only if the switch is on. The gate is open. Which statement must follow?',
  ['The switch is on', 'The switch is not on', 'The gate is not open'],
  0],
 ['The gate is open if and only if the switch is on. The switch is on. Which conclusion follows?',
  ['The gate is not open', 'The gate is open'],
  1],
 ['Either the gate is open or the lamp is on, but not both. The gate is open. Which conclusion follows?',
  ['The lamp is not on', 'The lamp is on'],
  0],
 ['The pump is active unless the fuse is broken. The fuse is not broken. Which conclusion follows?',
  ['The pump is not active', 'The pump is active'],
  1],
 ('A 5 kg block accelerates at 3 m/s^2. What is the net force?', ['15 N', '8 N', '5 N', '25 N'], 0),
 ('A car with constant acceleration starts from rest and accelerates at 2 m/s^2 for 4 s. What is its final velocity?',
  ['8 m/s', '4 m/s', '16 m/s', '2 m/s'],
  0),
 ('A 10 ohm resistor is connected across 20 V. How much power does it dissipate?', ['40 W', '20 W', '2 W', '200 W'], 0),
 ('A dc source with series internal resistance and a resistive load has source voltage 12 V and internal resistance 2 '
  'ohm and load resistance 4 ohm. What is delivered power?',
  ['16 W', '24 W', '8 W', '36 W'],
  0),
 ('What is the equivalent resistance of two resistors in series with first resistance 20 ohm and second resistance 10 '
  'ohm?',
  ['30 ohm', '15 ohm', '6.67 ohm', '20 ohm'],
  0),
 ('An ideal capacitor has capacitance 2 F and voltage 3 V. What is its stored energy?',
  ['9 J', '6 J', '12 J', '18 J'],
  0),
 ('A fixed amount of ideal gas compressed isothermally has initial pressure 100 kPa, initial volume 4 L and final '
  'volume 2 L. Find final pressure.',
  ['200 kPa', '50 kPa', '100 kPa', '400 kPa'],
  0),
 ('An immersed object has fluid density 1000 kg/m^3 and gravitational acceleration 10 m/s^2 and displaced volume 2 L. '
  'Find buoyant force.',
  ['20 N', '2 N', '200 N', '100 N'],
  0),
 ('Steady incompressible pipe flow has inlet area 4 m^2 and inlet speed 2 m/s and outlet area 2 m^2. What is outlet '
  'speed?',
  ['4 m/s', '1 m/s', '8 m/s', '2 m/s'],
  0),
 ('An aqueous solution has solute amount 0.2 mol and volume 500 mL. Find molarity.',
  ['0.4 mol/L', '0.1 mol/L', '2 mol/L', '4 mol/L'],
  0),
 ('A population in Hardy-Weinberg equilibrium has recessive homozygote frequency 9%. What is heterozygote frequency?',
  ['42%', '9%', '49%', '18%'],
  0),
 ('A hypothetical binary classification confusion matrix has true positives 40 and false positives 10 and true '
  'negatives 30 and false negatives 20. What is accuracy?',
  ['70%', '80%', '60%', '40%'],
  0),
 ('An arithmetic sequence has first term 2 and common difference 3 and number of terms 4. What is sum of terms?',
  ['26', '14', '20', '32'],
  0),
 ('A binary hypothesis and evidence model has prior hypothesis probability 20%, true hypothesis likelihood 90% and '
  'alternative likelihood 10%. What is posterior hypothesis probability?',
  ['9/13', '1/3', '9/10', '2/5'],
  0),
 ('A single product firm with constant unit variable cost has quantity sold 50 and unit selling price $12 and unit '
  'variable cost $8 and fixed cost $100. What is profit?',
  ['$100', '$400', '$200', '$600'],
  0),
 ('A competitive market in equilibrium with linear supply and demand has demand intercept 100, demand slope magnitude '
  '2, supply intercept 10 and supply slope 1. What is equilibrium quantity?',
  ['40', '30', '60', '20'],
  0),
 ('A CPU executing one workload has instruction count 200000 and CPI 2 and clock rate 2 MHz. What is execution time?',
  ['0.2 s', '2 s', '0.02 s', '4 s'],
  0),
 ('A data link with constant effective transfer rate has transferred data size 10 MB and effective transfer rate 20 '
  'Mbps. What is transfer time?',
  ['4 s', '40 s', '1 s', '2 s'],
  0),
 ('A map with representative fraction scale has scale denominator 100000 and map distance 2 cm. What is ground '
  'distance?',
  ['2 km', '20 km', '200 m', '1 km'],
  0),
 ('A hypothetical award allocated in direct proportion to fixed shares has total award $100 and claimant share 25%. '
  'What is claimant award?',
  ['$25', '$75', '$40', '$4'],
  0)]

class NaturalR40Integration(unittest.TestCase):
    def test_real_proof_entrypoint_and_reverse(self):
        for q,c,expected in CASES:
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,expected)
                self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_public_judgment(self):
        # Registered specialty observations remain verified by the unchanged
        # core. Both class logic and quantities execute through the same API.
        support=支援設定(登録能力=(SpecialistCalculations(),))
        for i in (0,2,4,5,7,9,10,13,16,20,24,27):
            q,c,expected=CASES[i]
            with self.subTest(q=q):
                row=判断({"問い":q,"候補":c},支援=support)
                self.assertEqual(row["状態"],"COMMIT",row)
                self.assertEqual(row["採用"]["本文"],c[expected])
if __name__=="__main__":unittest.main()
