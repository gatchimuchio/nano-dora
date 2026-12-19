import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_work import infer
class Work(unittest.TestCase):
    def test_lift(self):
        q='A 200-lb person climbs a ladder to a height of 12 ft. Find the work done if the person reaches that height in 8 seconds.'
        c=('2400 ft-lb','1200 ft-lb','300 ft-lb')
        p=infer(q,c);self.assertEqual(p[:2],(0,'work_lift'));self.assertEqual(infer(q,c[::-1]),(2,*p[1:]));self.assertEqual(infer(q.replace('8 seconds','4 seconds'),c),p)
        self.assertEqual(infer(q.replace('200-lb','100-lb'),c)[0],1)
        self.assertIsNone(infer(q,c+('2400 lb-ft',)))
    def test_cable(self):
        q='A cable that weighs 3 lb/ft is used to lift 100 lb of material up a shaft 20 ft deep. Find the work done.'
        self.assertEqual(infer(q,('2600 ft-lb','2000 ft-lb'))[0],0)
    def test_dot(self):
        q=r'Find the work done by a force $\mathbf{F}=2 \mathbf{i}-3 \mathbf{j}+4 \mathbf{k}$ that moves an object from the point $(0,1,2)$ to the point $(3,4,5)$ along a straight line. The distance is measured in meters and the force in newtons.'
        self.assertEqual(infer(q,('9 J','10 J','21 J'))[0],0)
