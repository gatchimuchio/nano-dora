# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic mechanism and compositional model checks."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_legal_adjudication import infer as adjudication
from mmlu_legal_relationships import infer as legal
from mmlu_development_learning import infer as learning
from mmlu_sociological_mechanisms import infer as society
from mmlu_epistemology_metaphysics import infer as philosophy
from mmlu_political_institutions import infer as politics
from mmlu_relational_semantics import infer as relation

class HumanitiesDiagnostics(unittest.TestCase):
    def check(self,reader,q,c,correct=0):
        p=reader(q,c);self.assertIsNotNone(p,q);self.assertEqual(p[0],correct,(q,p))
        r=reader(q,c[::-1]);self.assertIsNotNone(r,q)
        self.assertEqual(r[0],len(c)-1-correct)
        self.assertEqual(p[1:],r[1:])
        self.assertIsNone(reader(q,c+(c[correct],)))
    def test_legal_process(self):
        cases=[
            ("A court has authority over a particular defendant. Which legal concept is described?",("personal jurisdiction","subject matter jurisdiction","standing")),
            ("The court's power to hear a specific type of case is the issue. Which legal concept is involved?",("subject matter jurisdiction","personal jurisdiction","standing")),
            ("An initially live controversy later ceased to exist. Which procedural doctrine applies?",("mootness","ripeness","standing")),
            ("A dispute is premature because it depends on a contingent future event. Which doctrine is illustrated?",("ripeness","mootness","claim preclusion")),
            ("A reviewing court independently evaluates a question of law. Which appellate standard applies?",("de novo review","clear error review","abuse of discretion review")),
            ("The appellate court reviews findings of fact for a definite and firm conviction of a mistake. Which appellate standard is described?",("clear error review","de novo review","abuse of discretion review")),
            ("An out-of-court statement is offered to prove the truth of the matter asserted. Which evidentiary concept is described?",("hearsay","effect on listener","direct evidence")),
            ("A statement made outside the current court is introduced to show its effect on the listener, not to prove the truth. Which evidence doctrine is illustrated?",("effect on listener","hearsay","direct evidence")),
        ]
        for q,c in cases:
            with self.subTest(q=q):self.check(adjudication,q,c)
        self.check(adjudication,"What is an example of personal jurisdiction?",("A court exercises authority over a particular defendant","A court has authority to hear a particular type of case","The controversy later vanished"))
        self.assertIsNone(adjudication("An out-of-court statement is not offered to prove the truth of the matter. Which doctrine is described?",("hearsay","effect on listener")))
    def test_legal_relationships(self):
        for scenario,answer,wrong in [
            ("A duty of reasonable care was breached, and the breach caused an injury","negligence","strict liability"),
            ("The employer is liable for an employee's negligent act within the scope of employment","vicarious liability","negligence"),
            ("An injury would not have occurred but for the conduct; but for the act the injury would not have occurred","actual cause","proximate cause"),
            ("Before performance is due there is an unequivocal refusal to perform","anticipatory repudiation","acceptance"),
            ("A contractual right is transferred to another party","assignment","delegation"),
            ("The contractual duty is transferred to another person","delegation","assignment"),
            ("All parties consent to a new contract, and the original obligation is discharged","novation","assignment"),
            ("A specified mental state is required for criminal liability","mens rea","actus reus"),
            ("A voluntary physical act is required for a criminal offense","actus reus","mens rea"),
            ("The remedy aims to restore a benefit conferred and prevent unjust enrichment","restitution","expectation damages")
        ]:
            q=scenario+". Which legal concept is illustrated?"
            with self.subTest(q=q):self.check(legal,q,(answer,wrong,"consideration"))
        self.assertIsNone(legal("A right is retained rather than transferred. Which contract concept applies?",("assignment","delegation")))
    def test_development(self):
        for scenario,answer in [
            ("Every correct response is reinforced","continuous reinforcement"),
            ("Only some responses are reinforced","intermittent reinforcement"),
            ("A reward is provided after every 5 responses","fixed ratio"),
            ("Reinforcement occurs after a varying number of responses around an average","variable ratio"),
            ("The first response is reinforced after a fixed time interval","fixed interval"),
            ("The first response is reinforced after an unpredictable time interval","variable interval"),
            ("An extinguished conditioned response reappears after a delay","spontaneous recovery"),
            ("A child searches for the hidden toy and knows the toy is hidden","object permanence"),
            ("The quantity remains the same despite a change in shape","conservation"),
            ("A child focuses only on one dimension and ignores another dimension","centration"),
            ("A learner cannot solve the task independently but can solve it with guidance from a teacher","zone of proximal development"),
            ("The learner observes a model and later imitates its behavior","observational learning"),
        ]:
            q=scenario+". Which psychological concept is illustrated?"
            with self.subTest(q=q):self.check(learning,q,(answer,"learned helplessness","self-efficacy"))
        self.assertIsNone(learning("The first response is reinforced at some point. Which learning schedule is described?",("fixed interval","variable ratio")))
    def test_sociology(self):
        for scenario,answer in [
            ("An individual with two social roles meets incompatible expectations","role conflict"),
            ("Within one social role there are competing demands","role strain"),
            ("A social status is assigned at birth","ascribed status"),
            ("A social position is earned through effort","achieved status"),
            ("A social rank is higher relative to the parents","intergenerational mobility"),
            ("A social position changes during one person's career","intragenerational mobility"),
            ("A person learns norms of a group in preparation for joining it","anticipatory socialization"),
            ("A person abandons previous values and adopts new values","resocialization"),
            ("An outcome is intended and recognized","manifest function"),
            ("A consequence is unintended and unrecognized","latent function"),
            ("A person judges another culture using the standards of their own culture","ethnocentrism"),
            ("An observer interprets another culture in terms of its own context","cultural relativism"),
            ("Technology advances rapidly while laws adapt slower","cultural lag")
        ]:
            q=scenario+". Which sociological phenomenon is illustrated?"
            with self.subTest(q=q):self.check(society,q,(answer,"anomie","cultural diffusion"))
        self.assertIsNone(society("The person simply holds a social position. Which status is illustrated?",("ascribed status","achieved status")))
    def test_philosophy(self):
        for scenario,answer in [
            ("Knowledge is derived primarily from sensory experience","empiricism"),
            ("Substantive knowledge is obtained by reason independent of empirical experience","rationalism"),
            ("Basic beliefs support non-basic beliefs and justify knowledge","foundationalism"),
            ("A web of beliefs supplies mutual support without privileged foundational beliefs","coherentism"),
            ("A justified belief is produced by a reliable belief-forming process","reliabilism"),
            ("Justified true belief fails to constitute knowledge when it is true by luck","gettier problem"),
            ("A proposition is true solely by virtue of the meanings of its words","analytic truth"),
            ("Mind and body are distinct substances, one mental","substance dualism"),
            ("A physical world contains one physical substance and irreducible mental properties","property dualism"),
            ("Mental states are identical to brain states","identity theory"),
            ("Mental states are defined by their causal role, relating inputs to behavior","functionalism"),
            ("Free will is compatible with causal determinism","compatibilism")
        ]:
            q=scenario+". Which philosophical position is described?"
            with self.subTest(q=q):self.check(philosophy,q,(answer,"nominalism","epiphenomenalism"))
        self.assertIsNone(philosophy("Free will is not compatible with determinism. Which philosophical position is described?",("compatibilism","hard determinism")))
    def test_institutions(self):
        for scenario,answer in [
            ("The constitutional division of power separates the national government and regional governments","federalism"),
            ("In a system the national government holds ultimate authority while local governments receive power that can be revoked","unitary system"),
            ("The legislative, executive and judicial functions are allocated among separate branches","separation of powers"),
            ("One branch can limit another branch to prevent concentration of power","checks and balances"),
            ("The cabinet is selected from parliament and remains dependent on confidence of parliament","parliamentary system"),
            ("Legislative seats are allocated in proportion to each party's vote share","proportional representation"),
            ("The candidate with the most votes wins even without an absolute majority","plurality electoral system"),
            ("Electoral district boundaries are redrawn to benefit one party","gerrymandering"),
            ("Districts have the same number of representatives but different populations","malapportionment"),
            ("Courts review legislation for consistency with the constitution","judicial review"),
            ("Aggression against one member is considered aggression against all and leads to a collective response","collective security"),
            ("International institutions reduce transaction costs and facilitate interstate cooperation","international institutionalism")
        ]:
            q=scenario+". Which political concept is illustrated?"
            with self.subTest(q=q):self.check(politics,q,(answer,"charismatic authority","constructivism"))
        self.assertIsNone(politics("Seats are allocated but not in proportion to party votes. Which electoral system is described?",("proportional representation","plurality electoral system")))

