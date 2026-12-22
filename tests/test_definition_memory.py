import unittest
from nanodora import 判断,支援設定,文書参照供給器
from minidora.参照 import 参照記録
from nanodora.definition_memory import describe,request,parse_definitions,DefinitionGraph
from nanodora.reasoning_memory import 推論作業記憶

class DefinitionMemoryTests(unittest.TestCase):
    def evidence(self,question,choices,texts):
        r=request(question,choices)
        self.assertIsNotNone(r)
        return DefinitionGraph(d for i,s in enumerate(texts) for d in parse_definitions(str(i),s)).evidence(r,choices)

    def test_change_direction_and_scope(self):
        q="When a precursor turns into a product, the process is called"
        choices=("conversion A","conversion B","conversion C")
        refs=["Conversion A: change from a precursor to a product.","Conversion B: change from a product to a precursor."]
        self.assertEqual(set(self.evidence(q,choices,refs)),{"conversion A"})
        self.assertFalse(self.evidence(q,choices,refs[1:]))
        self.assertFalse(self.evidence(q,choices,[refs[0].replace("change","possible change")]))
        self.assertFalse(self.evidence(q,choices,refs+["Conversion C: change from a precursor to a product."]))
        self.assertFalse(self.evidence(q,choices,refs+["Conversion A is not defined as change from a precursor to a product."]))
        self.assertFalse(request(q,("conversion A","Conversion A.")))
        self.assertNotEqual(describe("change from a precursor directly to a product"),describe("change from a precursor to a product"))
        self.assertNotEqual(describe("change from a precursor to a product if heated"),describe("change from a precursor to a product"))

    def test_transport_roles(self):
        p=describe("transfer of material from vessel A to vessel B")
        self.assertEqual(p.fields,("material","vessel a","vessel b"))
        self.assertNotEqual(p,describe("transfer of material from vessel B to vessel A"))
        self.assertNotEqual(p,describe("transfer of heat from vessel A to vessel B"))

    def test_quantity_ratio_preserves_endpoint_roles(self):
        ratio=describe("ratio of payload mass to container volume")
        self.assertEqual((ratio.relation,ratio.fields),("ratio",("payload mass","container volume")))
        self.assertEqual(ratio,describe("payload mass per unit container volume"))
        self.assertEqual(ratio,describe("quotient obtained by dividing payload mass by container volume"))
        self.assertNotEqual(ratio,describe("container volume per unit payload mass"))
        self.assertNotEqual(ratio,describe("ratio of total payload mass to container volume"))
        self.assertNotEqual(ratio,describe("ratio of payload mass to container volume when heated"))
        self.assertNotEqual(ratio,describe("ratio of payload mass to sum of container volume and reserve volume"))
        q="What is the term for payload mass per unit container volume?"
        c=("Index Alpha","Index Beta","Index Gamma")
        refs=["Index Alpha is the ratio of payload mass to container volume.",
              "Index Beta is the ratio of container volume to payload mass."]
        self.assertEqual(set(self.evidence(q,c,refs)),{c[0]})
        self.assertFalse(self.evidence(q,c,refs[1:]))
        self.assertFalse(self.evidence(q,c,refs+["Index Gamma is the ratio of payload mass to container volume."]))
        self.assertFalse(self.evidence(q,c,refs+["Index Alpha is not defined as ratio of payload mass to container volume."]))

    def test_operators_and_exact_operand_relationships(self):
        total=describe("sum of base cost and surcharge")
        self.assertEqual(total,describe("sum obtained by adding surcharge to base cost"))
        self.assertNotEqual(total,describe("product of base cost and surcharge"))
        product=describe("product of width and height")
        self.assertEqual(product,describe("product obtained by multiplying height by width"))
        difference=describe("difference obtained by subtracting reserve volume from capacity")
        self.assertEqual(difference.fields,("capacity","reserve volume"))
        self.assertNotEqual(difference,describe("difference obtained by subtracting capacity from reserve volume"))
        self.assertNotEqual(difference,describe("difference between capacity and reserve volume"))

    def test_quantity_definition_via_public_api(self):
        q="What is the term for payload mass per unit container volume?"
        c=["Index Alpha","Index Beta","Index Gamma"]
        r=参照記録("r","measurement glossary","Index Alpha is the ratio of payload mass to container volume.","synthetic measurement specification","test")
        out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器((r,))))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],c[0])
        self.assertTrue(any("定義関係記憶" in e["関係"] for e in out["支援観測"]["能力根拠"]))

    def test_no_subset_definition(self):
        q="Define a sample operation."
        c=("repeated addition of material","removal of material from tank")
        self.assertEqual(set(self.evidence(q,c,["Sample operation: repeated addition of material."])),{c[0]})
        self.assertFalse(self.evidence(q,c,["Sample operation: repeated addition of material under high pressure."]))

    def test_source_memory_and_hds(self):
        q="When a precursor turns into a product, the process is called"
        c=["conversion A","conversion B","conversion C"]
        r=参照記録("r","test","Conversion A: change from a precursor to a product.","independent test","test")
        memory=推論作業記憶()
        memory.observe((r,))
        self.assertEqual(memory.definitions("r"),memory.definitions("r"))
        self.assertEqual(memory.snapshot()["definition_reuse"],1)
        out=判断({"問い":q,"候補":c},支援=支援設定(文書参照供給器((r,))))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],c[0])
        self.assertTrue(any("定義関係記憶" in e["関係"] for e in out["支援観測"]["能力根拠"]))

if __name__=="__main__":unittest.main()
