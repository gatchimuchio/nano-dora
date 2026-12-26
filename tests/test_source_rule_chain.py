import unittest
from nanodora import source_rule_chain as m,判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
Q="A device has a sensor. It has a battery. Which classification applies to the device?"
C=["portable detector","stationary detector"]
D=["A device is classified as a sensor device if it has a sensor.","A sensor device is classified as a portable detector if it has a battery."]
def rows(d):return tuple(r for i,s in enumerate(d) for r in m.parse(str(i),s))
class RuleChain(unittest.TestCase):
    def test_multistep(self):
        q=m.request(Q,C);self.assertIsNotNone(q)
        self.assertEqual(m.select(q,rows(D))[0],0)
        self.assertEqual(m.select(m.request(Q,C[::-1]),rows(D[::-1]))[0],1)
        self.assertIsNone(m.select(q,rows(D[:1])))
        self.assertIsNone(m.select(q,rows(D+["A sensor device is classified as a stationary detector if it has a battery."])))
        self.assertIsNone(m.select(q,rows(D+["A sensor device is classified as a portable detector only if it does not have a battery."])))
    def test_api(self):
        rs=[参照記録(str(i),"independent",s,"fixture","test") for i,s in enumerate(D)]
        out=判断({"問い":Q,"候補":C},支援=支援設定(文書参照供給器(rs)))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],C[0])
