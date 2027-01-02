# SPDX-License-Identifier: Apache-2.0
"""R44 adapter integration on authored independent synthetic inputs."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_r44_registry as r

class R44Registry(unittest.TestCase):
    def check(self,q,c,i):
        a=r.infer(q,c)
        self.assertIsNotNone(a,q)
        self.assertEqual(a[0],i)
        self.assertEqual(r.infer(q,c[::-1]),(len(c)-1-i,*a[1:]))
    def test_actual_reader_interoperability(self):
        self.check("What is the receivables turnover given net credit sales 1200 and average trade receivables 300?",("4","3"),0)
        self.check("All painters are artists. All artists are workers. Which conclusion necessarily follows?",("All painters are workers","Some painters are workers","No workers are painters"),0)
        self.check("What does a strain gauge do?",("measure strain","measure velocity"),0)
        self.check("The recorded sequence is 1, 3, 2, 2, 5. What is the population variance of the sequence?",("46/25","2"),0)
        self.check("Consider a linear thevenin equivalent source connected to a resistive load. Load resistance = 4 Ω; open circuit voltage = 12 V; internal resistance = 2 Ω. What is load power?",("16 W","6 W","32 W"),0)
    def test_conflicts_and_asymmetry_abstain(self):
        def left(q,c,**kw):return (c.index("A"),"law1","proof1","A")
        def right(q,c,**kw):return (c.index("B"),"law2","proof2","B")
        def same(q,c,**kw):return (c.index("A"),"law2","proof2","A")
        def asymmetric(q,c,**kw):return (0,"law","proof","A") if c[0]=="A" else None
        with patch.object(r,"_READERS",(left,right)):
            self.assertIsNone(r.infer("synthetic question",("A","B")))
        with patch.object(r,"_READERS",(left,same)):
            self.assertEqual(r.infer("synthetic question",("A","B"))[0],0)
        with patch.object(r,"_READERS",(left,asymmetric)):
            self.assertIsNone(r.infer("synthetic question",("A","B")))
        with patch.object(r,"_READERS",(asymmetric,left)):
            self.assertIsNone(r.infer("synthetic question",("B","A")))

if __name__=="__main__":
    unittest.main()
