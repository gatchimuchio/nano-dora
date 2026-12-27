# SPDX-License-Identifier: Apache-2.0
"""The late scientific source adapter consumes only independently witnessed facts."""
import unittest
from minidora.参照 import 参照記録
from nanodora.reference_reasoning import prove_extended_reference_relations as prove
from nanodora.reference_reasoning import prove_reference_relations as old

def ref(text,i,title="Independent synthetic record"):
    return 参照記録(str(i),title,text,"synthetic source","test")

CASES=(
 ("What is the total mass of Vessel A, Vessel B, and Vessel C?",("9 kg","8 kg"),
  ("The mass of Vessel A is 2 kg.","The mass of Vessel B is 3000 g.","The mass of Vessel C is 4 kg.")),
 ("What is the ratio of mass of Rotor A to mass of Rotor B?",("3:2","2:3"),
  ("The mass of Rotor A is 6 kg.","The mass of Rotor B is 4 kg.")),
 ("What is the product of force of Slider A and distance of Slider A?",("15 J","12 J"),
  ("The force of Slider A is 5 N.","The distance of Slider A is 3 m.")),
 ("Which process produces amber crystals and uses clean water?",("Process A","Process B"),
  ("Process A produces amber crystals.","Process A uses clean water.","Process B uses clean water.")),
)
class ExtendedScienceReference(unittest.TestCase):
    def test_cases(self):
        for q,c,d in CASES:
            with self.subTest(q=q):
                rs=tuple(ref(x,i) for i,x in enumerate(d))
                self.assertIsNone(old(q,c,rs))
                p=prove(q,c,rs);self.assertIsNotNone(p)
                self.assertEqual(p.index,0);self.assertTrue(p.law.startswith("source_extended_"))
                self.assertFalse(p.direct)
                rev=prove(q,c[::-1],rs[::-1])
                self.assertEqual((rev.index,rev.law,rev.trace),(len(c)-1,p.law,p.trace))
                self.assertIsNone(prove(q,(*c,c[0]),rs))
    def test_independent_conflicting_missing(self):
        q,c,d=CASES[0];rs=tuple(ref(x,i) for i,x in enumerate(d))
        self.assertIsNone(prove(q,c,rs[:2]))
        self.assertIsNone(prove(q,c,rs[:2]+(ref(d[-1],2,"answer key"),)))
        self.assertIsNone(prove(q,c,rs+(ref("The mass of Vessel A is 3 kg.",3),)))
        self.assertIsNone(prove(q,c,rs+(ref("The mass of Vessel A is 2 kg.",2),)))
if __name__=="__main__":unittest.main()
