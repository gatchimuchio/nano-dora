# SPDX-License-Identifier: Apache-2.0
"""Independent prose, morphology, typed ontology and exact inference checks."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_narrative_solver import infer as narrative
from mmlu_natural_concepts import infer as natural
from mmlu_typed_statements import infer as statements
from mmlu_prose_quantifiers import infer as quant
from mmlu_prose_conditionals import infer as cond
from mmlu_linear_story import infer as story
from mmlu_prose_comparison import infer as compare
from mmlu_interval_relations import infer as intervals
from mmlu_semantic_ontology import Ontology
from mmlu_concept_graph import ConceptGraph,concept

CASES=(
(compare,"Mira is taller than Ben. Cy is shorter than Ben. Who is the tallest?",("Cy","Mira","Ben"),1),
(compare,"Mira is older than Ben. Ben is as old as Cy. Which statement must be true?",("Cy is older than Mira","Mira is older than Cy","Mira is as old as Cy"),1),
(intervals,"Intervals: A=[1,4); B=[3,7). What is the Allen interval relation of A to B?",("overlaps","during","meets"),0),
(intervals,"Intervals: A=[1,4); B=[4,7); C=[2,5). Find maximum number of simultaneous intervals",("1","2","3"),1),
(intervals,"Intervals: A=[1,4); B=[4,7). What is the total covered duration?",("6","7","4"),0),
(narrative,"A company reported net income of $1.2 million. Its average equity amounted to $6 million. What is its return on equity?",("20%","30%","40%"),0),
(narrative,"A firm has fixed costs of $600. Its selling price per unit is $20. Its variable cost per unit was $8. What is the firm's break-even units?",("50","40","60"),0),
(narrative,"A company had $900 in current assets and $300 in current liabilities. What is its current ratio?",("3","2","4"),0),
(natural,"The primary function of a Lewis base is to:",("proton donor","electron-pair donor","electron-pair acceptor"),1),
(natural,"Which one of the following best describes transcription?",("RNA polymerase uses a DNA template to synthesize RNA","the movement of water","formation of protein"),0),
(natural,"Which type belongs to the class of evolutionary mechanism?",("bottleneck effect","exocytosis","transcription"),0),
(natural,"What is the term used to describe committed transactions that persist after failures?",("atomicity","consistency","durability"),2),
(statements,"Which statement is false about transcription?",("Transcription does not produce RNA","Transcription produces RNA","Transcription occurs in the nucleus"),0),
(statements,"Which statement is true about a Lewis base?",("A Lewis base is responsible for electron-pair donor","A Lewis base does not produce RNA","A Lewis base occurs in the ribosome"),0),
(quant,"Every painter is an artist. No artists are judges. Mira is a painter. Which conclusion is necessarily true?",("Mira is a judge","Mira is not a judge","Mira is not an artist"),1),
(quant,"Not all cyclists are drivers. Every cyclist is a traveler. What logically follows?",("Some travelers are not drivers","No travelers are drivers","Every traveler is a driver"),0),
(cond,"If Mira arrives, then the meeting starts. The meeting does not start. Which conclusion necessarily follows?",("Mira arrives","Mira does not arrive","The meeting starts"),1),
(cond,"Either Mira arrives or Ben arrives, but not both. Mira arrives. What must be true?",("Ben arrives","Ben does not arrive","Mira does not arrive"),1),
(story,"Mira has twice as many marbles as Ben. Mira and Ben have 45 marbles in total. How many marbles does Mira have?",("30","15","20"),0),
(story,"Ana has 3 more stamps than Ben. Ben has 2 fewer stamps than Cy. Ana, Ben and Cy have 32 stamps altogether. How many stamps does Ana have?",("12","13","11"),0),
)

class NaturalLanguage(unittest.TestCase):
    def test_direct(self):
        for fn,q,c,i in CASES:
            with self.subTest(q=q):
                p=fn(q,c);self.assertIsNotNone(p,q)
                self.assertEqual(p[0],i)
                self.assertEqual(fn(q,c[::-1]),(len(c)-1-i,*p[1:]))
                self.assertIsNone(fn(q,c+(c[i],)))
    def test_missing_contradiction(self):
        for fn,q,c in (
          (compare,"Mira is taller than Ben. Cy is taller than Ben. Who is the tallest?",("Cy","Mira","Ben")),
          (compare,"Mira is taller than Ben. Ben is taller than Mira. Who is the tallest?",("Mira","Ben")),
          (compare,"Mira is older than Ben. Ben is heavier than Cy. Which statement must be true?",("Mira is older than Cy","Mira is heavier than Cy")),
          (intervals,"Intervals: A=[1,4); B=[4,2). What is the total covered duration?",("6","7","4")),
          (narrative,"A company reported net income of $1.2 million. A company has average equity of $6 million. What is its return on equity?",("20%","30%")),
          (narrative,"A company reported net income of $1.2 million. Its average equity amounted to $6 million. Its net income was $3 million. What is its return on equity?",("20%","50%")),
          (natural,"What is the term used to describe a transaction that did not persist after failure?",("atomicity","durability")),
          (statements,"Which statement is false about transcription?",("Transcription occurs in a lake","Transcription produces RNA")),
          (quant,"Every painter is an artist. What logically follows?",("Some artists are painters","Some artists are not painters")),
          (cond,"Either Mira arrives or Ben arrives. Mira arrives. What must be true?",("Ben arrives","Ben does not arrive")),
          (cond,"If Mira arrives, then the meeting starts. The meeting did not start. Which conclusion necessarily follows?",("Mira arrives","Mira does not arrive")),
          (story,"Mira has twice as many marbles as Ben. Mira and Ben have 45 stones in total. How many marbles does Mira have?",("30","15")),
          (story,"Mira has twice as many marbles as Ben. Mira and Ben have 44 marbles in total. How many marbles does Mira have?",("30","15")),
        ):
            with self.subTest(q=q):self.assertIsNone(fn(q,c))
    def test_cross_graph(self):
        a=ConceptGraph("one",(concept("alpha",parents="beta",features="small disk;spins fast",facts="function=turn wheel"),))
        b=ConceptGraph("two",(concept("beta",parents="gamma",features="wide ring;moves slowly"),))
        g=Ontology((a,b))
        self.assertEqual(g.ancestor_path("alpha","gamma"),("alpha","beta","gamma"))
        self.assertEqual(g.inverse("function","turn wheel"),("alpha",))
        self.assertTrue(g.describes("small disks spin fast","alpha"))
        self.assertFalse(g.describes("small disks do not spin fast","alpha"))
