import unittest
from nanodora import 判断, 支援設定, 文書参照供給器
from minidora.参照 import 参照記録
from nanodora.discourse_reasoning import request,select,_rows


class DiscourseReasoningTests(unittest.TestCase):
    def test_local_taxonomy_keeps_assumptions_in_request(self):
        q=("Assume that the inspection cartridge is a membrane filter. "
           "All membrane filters are separators. "
           "What type of device is the inspection cartridge?")
        c=("separator","motor")
        r=request(q,c)
        self.assertIsNotNone(r)
        self.assertEqual(select(r)[0],0)
        self.assertEqual(select(request(q,c[::-1]))[0],1)
        self.assertIsNone(select(request(
            "The inspection cartridge is a membrane filter. What type of device is the inspection cartridge?",c)))

    def test_bounded_forward_chain_and_source_provenance(self):
        q=("The left switch is active. The right switch is active. "
           "Which conclusion follows from these premises?")
        c=("The inspection sensor is enabled","The inspection sensor is not enabled")
        r=request(q,c)
        self.assertIsNotNone(r)
        a=_rows("manual-a","If the left switch is active and the right switch is active, then the controller is enabled.")
        b=_rows("manual-b","If the controller is enabled, then the inspection sensor is enabled.")
        self.assertIsNone(select(r,(a,)))
        result=select(r,(a,b))
        self.assertEqual(result[0],0)
        trace=str(result[1])
        self.assertIn("manual-a",trace)
        self.assertIn("manual-b",trace)
        self.assertIn("input-premise:1",trace)
        self.assertIn("input-premise:2",trace)
        self.assertIsNone(select(r,(a,b,_rows("negative","The right switch is not active."))))
        self.assertIsNone(select(r,(a,b,_rows("negative","The inspection sensor is not enabled."))))

    def test_local_scope_no_converse_or_partial_premise(self):
        c=("Yes","No")
        q=("The left switch is active. "
           "If the left switch is active and the right switch is active, then the controller is enabled. "
           "Is the controller enabled?")
        r=request(q,c)
        self.assertIsNotNone(r)
        self.assertIsNone(select(r))
        q=("The controller is enabled. "
           "If the left switch is active, then the controller is enabled. Is the left switch active?")
        self.assertIsNone(select(request(q,c)))
        self.assertIsNone(request("The controller is enabled. Unresolved caveat! Is the controller enabled?",c))
        self.assertIsNone(request('The controller is enabled. The technician claimed that the controller is ready. Is the controller enabled?',c))
        self.assertIsNone(request("The controller might be enabled. Is the controller enabled?",c))

    def test_same_entity_and_direction(self):
        q=("The controller is a component of the assembly. "
           "What is the component of the assembly?")
        c=("the controller","the cover")
        self.assertEqual(select(request(q,c))[0],0)
        q=("The assembly is a component of the controller. "
           "What is the component of the assembly?")
        self.assertIsNone(select(request(q,c)))

    def test_api_forward_reasoning_and_original_candidate_order(self):
        q=("The left switch is active. "
           "Which conclusion follows from these premises?")
        ref=参照記録("manual","Independent synthetic manual",
                       "If the left switch is active, then the inspection sensor is enabled.",
                       "synthetic test","test")
        c=["The inspection sensor is enabled","The inspection sensor is not enabled"]
        for choices in (c,c[::-1]):
            result=判断({"問い":q,"候補":choices},支援=支援設定(文書参照供給器((ref,))))
            self.assertEqual(result["状態"],"COMMIT",result)
            self.assertEqual(result["採用"]["本文"],c[0])
            self.assertTrue(any("文脈前提証明" in e["関係"] for e in result["支援観測"]["能力根拠"]))
            self.assertEqual(result["支援観測"]["推論作業記憶"]["route:discourse"],1)


if __name__=="__main__":
    unittest.main()
