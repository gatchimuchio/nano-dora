# SPDX-License-Identifier: Apache-2.0
"""Original finite n-ary relation contracts; no evaluation corpus."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r46_relation_horn import infer

D="The domain consists of a,b,c,d. "
R=D+"Relation path contains (a,b),(b,c),(c,d). Relation path is transitive. "
S=D+"Fact: transfer(a,b,c,d). Fact: transfer(b,a,c,d). Rule: if transfer(?x,?y,?z,?w) then receives(?y,?z,?w). "
CASES=(
(R,"Is path(a,d)","yes","unknown"),
(R,"Is path(d,a)","unknown","no"),
(R,"Is not path(a,d)","no","unknown"),
(R,"What is the status of path(a,d)","entailed","undetermined"),
(R,"What is the status of path(d,a)","undetermined","contradicted"),
(R,"How many tuples are proven to satisfy path(?x,?y)","6","3"),
(R,"How many entities are proven to satisfy path(a,?x)","3","2"),
(R,"How many entities are proven to satisfy path(?x,a)","0","1"),
(R,"Which entity satisfies path(c,?x)","d","b"),
(R,"Which entity satisfies path(?x,b)","a","c"),
(R,"What are the provable entities satisfying path(a,?x)","{d,b,c}","{b,d}"),
(R,"What are the provable tuples satisfying path(?x,?y)","{(a,b),(a,c),(a,d),(b,c),(b,d),(c,d)}","{(a,b),(b,c),(c,d)}"),
(R,"Which statement follows","path(a,c)","path(d,b)"),
(R,"Which literal is undetermined","path(d,a)","path(a,d)"),
(S,"Is receives(b,c,d)","yes","no"),
(S,"Which entity satisfies receives(?x,c,d)","c","d"), # replaced below: two proven values, no unique
(S,"How many entities are proven to satisfy receives(?x,c,d)","2","1"),
(S,"What are the entities satisfying receives(?x,c,d)","{a,b}","{a,c}"),
(D+"a is a scientist. All scientist are professional. No professional are excluded. ","What is the status of excluded(a)","contradicted","undetermined"),
(D+"a is a scientist. All scientist are professional. No professional are excluded. ","Which statement is contradicted","excluded(a)","excluded(b)"),
(D+"a is not a scientist. Rule: if not scientist(?x) then outsider(?x). ","Is outsider(a)","yes","no"),
(D+"a is not a scientist. Rule: if not scientist(?x) then outsider(?x). ","Is outsider(b)","unknown","yes"),
(D+"Relation colleague contains (a,b). Relation colleague is symmetric. ","Is colleague(b,a)","yes","no"),
(D+"Relation equals is reflexive. Fact: equals(a,b). ","Is equals(c,c)","yes","unknown"),
(D+"Relation equals is reflexive. Fact: equals(a,b). ","How many tuples are proven to satisfy equals(?x,?y)","5","4"),
(D+"Relation parent contains (a,b),(b,c). Relation parent is inverse of relation child. ","Is child(b,a)","yes","no"),
(D+"Relation parent contains (a,b),(b,c). Relation parent is inverse of relation child. ","Is parent(c,b)","unknown","no"),
(D+"Fact: grant(a,b,c). Fact: owner(c,d). Rule: if grant(?x,?y,?z) and owner(?z,?w) then access(?y,?w). ","Which entity satisfies access(b,?x)","d","c"),
(D+"Fact: pair(a,a). Fact: pair(a,b). Rule: if pair(?x,?x) then selfbound(?x). ","Which entity satisfies selfbound(?x)","a","b"),
(D+"Fact: aok(a). Fact: bok(a). Fact: aok(b). Rule: if aok(?x) and bok(?x) then both(?x). ","How many entities are proven to satisfy both(?x)","1","2"),
(D+"Fact: aok(a). Fact: bok(a). Fact: aok(b). Rule: if aok(?x) and bok(?x) then both(?x). ","Is both(b)","unknown","no"),
(D+"Fact: links(a,b). Fact: links(b,c). Rule: if links(?x,?y) and links(?y,?z) then pair(?x,?z). Rule: if pair(?x,?z) then not separate(?x,?z). ","Is separate(a,c)","no","unknown"),
(D+"Fact: not eligible(b). Fact: applicant(b). Rule: if applicant(?x) and not eligible(?x) then rejected(?x). ","Is rejected(b)","yes","unknown"),
(D+"Fact: applicant(b). Rule: if applicant(?x) and not eligible(?x) then rejected(?x). ","Is rejected(b)","unknown","no"),
(D+"Fact: edge(a,b). Relation edge is functional. ","Is edge(a,b)","yes","no"),
(D+"Fact: edge(a,b). Relation edge is irreflexive. ","Is edge(a,a)","unknown","yes"),
(D+"Fact: edge(a,b). Relation edge is asymmetric. ","Is edge(b,a)","unknown","yes"),
(D+"Fact: edge(a,b). Fact: edge(c,d). ","Which tuple satisfies edge(?x,b)","a","c"),
(D+"Fact: edge(a,b). Fact: edge(c,d). ","How many tuples are proven to satisfy edge(?x,?x)","0","2"),
(D+"Fact: job(a,b,c). Rule: if job(?x,?y,?z) then tasked(?x,?z). ","Which tuple satisfies tasked(?x,?y)","(a,c)","(a,b)"),
(D+"Fact: edge(a,b). Rule: if edge(?x,?y) then verified(?y). ","What are the provable entities satisfying verified(?x)","{b}","{a}"),
)
CASES=tuple(x for x in CASES if x[1]!="Which entity satisfies receives(?x,c,d)")
class HornTests(unittest.TestCase):
    def test_guard_rejections(self):
        cases=(
            (D+"Fact: p(a). Fact: not p(a). Is p(a)?",("yes","no")),
            (D+"Fact: p(a). Rule: if p(?x) then q(?y). Is q(a)?",("yes","unknown")),
            (D+"Fact: p(a). Fact: p(a,b). Is p(a)?",("yes","no")),
            (D+"Fact: p(z). Is p(z)?",("yes","unknown")),
            (D+"Fact: p(a). Rule: if p(?x) then not p(?x). Is p(a)?",("yes","unknown")),
            (D+"Fact: edge(a,b). Fact: edge(a,c). Relation edge is functional. Is edge(a,b)?",("yes","no")),
            (D+"Fact: edge(a,b). Fact: edge(c,b). Relation edge is inverse functional. Is edge(a,b)?",("yes","no")),
            (D+"Fact: edge(a,a). Relation edge is irreflexive. Is edge(a,a)?",("yes","no")),
            (D+"Fact: edge(a,b). Fact: edge(b,a). Relation edge is asymmetric. Is edge(a,b)?",("yes","no")),
            (S+"Which entity satisfies receives(?x,c,d)?",("a","b")),
            (R+"Is path(a,d)?",("yes","true")),
            (R+"Which statement follows?",("path(a,c)","path(a,d)")),
            (R+"What are the provable entities satisfying path(a,?x)?",("{b,c,d}","{d,c,b}")),
        )
        for q,c in cases:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
    def test_long_join(self):
        # A synthetic four-edge chain; conclusion requires multiple premises
        # and multiple applications, not a list of stored answers.
        q=D+"Fact: r(a,b). Fact: r(b,c). Fact: r(c,d). Rule: if r(?x,?y) then reach(?x,?y). Rule: if reach(?x,?y) and r(?y,?z) then reach(?x,?z). Rule: if reach(?x,?z) and r(?z,?w) then extended(?x,?w). Is extended(a,d)?"
        p=infer(q,("yes","unknown"))
        self.assertIsNotNone(p)
        self.assertEqual(p[0],0)
        self.assertIn("reach(a,c)",p[2])
def attach():
    for i,(text,goal,yes,no) in enumerate(CASES):
        def case(self,text=text,goal=goal,yes=yes,no=no):
            p=infer(text+goal+"?",(yes,no))
            self.assertIsNotNone(p,(text,goal,yes,no));self.assertEqual(p[0],0)
            self.assertEqual(infer(text+goal+"?",(no,yes)),(1,*p[1:]))
            self.assertIsNone(infer(text+goal+"?",(yes,yes)))
        setattr(HornTests,"test_rule_%03d"%i,case)
attach()
