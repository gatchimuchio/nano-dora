"""Independent source facts, no benchmark items or scoring keys."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe import relational_table as relation, proof
from modules import combined


class RelationalTableTests(unittest.TestCase):
    TABLE = ("Asset | Length | Category\n---|---|---\n"
             "alpha | 2 m | blue\nbeta | 350 cm | red\ngamma | 0.4 m | blue")

    def sample(self,q,choices,body,kind,expected,route=relation.propose):
        records=({"識別子":"source","本文":body},)
        result=route(q,choices,records,kind)
        if expected is None:
            self.assertIsNone(result);return
        self.assertIsNotNone(result)
        self.assertEqual(result.index,expected)
        reverse=route(q,choices[::-1],records,kind)
        self.assertIsNotNone(reverse)
        self.assertEqual(reverse.index,len(choices)-1-expected)
        self.assertEqual(reverse.rule,result.rule)
        self.assertEqual(reverse.facts,result.facts)

    def test_table_cell(self):
        q="What is the length for beta?"
        c=["350 cm: recorded measurement","2 m: recorded measurement"]
        self.sample(q,c,self.TABLE,"choice",0)
        self.sample(q,c,self.TABLE.replace("350 cm","2 m"),"choice",1)
        self.sample(q,c,self.TABLE+"\nbeta | 2 m | red","choice",None)
        self.sample(q,c,self.TABLE+"\n\nLength for beta: 2 m","choice",None)

    def test_aggregate(self):
        c=["5.9 m: aggregate","6.1 m: aggregate"]
        self.sample("What is the total length?",c,self.TABLE,"choice",0)
        self.sample("What is the total length?",c,self.TABLE.replace("0.4 m","0.6 m"),"choice",1)
        self.sample("What is the total length?",c,self.TABLE.replace("2 m","2 kg"),"choice",None)
        self.sample("What is the total length?",c,self.TABLE.replace("350 cm","___"),"choice",None)
        self.sample("What is the total length?",c,self.TABLE+"\nTotal | 5.9 m |","choice",None)

    def test_extremum_and_count(self):
        c=["alpha: entity","beta: entity","gamma: entity"]
        self.sample("Which asset has the highest length?",c,self.TABLE,"choice",1)
        self.sample("Which asset has the highest length?",c,self.TABLE.replace("350 cm","2 m"),"choice",None)
        self.sample("How many assets have length greater than 1 m?",
                    ["1: count","2: count"],self.TABLE,"choice",1)

    def test_comparison(self):
        c=["true: supported","false: refuted"]
        self.sample("Is the length for alpha less than the length for beta?",c,self.TABLE,"noul",0)
        self.sample("Is the length for alpha less than the length for beta?",c,self.TABLE.replace("350 cm","20 cm"),"noul",1)
        q="Is the load greater than maximum load?"
        body="Load: 4 kg\nMaximum load: 6 kg"
        self.sample(q,c,body,"noul",1)
        self.sample(q,c,body.replace("6 kg","3 kg"),"noul",0)
        self.sample(q,c,body.replace("6 kg","6 m"),"noul",None)
        self.sample(q,c,body+"\nMaximum load: 3 kg","noul",None)
        self.sample(q,c,body.replace("4 kg","about 4 kg"),"noul",None)

    def test_presence_and_missing(self):
        q="Does the report provide a contact address?"
        c=["true: supported","false: refuted"]
        self.sample(q,c,"Contact address: ___","noul",1)
        self.sample(q,c,"Contact address: Orion Lane","noul",0)
        self.sample(q,c,"Contact name: A. Person","noul",None)
        self.sample(q,c,"Contact address: Orion Lane\nContact address: ___","noul",None)

    def test_closed_rubric(self):
        q="What score should be assigned to the response time?"
        c=["0: greater than 5 seconds","1: at most 5 seconds"]
        self.sample(q,c,"Response time: 4 seconds","score",1)
        self.sample(q,c,"Response time: 6 seconds","score",0)
        self.sample(q,["0: at least 2 seconds","1: at most 5 seconds"],"Response time: 4 seconds","score",None)
        self.sample(q,["0: unacceptable","1: at most 5 seconds"],"Response time: 4 seconds","score",None)

    def test_integration(self):
        q="What is the total length?"
        choices=["5.9 m: aggregate","6.1 m: aggregate"]
        records=({"識別子":"source","本文":self.TABLE},)
        result=proof.propose(q,choices,records,"choice")
        self.assertIn("relational_table",result.rule)
        self.assertTrue(proof.verify(q,choices,records,"choice",result))
        self.assertTrue(combined.verify(q,choices,records,"choice",result))
        self.assertFalse(combined.verify(q,choices,({"識別子":"source","本文":self.TABLE.replace("0.4 m","0.6 m")},),"choice",result))

if __name__=="__main__":
    unittest.main()