class RelationalSemantics(unittest.TestCase):
    def test_model_truth_and_count(self):
        base="Finite relational model: domain=[a,b,c]; p=[a,b]; q=[c]; r=[(a,b),(b,c)]; s/2=[]. "
        cases=[
            ("Is forall x: (p(x) -> exists y: r(x,y)) true?",("yes","no"),0),
            ("Is exists y: forall x: r(x,y) true?",("yes","no"),1),
            ("Is exists x: (p(x) and q(x)) true?",("true","false"),1),
            ("Is forall x: not s(x,x) true?",("true","false"),0),
            ("Is forall x: (x=x) true?",("true","false"),0),
            ("Is exists x: exists y: (r(x,y) and x!=y) true?",("true","false"),0),
            ("Is not exists x: (p(x) and q(x)) true?",("yes","no"),0),
            ("How many domain elements satisfy x: exists y: r(x,y)?",("1","2","3"),1),
            ("How many objects satisfy x: forall y: not r(y,x)?",("1","2","3"),0),
            ("Which formula is true?",("forall x: p(x)","exists x: q(x)","forall x: s(x,x)"),1),
            ("Which statement is false?",("exists x: q(x)","forall x: p(x)","exists x: p(x)"),1),
        ]
        for q,c,i in cases:
            with self.subTest(q=q):
                p=relation(base+q,c);self.assertIsNotNone(p,q);self.assertEqual(p[0],i)
                self.assertEqual(relation(base+q,c[::-1])[0],len(c)-1-i)
                self.assertIsNone(relation(base+q,c+(c[i],)))
    def test_refusals(self):
        base="Finite relational model: domain=[a,b]; p=[a]; r=[(a,b)]. "
        for q in ("Is true or r(x,x) true?","Is forall a: p(a) true?","Is forall x: p(x,x) true?","Is forall x: bad(x) true?","Is p(a) and r(a,b) junk true?"):
            self.assertIsNone(relation(base+q,("yes","no")))
        self.assertIsNone(relation(base+"Which formula is true?",("p(a)","bad(a)")))
        self.assertIsNone(relation("Finite relational model: domain=[a,b]; p=[]. Is p(a) true?",("yes","no")))

