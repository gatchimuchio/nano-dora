import unittest
from nanodora import 判断,支援設定,文書参照供給器
from nanodora import source_feature_memory as m
from nanodora.source_frame_index import Projection
from minidora.参照 import 参照記録
CASES=[
("Which of the following is a device that has a lens and uses light?", ["Alpha","Beta"],["Alpha: a device with a lens.","Alpha uses light.","Beta is a device."]),
("Which of the following has a membrane and produces a signal?",["Unit A","Unit B"],["Unit A has a membrane.","Unit A produces a signal.","Unit B has a membrane."]),
("Which of the following is an instrument that contains a sensor and uses light?",["Alpha","Beta"],["Alpha is a type of detector.","Detector is a type of instrument.","Alpha contains a sensor.","Alpha uses light.","Beta contains a sensor."]),
("Which of the following is characterized by transparency and flexibility?",["Sample A","Sample B"],["Sample A is characterized by flexibility and transparency."]),
("Which device has an antenna and lacks a battery?",["Alpha","Beta"],["Alpha is a device.","Alpha has an antenna.","Alpha does not have a battery.","Beta has an antenna."]),
("Which of the following is a machine that contains a sensor and stores heat?",["Alpha","Beta"],["Alpha is a machine that contains a sensor and stores heat.","Beta is a machine."]),
]
def rows(d):return tuple(r for i,s in enumerate(d) for r in m.parse(str(i),s))
class FeatureMemoryTests(unittest.TestCase):
    def test_direct(self):
        for q,c,d in CASES:
            with self.subTest(q=q):
                self.assertEqual(m.select(m.request(q,c),rows(d))[0],0)
                self.assertEqual(m.select(m.request(q,c[::-1]),rows(d[::-1]))[0],1)
    def test_refusal(self):
        q,c,d=CASES[1];r=m.request(q,c)
        self.assertIsNone(m.select(r,rows(d[:1])))
        self.assertIsNone(m.select(r,rows(d+["Unit A does not have a membrane."])))
        self.assertIsNone(m.select(r,rows(d+["Unit B produces a signal."])))
        self.assertIsNone(m.select(r,rows(["Unit A has a membrane if it is active.","Unit A produces a signal."])))
        self.assertIsNone(m.select(r,rows(["Unit A has a membrane.","Unit A might produce a signal."])))
    def test_public_api_and_index(self):
        for q,c,d in CASES:
            with self.subTest(q=q):
                rs=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(d)]
                out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器(rs)))
                self.assertEqual(out["状態"],"COMMIT",out)
                self.assertEqual(out["採用"]["本文"],c[0])
        d=CASES[1][2];rs=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(d)]
        self.assertEqual(文書参照供給器(rs).資料フレーム検索(Projection("feature-inverse","signal","produces"),4),(rs[1],))
