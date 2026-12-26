# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_coalition_power import infer as coalition
from mmlu_epistemic_models import infer as epistemic
from mmlu_stable_matching import infer as matching
from mmlu_cognitive_mechanisms import infer as psychology
class TestModels(unittest.TestCase):
    def ok(self,fn,q,a,*wrong):
        p=fn(q,(*wrong,a));self.assertIsNotNone(p,q);self.assertEqual(p[0],len(wrong),(q,p))
    def test_coalition(self):
        s="Weighted voting game: quota=6; weights: a=4,b=3,c=2. "
        self.ok(coalition,s+"Calculate normalized Banzhaf index of a.","60%","33.33%","40%")
        self.ok(coalition,s+"Calculate Shapley-Shubik index for a.","2/3","50%","25%")
        self.ok(coalition,s+"Find Banzhaf swing count of a.","3","1","2")
        self.ok(coalition,s+"Which voter has veto power?","a","b","c")
        self.ok(coalition,s+"Which voter has the most normalized Banzhaf power?","a","b","c")
        self.ok(coalition,s+"How many winning coalitions are there?","3","4","2")
        self.ok(coalition,"Weighted voting system: quota=5; weights: a=5,b=1. Which voter is a dummy?","b","a")
        self.assertIsNone(coalition("Weighted voting system: quota=8; weights: a=5,b=1. Which voter is a dummy?",("a","b")))
    def test_epistemic(self):
        s="Epistemic model: worlds=[w1,w2,w3]; p is true in [w1,w2]; actual world=w1; information partitions: a=[w1,w2]|[w3]; b=[w1]|[w2,w3]. "
        for q,a in (("Does a know that p?","yes"),("Does b know p?","yes"),("Does everyone know that p?","yes"),("Is it common knowledge that p?","no"),("Does a know that b knows p?","no"),("Does b know that a knows p?","yes"),("Does a know not p?","no")):
            self.ok(epistemic,s+q,a,"yes" if a=="no" else "no")
        self.ok(epistemic,s+"How many worlds are possible for a?","2","1","3")
        self.assertIsNone(epistemic(s.replace("[w2,w3]","[w2]")+"Does b know p?",("yes","no")))
        self.assertIsNone(epistemic(s.replace("[w1]|[w2,w3]","[w1,w2]|[w2,w3]")+"Does b know p?",("yes","no")))
    def test_matching(self):
        s="One-to-one matching: group a: a=x>y; b=x>y. Group b: x=b>a; y=a>b. "
        self.ok(matching,s+"Using deferred acceptance with group A proposing, who is matched with a?","y","x")
        self.ok(matching,s+"If group B proposes using deferred acceptance, who is the partner of x?","b","a")
        self.ok(matching,s+"Using deferred acceptance with group A proposing, how many proposals are made?","3","2","4")
        self.ok(matching,s+"Which matching is stable?","a=y,b=x","a=x,b=y")
        self.ok(matching,s+"Given matching: a=x,b=y. How many blocking pairs exist?","1","0","2")
        self.ok(matching,s+"Given matching: a=x,b=y. Is this matching stable?","no","yes")
        self.assertIsNone(matching(s.replace("b=x>y","b=x>x")+"Which matching is stable?",("a=y,b=x","a=x,b=y")))
        # Two stable matchings: the proposer-side designation changes the output.
        t="Stable matching problem: side a: p=x>y; q=y>x. Side b: x=q>p; y=p>q. "
        self.assertIsNone(matching(t+"Which matching is stable?",("p=x,q=y","p=y,q=x")))
        self.ok(matching,t+"Using deferred acceptance with group A proposing, who is the partner of p?","x","y")
        self.ok(matching,t+"Using deferred acceptance with group B proposing, who is the partner of p?","y","x")
    def test_psychology(self):
        memory=[
          ("Old information interferes with recall of new information","proactive interference"),
          ("Later material interferes with retrieval of earlier information","retroactive interference"),
          ("A retrieval cue helps recall because it was also present when the memory was encoded","encoding specificity"),
          ("Recall is better when the environmental context at retrieval matches the context at encoding","context-dependent memory"),
          ("Recall is better when the internal state at retrieval matches the state at encoding","state-dependent memory"),
          ("An equal total amount of study time produces better later recall when distributed across separate sessions than when concentrated in one session","spacing effect"),
          ("Actively recalling learned material improves later retention more than rereading the same material with equal practice time","testing effect"),
          ("Items at the beginning of a list are recalled better than items in the middle","primacy effect"),
          ("The last items of a list are recalled better than middle items immediately after presentation","recency effect"),
          ("An individual retains how to perform a skill without being able to consciously describe the learning episodes","procedural memory"),
          ("A person consciously recalls a specific personally experienced event together with its time and place","episodic memory"),
          ("An individual retrieves general factual knowledge without recalling a particular learning episode","semantic memory"),
          ("A person remembers to carry out a previously formed intention at a later time","prospective memory"),
        ]
        social=[
          ("An observer overestimates personal causes of another person's behavior while underestimating situational causes","fundamental attribution error"),
          ("A person attributes their own successes to their own ability and their own failures to external circumstances","self-serving bias"),
          ("An individual explains their own behavior by situational causes but explains similar behavior in others by dispositional causes","actor-observer asymmetry"),
          ("A person's perceived personal responsibility to intervene decreases as the number of other potential helpers increases","diffusion of responsibility"),
          ("Each member of a group privately rejects a norm but mistakenly believes that most other members accept it","pluralistic ignorance"),
          ("An individual conforms to a group publicly to gain acceptance or avoid rejection while privately disagreeing","normative social influence"),
          ("A person adopts a group's judgment because they believe the group has more accurate information","informational social influence"),
          ("A person exerts less effort on a collective task when their individual contribution cannot be identified than when working alone","social loafing"),
          ("After group discussion, the group's average opinion becomes more extreme in the direction of its initial tendency","group polarization"),
          ("A decision group suppresses dissent and critical evaluation of alternatives to preserve unanimity or cohesion","groupthink"),
          ("A person experiences psychological discomfort from inconsistent beliefs and actions and changes an attitude to reduce that inconsistency","cognitive dissonance"),
        ]
        for pairs,t in ((memory,"memory phenomenon"),(social,"social psychological phenomenon")):
            for s,a in pairs:
                with self.subTest(a=a):self.ok(psychology,s+". Which "+t+" is illustrated?",a,"unrelated phenomenon")
        self.assertIsNone(psychology(memory[0][0]+". Which social phenomenon is illustrated?",("proactive interference","social loafing")))

