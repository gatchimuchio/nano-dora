import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.evalsafe.typed_field_memory import resolve,fields

class TypedFieldMemory(unittest.TestCase):
    def truth(self,q,b,truth):
        result=resolve(q.lower(),b)
        if truth is None:self.assertIsNone(result)
        else:
            self.assertIsNotNone(result)
            self.assertIs(result[0],truth)
    def test_multicolumn(self):
        rows=fields("Case ID: AB-123       Date: May 6, 2024       Name: A. Person")
        self.assertEqual([(x.line,x.column,x.label,x.value) for x in rows],[(1,0,"case id","AB-123"),(1,1,"date","May 6, 2024"),(1,2,"name","A. Person")])
    def test_conjunction(self):
        q="Does the document include the original report date and accession number for cross-reference?"
        b="Original Report Date: January 1, 2024\nOriginal Accession Number: AB-8923"
        self.truth(q,b,True)
        self.truth(q,b.replace("AB-8923","____"),False)
        self.truth(q,b+ "\nOriginal Accession Number: XY-123",None)
        self.truth(q,b.replace("Original Report Date","Collection Date"),None)
    def test_quantities(self):
        q="The document shows both a current premium amount and an adjusted premium amount as two distinct numeric figures."
        b="Your current annual premium: $4,321.00\nYour new annual premium: $4,500.00"
        self.truth(q,b,True)
        self.truth(q,b.replace("4,500","4,321"),False)
        self.truth(q,b.replace("new annual","new monthly"),None)
    def test_numeric(self):
        self.truth("Does the process duration exceed two hours?","Process duration: 2.5 hours",True)
        self.truth("Does the process duration exceed two hours?","Process duration: 2 hours",False)
        self.truth("Does the process duration exceed two hours?","Process duration: 120 minutes",None)
        self.truth("Does the process duration exceed two hours?","Process duration: 150 years",None)
        self.truth("Does the process duration exceed two hours?","Process duration: 120 minutes\nProcess duration: 150 minutes",None)
    def test_calendar(self):
        q="Was the initial report issued more than two years before this amendment?"
        self.truth(q,"Initial report date: Jan 4, 2020\nAmendment date: Jan 4, 2022",False)
        self.truth(q,"Initial report date: Jan 4, 2020\nAmendment date: Jan 5, 2022",True)
        self.truth(q,"Initial report date: 01/09/2020\nAmendment date: 01/10/2022",None)
    def test_weekdays(self):
        q="Office hours are scheduled on at least three different weekdays during the term."
        self.truth(q,"Office Hours: Mondays 1:00 PM, Thursdays 10:00 AM, and by appointment",False)
        self.truth(q,"Office Hours: Mondays 1:00 PM, Thursdays 10:00 AM, Fridays 9:00 AM",True)
        self.truth(q,"Office Hours: Mondays 1:00 PM, Tuesdays or Thursdays",None)
    def test_required_capacity_and_ratio(self):
        self.truth("The system must support at least 5,000 concurrent users.","PERF-001: Support 4,000 concurrent users with fast response",False)
        self.truth("The system must support at least 5,000 concurrent users.","PERF-001: Support 4,000 concurrent users with fast response\nPERF-002: Support 6,000 concurrent users",None)
        q="Did the operator's processing meet at least 80% of the expected throughput rate?"
        self.truth(q,"Average throughput rate: 800 kg/hr (Facility standard: 1,000 kg/hr)",True)
        self.truth(q,"Average throughput rate: 800 kg/hr (Facility standard: 1,000 gal/hr)",None)
    def test_part_ledger(self):
        q="The technician requisitioned fewer than three distinct part numbers in total."
        b="Parts requested:\nP/N X-123    Washer  QTY: 4    STOCK\nP/N Y-456    Piston QTY: 1    STOCK\n\nNotes: old P/N X-122"
        self.truth(q,b,True)
        self.truth(q,b+"\nP/N Y-457 Piston QTY: 1",None)
        self.truth(q,b.replace("Y-456","X-123"),None)
if __name__=="__main__":unittest.main()
