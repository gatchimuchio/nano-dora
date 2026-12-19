import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_quantum_spin import infer
class QuantumSpin(unittest.TestCase):
    def test_spin(self):
        q='Calculate the spin angular momentum of 14N. [I = 1]'
        c=('1.491 x 10^-34 J s','1.055 x 10^-34 J s','2.109 x 10^-34 J s')
        self.assertEqual(infer(q,c)[0],0)
        self.assertEqual(infer(q.replace('Calculate','What is the maximum value of the z-component of'),c)[0],1)
        self.assertIsNone(infer(q.replace('I = 1','I = 1/3'),c))
        self.assertIsNone(infer(q,c+(c[0],)))
    def test_mass(self):
        q='The rest mass of a particle with total energy 13 MeV and momentum 5 MeV/c is approximately'
        self.assertEqual(infer(q,('5 MeV/c^2','12 MeV/c^2','13 MeV/c^2'))[0],1)
        self.assertIsNone(infer(q.replace('13 MeV','3 MeV'),('5 MeV/c^2','12 MeV/c^2')))
        self.assertIsNone(infer(q,('12 GeV/c^2','13 MeV/c^2')))