class PublicSocialEpistemicR27(unittest.TestCase):
    def test_proof_routes(self):
        from mmlu_pro_proof import find_proof,verify_proof
        cases=[
        ("Weighted voting game: quota=6; weights: a=4,b=3,c=2. Calculate normalized Banzhaf index of a.",("60%","33.33%","40%")),
        ("Epistemic model: worlds=[w1,w2,w3]; p is true in [w1,w2]; actual world=w1; information partitions: a=[w1,w2]|[w3]; b=[w1]|[w2,w3]. Is it common knowledge that p?",("no","yes")),
        ("One-to-one matching: group a: a=x>y; b=x>y. Group b: x=b>a; y=a>b. Using deferred acceptance with group A proposing, who is matched with a?",("y","x")),
        ("Old information interferes with recall of new information. Which memory phenomenon is illustrated?",("proactive interference","retroactive interference","spacing effect")),
        ]
        for q,c in cases:
            with self.subTest(q=q):
                p=find_proof(q,c);self.assertIsNotNone(p,q);self.assertEqual(p.index,0)
                self.assertTrue(verify_proof(q,c,p))
                p=find_proof(q,c[::-1]);self.assertIsNotNone(p,q);self.assertEqual(p.index,len(c)-1)
                self.assertTrue(verify_proof(q,c[::-1],p))
