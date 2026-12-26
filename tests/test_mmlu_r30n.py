# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import sys, unittest, importlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
CASES=[
("relation","What was France's capital?",("Lyon","Paris","Rome"),1),
("relation","Macbeth was written by which writer?",("Dante","William Shakespeare","Homer"),1),
("join","Which country has the capital Cairo and is located in Africa?",("Japan","Egypt","France"),1),
("join","What is the capital of the country that is located in Africa and has the capital Cairo?",("Cairo","Paris","Tokyo"),0),
("temporal","How many years elapsed between Magna Carta and Treaty of Versailles?",("704","705","701"),0),
("temporal","Which event occurred after Magna Carta?",("Treaty of Versailles","Magna Carta"),0),
("temporal","Which sequence shows chronological order?",("Magna Carta, Treaty of Versailles","Treaty of Versailles, Magna Carta"),0),
("analogy","France is to Paris as Italy is to what?",("Rome","Berlin","Madrid"),0),
("taxonomy","To which category does feudalism belong?",("historical institution","chemical element","language family"),0),
("taxonomy","Which category includes both feudalism and tributary system?",("historical institution","economic model","art movement"),0),
("assertion","Which statement is false about Magna Carta?",("The year of Magna Carta was 1512.","The year of Magna Carta was 1215.","The location of Magna Carta was England."),0),
("assertion","Which claim is true?",("The capital of Japan is Cairo.","The capital of Egypt is Cairo.","The capital of Italy is Paris."),1),
]
CASES += [
("horn","Rules: if an object is blue and round, then it is smooth. Every object that is smooth is not rough. Cube is blue and round. Which conclusion necessarily follows?",("Cube is rough","Cube is not rough","Cube is red"),1),
("horn","Rules: if an object is blue, then it is square. Cone is blue. Cone is not square. Which conclusion necessarily follows?",("Cone is square","Cone is circular"),None),
("group_csp","Ada, Ben and Cal are each assigned to exactly one of the groups red and blue. Ada is in red. Ben and Ada are in different groups. Cal and Ben are in the same group. Which group is Cal in?",("red","blue","green"),1),
("group_csp","Ada, Ben and Cal are each assigned to exactly one of the groups red and blue. Exactly 1 people are in blue. How many assignments are possible?",("1","3","8"),1),
("relational_closure","Facts: Ana is an ancestor of Bea. Bea is an ancestor of Cal. Which statement must be true?",("Cal is an ancestor of Ana","Ana is an ancestor of Cal","Cal is an ancestor of Bea"),1),
("relational_closure","Facts: A is adjacent to B. B is adjacent to C. Which statement must be true?",("A is adjacent to C","B is adjacent to A"),1),
("table","Data: A mass is 1 kg. B mass is 850 g. C mass is 900 g. Which has the highest mass?",("A","B","C"),0),
("table","Data: A mass is 1.5 kg. B mass is 850 g. Calculate the difference in mass between A and B in g.",("650","750","350"),0),
("passage","Passage: The function of the rotor is to rotate the shaft. The rotor is located in the housing. According to the passage, what is the location of the rotor?",("housing","bearing","frame"),0),
("passage","Passage: The closure occurred because the river flooded. The inspection took place in the warehouse. According to the passage, why did the closure occur?",("the river flooded","the roof opened","the inspection"),0),
("passage","Passage: The location of the rotor is the housing. The location of the rotor is not the housing. According to the passage, what is the location of the rotor?",("housing","bearing"),None),
]
CASES += [
("equivalence","Which statement is logically equivalent to: If Ada arrives, then Ben leaves?",("If Ben does not leave, then Ada does not arrive","If Ben leaves, then Ada arrives","Ada arrives and Ben does not leave"),0),
("equivalence","Which statement is the negation of: All cats are mammals?",("Some cats are not mammals","No cats are mammals","Some cats are mammals"),0),
("voice","Convert to passive voice: The researcher measured the samples.",("The samples were measured by the researcher","The samples are measured by the researcher","The researcher was measured by the samples"),0),
("voice","Rewrite into active voice: The report was not written by her.",("She wrote the report","She did not write the report","She did not read the report"),1),
("description","A trade association sets standards of quality and regulates entry. This scenario most clearly illustrates which concept?",("guild system","serfdom","mercantilism"),0),
]
CASES += [
("spatial","Facts: B is 3 meters east of A. C is 3 meters north of B. In which direction is C from A?",("north","northeast","south"),1),
("spatial","Facts: B is 3 meters east of A. C is 4 meters north of B. What is the straight-line distance between C and A?",("3 meters","5 meters","7 meters"),1),
("calendar","How many days elapsed between February 28, 2024 and March 1, 2024?",("1","2","3"),1),
("calendar","Which year is a Gregorian leap year?",("1900","2000","2100"),1),
("signed_causal","In a monotone acyclic causal model: A increases B. B decreases C. If A increases, what happens to C?",("increases","decreases","unchanged"),1),
("logic_class","Which statement is a tautology?",("Ada arrives or Ada does not arrive","Ada arrives and Ada does not arrive","Ada arrives"),0),
]
CASES += [
("semantic_rewrite","Which mechanism is characterized by feedback information that counteracts a deviation and makes the system stable?",("negative feedback","positive feedback","open-loop control"),0),
("semantic_rewrite","Which biological process involves molecules of water passing through a partially permeable membrane due to a difference in solute concentrations?",("diffusion","osmosis","endocytosis"),1),
]
class R30Natural(unittest.TestCase):
    def test_each(self):
        for name,q,c,i in CASES:
            with self.subTest(name=name,q=q):
                fn=importlib.import_module("mmlu_r30n_"+name).infer
                p=fn(q,c)
                if i is None:self.assertIsNone(p);continue
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                rev=fn(q,tuple(reversed(c)))
                self.assertIsNotNone(rev)
                self.assertEqual(rev[0],len(c)-1-i)
                self.assertEqual(p[1:],rev[1:])
                self.assertIsNone(fn(q,(*c,c[i])))
if __name__=="__main__":unittest.main()
