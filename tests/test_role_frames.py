import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.role_frames import FrameGraph,parse_source,request


def graph(*sources):
    return FrameGraph(w for i,s in enumerate(sources) for w in parse_source(str(i),s))


class RoleFrameTests(unittest.TestCase):
    def test_function_purpose_use_and_action_identity(self):
        choices=("transport water","store water","transport air")
        q="What is the synthetic pump used for?"
        req=request(q,choices)
        self.assertIsNotNone(req)
        self.assertEqual(graph("The synthetic pump is used to transport water.").select(req)[0],0)
        self.assertEqual(graph("The synthetic pump is used for transporting water.").select(req)[0],0)
        self.assertIsNone(graph("The synthetic pump is designed to transport water.").select(req))
        self.assertIsNone(graph("The synthetic pump is used to transport hot water.").select(req))
        self.assertIsNone(graph("The synthetic pump is used to transport air. The synthetic pump is used to transport water.").select(req))
        r=request("What is the primary function of the fixture?",
                  ("store a payload","release a payload"))
        self.assertIsNone(graph("The function of the fixture is to store a payload.").select(r))
        self.assertEqual(graph("The main function of the fixture is storing a payload.").select(r)[0],0)
        self.assertIsNone(graph("The main purpose of the fixture is storing a payload.").select(r))

    def test_causal_direction_conflicts_and_modality(self):
        r=request("What causes the alarm?",("a current surge","a pressure drop"))
        self.assertEqual(graph("The alarm is caused by a current surge.").select(r)[0],0)
        self.assertEqual(graph("A current surge causes the alarm.").select(r)[0],0)
        self.assertIsNone(graph("The alarm causes a current surge.").select(r))
        self.assertIsNone(graph("A current surge leads to the alarm.").select(r))
        self.assertIsNone(graph("A current surge can cause the alarm.").select(r))
        self.assertIsNone(graph("A current surge causes the alarm. A current surge does not cause the alarm.").select(r))
        r=request("What can a current surge cause?",("the alarm","the shutdown"))
        self.assertEqual(graph("A current surge can cause the alarm.").select(r)[0],0)
        self.assertIsNone(graph("A current surge causes the alarm.").select(r))

    def test_explicit_reverse_relations_and_category_restriction(self):
        r=request("Which device produces a signal?",("Sensor Alpha","Sensor Beta"))
        self.assertIsNotNone(r)
        self.assertIsNone(graph("Sensor Alpha produces a signal.").select(r))
        self.assertEqual(graph("Sensor Alpha is a device that produces a signal.").select(r)[0],0)
        self.assertEqual(graph("Sensor Alpha is a device. A signal is produced by Sensor Alpha.").select(r)[0],0)
        self.assertIsNone(graph("Sensor Alpha is not a device that produces a signal.").select(r))
        r=request("What is the component of the assembly?",("the controller","the cover"))
        self.assertEqual(graph("The controller is a component of the assembly.").select(r)[0],0)
        self.assertIsNone(graph("The assembly is a component of the controller.").select(r))
        self.assertIsNone(graph("The assembly includes the controller.").select(r))

    def test_glossary_and_source_scope(self):
        q="What does Sensor Alpha detect?"
        c=("a pressure signal","a temperature signal")
        req=request(q,c)
        self.assertIsNotNone(req)
        self.assertEqual(graph("Sensor Alpha: a device that detects a pressure signal.").select(req)[0],0)
        self.assertIsNone(graph("Sensor Alpha might detect a pressure signal.").select(req))
        self.assertIsNone(graph("If Sensor Alpha is connected, Sensor Alpha detects a pressure signal.").select(req))
        self.assertIsNone(graph('"Sensor Alpha detects a pressure signal."').select(req))
        self.assertIsNone(graph("Sensor Alpha detected a pressure signal.").select(req))

    def test_public_api_role_trace_and_order_invariance(self):
        q="What is the synthetic pump used for?"
        c=["transport air","transport water","store water"]
        source=参照記録("synthetic-frame","independent synthetic specification",
                       "The synthetic pump is used to transport water.","synthetic test","test")
        for choices in (c,c[::-1]):
            out=判断({"問い":q,"候補":choices},支援=支援設定(文書参照供給器((source,))))
            self.assertEqual(out["状態"],"COMMIT",out)
            self.assertEqual(out["採用"]["本文"],"transport water")
            self.assertTrue(any("明示意味役割" in e["関係"] for e in out["支援観測"]["能力根拠"]))
            self.assertEqual(out["支援観測"]["推論作業記憶"]["route:frame"],1)


if __name__=="__main__":
    unittest.main()
