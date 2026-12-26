"""Synthetic natural-language constraints; no real evaluation question content."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_ordered_constraints as order
import mmlu_set_population as sets

CASES=(
(order,"A, B, C, and D sit in a row. A is before B. C is immediately before A. D is after B. Who is second?",("D","A","B","C"),1),
(order,"Lia, Max, and Sol finish in a race with no ties. Lia finishes before Max. Which statement must be true?",("Max finishes after Lia","Sol finishes first","Max finishes before Sol"),0),
(order,"A, B, C, D are ranked in distinct positions. A is before B. C is immediately before B. D is after B. What is the rank of B?",("2","3","4"),1),
(order,"A, B, C, D sit in a row. A is first. D is last. B sits next to C. How many arrangements are possible?",("1","2","4"),1),
(order,"A, B, C, and D are arranged in a line from left to right. A is first. B is immediately to the right of A. D is 2 positions to the right of B. Which statement must be true?",("C is last","A is third","C is between B and D"),2),
(order,"A, B, C, and D stand in a line. A is second. C is between A and D. Which statement cannot be true?",("A is adjacent to C","D is last","B is last"),2),
(order,"A, B, C, D stand in a line. A is first. There are 2 people between A and D. Which order is possible?",("A,D,B,C","A,B,C,D","B,A,C,D"),1),
(order,"Ada, Bob, Cid finish in distinct places. Ada precedes Bob. Bob follows Cid. Which statement could be true?",("Cid finishes before Ada","Bob finishes first","Ada finishes last"),0),
(order,"A, B, C, D sit in a row. A is not first. A is immediately before B. C is last. Who must be first?",("A","B","D"),2),
(sets,"A survey of 100 students covers music and art. 60 study music. 50 study art. 20 study both. How many study neither?",("0","10","20"),1),
(sets,"A survey of 120 students asks about art, music, and dance. 50 study art. 60 study music. 30 study dance. 20 study art and music. 15 study art and dance. 12 study music and dance. 5 study all three. How many study at least one subject?",("93","98","103"),1),
(sets,"A survey of 100 people covers tea and coffee. 40 drink tea. How many drink not tea?",("40","50","60"),2),
(sets,"A study of 80 people covers tea and coffee. 40 drink tea. 30 drink coffee. 20 drink both. How many drink exactly one category?",("30","40","50"),0),
(sets,"A study of 100 students covers math, art, and music. 30 study only math. 20 study only art. 25 study only music. 10 study exactly two subjects. 5 study all three. How many study none?",("5","10","15"),1),
(sets,"A survey of 80 members concerns swimming and tennis. 45 play swimming. 40 play tennis. 10 play neither. How many play both?",("10","15","20"),1),
(sets,"A survey of 100 people covers tennis, chess, and golf. 50 play tennis. 55 play chess. 20 play tennis and chess. How many play tennis or chess?",("75","80","85"),2),
(sets,"A survey of 100 people covers art and music. 70 like art. 70 like music. 40 like both. How many like neither art nor music?",("0","10","20"),0),
(sets,"A survey of 100 students covers music, art, math, and history. 10 study only music. 15 study only art. 20 study only math. 25 study only history. How many study exactly one category?",("60","70","80"),1),
(sets,"A survey of 10 students covers art and music. 10 study art. 10 study music. How many study both?",("5","8","10"),2),
)
INVALID=(
(order,"A, B, C sit in a row. A is before B. B is before A. Who is first?",("A","B","C")),
(order,"A, B, C sit in a row. A is before B. Who is first?",("A","B","C")),
(order,"A, B, C sit in a row. A is before B; A may travel by bus. Who is first?",("A","B","C")),
(order,"A, B, C finish in a race. A finishes before B. Who is first?",("A","B","C")),
(order,"A, B, C sit in a row. A is before B. Which statement could be true?",("A is first","C is first","B is first")),
(sets,"A survey of 100 people covers tea and coffee. 40 drink tea. How many drink tea and coffee?",("10","20","30")),
(sets,"A survey of 100 people covers tea and coffee. 90 drink tea. 90 drink coffee. 30 drink both. How many drink neither?",("0","10","20")),
(sets,"A survey of 100 people covers tea and coffee. 30 drink tea. 40 drink juice. How many drink tea?",("20","30","40")),
(sets,"A survey of 100 people covers tea and coffee. 40 drink tea. 50 drink tea. How many drink coffee?",("20","30","40")),
(sets,"A survey of 100 people covers tea and coffee. 30 drink both tea or coffee. How many drink both?",("20","30","40")),
)
class TextModels(unittest.TestCase):
    def test_synthetic(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                p=mod.infer(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(i,p[0])
                self.assertEqual(mod.infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
                self.assertIsNone(mod.infer(q,c+(c[i],)))
    def test_abstain(self):
        for mod,q,c in INVALID:
            with self.subTest(q=q):self.assertIsNone(mod.infer(q,c))
if __name__=="__main__":unittest.main()

class TextModelIntegration(unittest.TestCase):
    def test_proof_pipeline(self):
        from mmlu_pro_proof import find_proof, verify_proof
        for _,q,c,i in CASES:
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                self.assertTrue(verify_proof(q,c,p))