from mmlu_event_roles import infer as event_roles
class EventRoles(unittest.TestCase):
    check=HumanitiesDiagnostics.check
    def test_role_projection(self):
        for sent,role,answer,wrong in [
            ("The mechanic repaired the engine","agent","mechanic","engine"),
            ("The engine was repaired by the mechanic","agent","mechanic","engine"),
            ("The engine was repaired by the mechanic","patient","engine","mechanic"),
            ("Anna gave a book to Ben","recipient","Ben","book"),
            ("Anna gave Ben a book","theme","book","Ben"),
            ("A book was given to Ben by Anna","theme","book","Ben"),
            ("Ben was given a book by Anna","recipient","Ben","Anna"),
            ("The storm frightened Mara","experiencer","Mara","storm"),
            ("Mara was frightened by the storm","stimulus","storm","Mara"),
            ("Mara feared the storm","experiencer","Mara","storm"),
            ("The mechanic opened the box using a key","instrument","key","box"),
        ]:
            q='In the sentence "'+sent+'", which noun phrase is the '+role+'?'
            with self.subTest(q=q):self.check(event_roles,q,(answer,wrong,"clerk"))
    def test_abstention(self):
        for sentence in ("The mechanic and John repaired the engine","The mechanic repaired the engine with a wrench","The engine was repaired","The child repaired it","The child gave the book"):
            self.assertIsNone(event_roles(f'In the sentence "{sentence}", who is the agent?',("mechanic","child")))
