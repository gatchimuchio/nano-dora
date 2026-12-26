# SPDX-License-Identifier: Apache-2.0
"""Independent module competition checks across the synthetic capability fixtures."""
import unittest
import test_mmlu_quant_extended_r29 as a
import test_mmlu_quant_extended_r30 as b
import test_mmlu_quant_extended_r31 as c

READERS=(a.graph,a.automata,a.modular,a.linear,a.codes,a.huffman,b.sample,b.actuarial,b.signal,b.control,b.query,b.network,b.diagnostics,b.dp,b.capital,c.joint,c.fault,c.bracket)

class ExtendedCross(unittest.TestCase):
    def test_all_synthetic_positive_cases(self):
        count=0
        def inspect(reader,q,c,*wrong):
            nonlocal count
            p=(c,*wrong)
            found=[(f,r[0]) for f in READERS if (r:=f(q,p)) is not None]
            self.assertEqual(found,[(reader,0)],(q,found))
            count+=1
        for cls in (a.ExtendedQuantR29,b.ExtendedQuantR30,c.ExtendedQuantR31):
            obj=cls()
            obj.check=inspect
            for name in dir(obj):
                if name.startswith("test_"):getattr(obj,name)()
        self.assertEqual(count,121)

    def test_identity_and_conditions(self):
        self.assertEqual(b.dp('Find Levenshtein edit distance between "Ab" and "ab"',("0","1"))[0],1)
        q="DFA: states=[x,y]; alphabet=[A]; start=x; accepting=[y]; transitions (state,symbol,next)=[(x,A,y),(y,A,y)]. Does the automaton accept word \"a\""
        self.assertIsNone(a.automata(q,("yes","no")))
        self.assertIsNone(b.network("A packet of size 100 bytes is transmitted over a link at 1 MBps. Find transmission delay in ms",("0.1","0.8")))
        self.assertIsNone(b.capital("Data: book value=$600, sale price=$400, tax rate=25%. Find after-tax sale proceeds",("450","400")))
        self.assertIsNone(b.sample("A box contains 10 items, of which 3 are marked. A random sample of 2 items is drawn without replacement. Find probability of exactly 1 defective item",("7/15","1/3")))
