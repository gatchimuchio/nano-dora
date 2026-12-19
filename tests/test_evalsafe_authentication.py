import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.evalsafe.authentication import resolve
from modules.evalsafe.proof import propose, verify

class Authentication(unittest.TestCase):
    def test_dated_signature(self):
        q="Does the technician's signature appear on the form with a date indicating when they personally signed it?"
        b="Technician Signature: A. Smith    Date: 04/25/2025"
        self.assertTrue(resolve(q,b)[0])
        self.assertFalse(resolve(q,b.replace("A. Smith","____"))[0])
        self.assertIsNone(resolve(q,b.replace("04/25/2025","99/99/2025")))
        self.assertIsNone(resolve(q,b.replace("Technician","Supervisor")))
        self.assertIsNone(resolve(q,b+"\n"+b))
        c=("False: Not present","True: Present")
        materials=({"識別子":"sample","本文":b},)
        p=propose(q,c,materials,"noul")
        self.assertEqual(p.index,1)
        self.assertTrue(verify(q,c,materials,"noul",p))
    def test_distinct_fields(self):
        q="Does the form capture both the date the worker signs and the date the inspector signs as separate fields?"
        b="Worker Signature: _____  Date: _____\nInspector Signature: T. Jones  Date: May 5, 2025"
        self.assertTrue(resolve(q,b)[0])
        self.assertIsNone(resolve(q,b.splitlines()[0]))
        self.assertIsNone(resolve(q,b.replace("Inspector","Worker")))
    def test_comparison(self):
        q="Does the timestamped certification sequence indicate pilot review occurred after loadmaster signature?"
        b="DATE: 17 MAY 2025\nLOADMASTER CERTIFICATION:\nSignature: A. Smith    Time: 1115Z\nPILOT-IN-COMMAND ACKNOWLEDGMENT:\nPIC Signature: R. West    Time: 1215Z"
        self.assertTrue(resolve(q,b)[0])
        self.assertFalse(resolve(q,b.replace("1215Z","1015Z"))[0])
        self.assertIsNone(resolve(q,b+"\nFollowing day"))
        self.assertIsNone(resolve(q,b.replace("1215Z","2515Z")))
