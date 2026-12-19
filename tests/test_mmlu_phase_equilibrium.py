import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_phase_equilibrium import infer
class Equilibrium(unittest.TestCase):
    def test_binary(self):
        q='Solvents M and N form an ideal solution. Solvent M has a vapor pressure of 300 torr at room temperature. At the same temperature, solvent N has a vapor pressure of 100 torr. What is the vapor pressure of a mixture where the mole fraction of M is 0.25?'
        c=('150 torr','250 torr','300 torr')
        self.assertEqual(infer(q,c)[0],0)
        self.assertEqual(infer(q.replace('fraction of M','fraction of N'),c)[0],1)
        self.assertIsNone(infer(q,c+('150 torr',)))
        self.assertIsNone(infer(q.replace('ideal','nonideal'),c))
    def test_lowering(self):
        q='A solution of 30 g of a non-volatile solute in 100 g of water at 20°C has a vapor pressure 2 torr lower than the vapor pressure of pure water. What is the mole fraction of solute? Vapor pressure of water at 20°C = 20 torr.'
        self.assertEqual(infer(q,('0.2','0.1','0.8'))[0],1)
        self.assertIsNone(infer(q.replace('20 torr.','1 torr.'),('0.1','0.2')))
    def test_named_species(self):
        q=r'At 250 K, the vapor pressure of methanol is 100 torr and that of ethanol is 200 torr. Calculate the vapor pressure of a solution for which $x_{\text {ethanol }}=0.60$ assuming ideal behavior.'
        self.assertEqual(infer(q,('140 torr','160 torr','200 torr'))[0],1)
        self.assertIsNone(infer(q.replace('ethanol }}','water }}'),('160 torr','140 torr')))
