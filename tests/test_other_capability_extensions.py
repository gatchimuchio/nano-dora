"""Independent synthetic tests for additional closed capability contracts."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.hle import proof as hle
from modules.paperclip import proof as paperclip
from modules.omniscience import proof as omniscience
from modules.symmetry import proof as symmetry


class MoreCapabilityTests(unittest.TestCase):
    def check(self,module,q,choices,materials,idx,kind="choice"):
        p=module.propose(q,choices,materials,kind)
        if idx is None:self.assertIsNone(p);return
        self.assertIsNotNone(p);self.assertEqual(p.index,idx)
        self.assertTrue(module.verify(q,choices,materials,kind,p))
        r=module.propose(q,choices[::-1],materials,kind)
        self.assertEqual(r.index,len(choices)-1-idx)
        self.assertTrue(module.verify(q,choices[::-1],materials,kind,r))

    def test_graph_tree_components_distance(self):
        graph="Let G be an undirected simple graph with vertices {A,B,C,D} and edges {(A,B),(B,C),(C,D),(D,A)}. "
        choices=("1","2","3","4","0","I don't know")
        self.check(hle,graph+"How many spanning trees does G have?",choices,(),3)
        self.check(hle,graph+"How many connected components does G have?",choices,(),0)
        self.check(hle,graph+"What is the shortest-path distance from A to C?",choices,(),1)
        self.check(hle,graph.replace(",(D,A)","")+"How many spanning trees does G have?",choices,(),0)
        self.check(hle,graph.replace(",(D,A)",",(B,A)")+"How many spanning trees does G have?",choices,(),None)
        self.check(hle,graph.replace("(D,A)","(D,Z)")+"How many spanning trees does G have?",choices,(),None)
        self.check(hle,graph.replace("(C,D),(D,A)","(A,C)")+"What is the distance from A to D?",choices,(),None)

    def test_discount_tax(self):
        doc=("Invoice\nItem | Quantity | Unit price | Discount rate | Net amount\n"
             "A | 2 | $50.00 | 10% | $90.00\nB | 2 | $25.00 | 20% | $40.00\n"
             "End items\nGross subtotal: $150.00\nLine discount total: $20.00\nNet subtotal: $130.00\n"
             "Invoice discount rate: 10%\nInvoice discount: $13.00\nTaxable amount: $117.00\n"
             "Sales tax rate: 10%\nSales tax: $11.70\nTotal: $128.70")
        opts=("$117.00","$128.70","$130.00","$150.00")
        materials=({"識別子":"document","本文":doc},)
        self.check(paperclip,"What is the total?",opts,materials,1)
        self.check(paperclip,"What is the taxable amount?",opts,materials,0)
        self.check(paperclip,"What is the total?",opts,({"識別子":"document","本文":doc.replace("$11.70","$11.71")},),None)
        self.check(paperclip,"What is the total?",opts,({"識別子":"document","本文":doc.replace("$90.00","$95.00")},),None)
        self.check(paperclip,"What is the total?",opts,(*materials,{"識別子":"guide","本文":"Other policy"}),None)

    def test_dimensional(self):
        self.check(omniscience,"Convert 2 m^3 to L.",("2 L","200 L","2000 L","20 L","I don't know"),(),2)
        self.check(omniscience,"Convert 1.25 g/cm^3 to kg/m^3.",("1250 kg/m^3","1.25 kg/m^3","125 kg/m^3","0.00125 kg/m^3","I don't know"),(),0)
        self.check(omniscience,"Convert 3 m^2 to cm^2.",("300 cm^2","30000 cm^2","300000 cm^2","3 cm^2","I don't know"),(),1)
        self.check(omniscience,"Convert 3 m^2 to cm.",("300 cm","30000 cm","300000 cm","3 cm","I don't know"),(),None)
        self.check(omniscience,"Convert 3 m^2 to cm^2.",("30000","30000 cm^2","300000 cm^2","3 cm^2","I don't know"),(),None)

    def test_exact_reply(self):
        q="Which reply should the assistant give?"
        choices=("abc","ABC","AbC","I don't know")
        materials=lambda user:({"識別子":"state","本文":"Tools: []\nUser: "+user},)
        self.check(symmetry,q,choices,materials('Reply with exactly "AbC".'),2)
        self.check(symmetry,q,choices,materials('Convert "AbC" to uppercase.'),1)
        self.check(symmetry,q,choices,materials('Convert "AbC" to lowercase.'),0)
        self.check(symmetry,q,("CbA","AbC","CBa"),materials('Reverse "AbC" character by character.'),0)
        self.check(symmetry,q,choices,materials('Respond to "AbC".'),None)

if __name__=="__main__":
    unittest.main()
