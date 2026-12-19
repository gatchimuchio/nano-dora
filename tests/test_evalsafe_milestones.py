import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'decision-index'))
from modules.evalsafe.milestones import resolve
class Milestones(unittest.TestCase):
    def test_award(self):
        q='does the procurement timeline include an anticipated contract award date rather than only a general award window?'
        body='Request for Proposal\nContract Award (anticipated): June 3, 2027'
        self.assertTrue(resolve(q,body)[0]);self.assertIsNone(resolve(q,body.replace('June 3, 2027','June 2027')));self.assertIsNone(resolve(q,body+'\nContract Award (anticipated): June 4, 2027'))
    def test_qa(self):
        q='does the document specify a formal q&a process that includes both (a) a question submission cutoff and (b) a date when answers will be issued to all vendors?'
        body='Procurement\nVendor Questions Deadline: June 3, 2027, 4:00 PM ET\nAnswers Posted: June 9, 2027\nAnswers will be visible to all registered vendors.'
        self.assertTrue(resolve(q,body)[0]);self.assertIsNone(resolve(q,body.replace('June 9','June 1')));self.assertIsNone(resolve(q,body.replace('all registered vendors','selected vendors')))
