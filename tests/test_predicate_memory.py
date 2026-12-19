import unittest
from nanodora import 判断,支援設定,文書参照供給器,Web検索供給器
from minidora.参照 import 参照記録
from nanodora.semantic_memory import hypotheses,parse_text,Clause
from nanodora.predicate_memory import parse_auxiliary,PredicateGraph
from nanodora.fact_graph import parse_facts
from nanodora.enumeration_memory import parse_enumeration

def graph(texts):
    ws=[];fs=[];rs=[]
    for i,text in enumerate(texts):
        rid="r"+str(i)
        ws.extend(parse_text(rid,text))
        a,b=parse_auxiliary(rid,text);ws.extend(a);rs.extend(b)
        fs.extend(parse_facts(rid,text))
    return PredicateGraph(ws,rs,fs)

class PredicateMemoryTests(unittest.TestCase):
    def test_nominal_relation_direction(self):
        p=hypotheses("Which of the following is a function of module A?",
                     ("flow control","pressure regulation"))[0]
        self.assertTrue(graph(["The function of module A is flow control."]).prove(p).supported)
        self.assertTrue(graph(["Flow control is a function of module A."]).prove(p).supported)
        self.assertFalse(graph(["The function of module B is flow control."]).prove(p).supported)
        self.assertTrue(graph(["The function of module A is not flow control."]).prove(p).contradicted)
        self.assertFalse(graph(["If enabled, the function of module A is flow control."]).prove(p).supported)
        self.assertFalse(hypotheses("Which of the following is NOT a function of module A?",("flow","pressure")))

    def test_universal_chain_scope_and_polarity(self):
        p=Clause("device A","control","flow","present")
        member="Device A is a regulator."
        rule="All regulators control flow."
        self.assertEqual(len(graph([member,rule]).prove(p).supported),2)
        self.assertFalse(graph([member,"A regulator controls flow."]).prove(p).supported)
        self.assertFalse(graph([member,"Some regulators control flow."]).prove(p).supported)
        self.assertFalse(graph([member,"If energized, all regulators control flow."]).prove(p).supported)
        self.assertFalse(graph([member,rule,"Device A is not a regulator."]).prove(p).supported)
        contradiction=graph([member,rule,"No regulators control flow."]).prove(p)
        self.assertTrue(contradiction.supported and contradiction.contradicted)
        self.assertFalse(graph([member,"No regulators do not control flow."]).prove(p).supported)

    def test_list_scope(self):
        text="The main types of equipment are:\n  * Pumps\n    * Bearings\n  * Valves"
        fs=parse_enumeration("r",text)
        self.assertEqual({f.subject for f in fs},{"pumps","valves"})
        self.assertFalse(parse_enumeration("r","Equipment\n * Pumps"))
        self.assertFalse(parse_enumeration("r","The types of equipment are:\n * Pumps\n * Not valves"))
        self.assertFalse(parse_enumeration("r","Possible types of equipment are:\n * Pumps"))
        self.assertFalse(parse_enumeration("r","The types of equipment are:\n * Pumps and valves"))

    def test_live_multistage_retrieval(self):
        calls=[]
        def search(q,n):
            calls.append(q)
            if q=="control flow":
                return [{"url":"https://example.test/rule","title":"fixture","text":"All regulators control flow."}]
            if q=="device A regulator classification":
                return [{"url":"https://example.test/member","title":"fixture","text":"Device A is a regulator."}]
            return []
        r=判断({"問い":"Which device controls flow?","候補":["device A","device B"]},
                支援=支援設定(Web検索供給器(search),外部通信=True,最大回復回数=4))
        self.assertEqual(r["採用"]["本文"],"device A")
        self.assertEqual(calls,["control flow","device A regulator classification"])
        self.assertEqual(r["支援観測"]["検索状態"]["MISSING_PREDICATE_QUERY"],1)
        witness=r["支援観測"]["能力根拠"][0]["根拠"]
        self.assertEqual(len(witness),2)

    def test_supplied_references_and_conflicting_rules(self):
        q={"問い":"Which device controls flow?","候補":["device A","device B"]}
        def decide(texts):
            refs=[参照記録("r"+str(i),"fixture",s,"fixture","fixture") for i,s in enumerate(texts)]
            return 判断(q,支援=支援設定(文書参照供給器(refs),最大回復回数=2))
        self.assertEqual(decide(["Device A is a regulator.","All regulators control flow."])["採用"]["本文"],"device A")
        self.assertIsNone(decide(["Device A is a regulator.","All regulators control flow.","No regulators control flow."])["採用"])
        self.assertIsNone(decide(["Device A is a regulator.","All regulators control flow.","Device B is a regulator."])["採用"])

if __name__=="__main__":unittest.main()
