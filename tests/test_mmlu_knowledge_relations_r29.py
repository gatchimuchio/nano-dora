# SPDX-License-Identifier: Apache-2.0
"""Synthetic checks of domain knowledge predicates and exact graph relations."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_world_history_knowledge import G as hist
from mmlu_literary_knowledge import G as lit
from mmlu_art_knowledge import G as art

class KnowledgeRelations(unittest.TestCase):
    def assert_answer(self,g,q,options,i):
        p=g.infer(q,options)
        self.assertIsNotNone(p,(g.domain,q))
        self.assertEqual(p[0],i,(g.domain,q,p))
        reverse=g.infer(q,options[::-1])
        self.assertEqual(reverse[0],len(options)-i-1)
        self.assertEqual(reverse[1:],p[1:])
    def test_natural_queries(self):
        for g,q,c,i in (
          (hist,"Which historical concept refers to peasants bound to land who owe labor dues?",("guild system","serfdom","industrial revolution"),1),
          (hist,"What is the purpose of the putting-out system?",("organize dispersed household production","organize agrarian estate production"),0),
          (hist,"In which year was the Magna Carta issued?",("1492","1215","1648"),1),
          (hist,"Which document was adopted earliest?",("Universal Declaration of Human Rights","United Nations Charter","Magna Carta"),2),
          (hist,"Which treaty was signed in 1919?",("Maastricht Treaty","Treaty of Versailles","Treaty of Westphalia"),1),
          (lit,"Which literary device best describes repeated vowel sounds in nearby words?",("alliteration","assonance","metaphor"),1),
          (lit,"Which literary technique describes a story where audience knows what the character does not know?",("dramatic irony","verbal irony"),0),
          (lit,"Who wrote Jane Eyre?",("Emily Bronte","Charlotte Bronte","Jane Austen"),1),
          (lit,"Which novel was authored by Leo Tolstoy?",("Hamlet","War and Peace","Moby-Dick"),1),
          (lit,"In which language was the Tale of Genji originally written?",("Chinese","Japanese","Korean"),1),
          (art,"Which artistic technique describes pigment suspended in linseed oil?",("encaustic","fresco","oil painting"),2),
          (art,"Which architectural concept is characterized by pointed arches, ribbed vaults, and flying buttresses?",("gothic architecture","romanesque architecture"),0),
          (art,"Who painted the Birth of Venus?",("Raphael","Sandro Botticelli","Michelangelo"),1),
          (art,"Which painting was painted by Claude Monet?",("Guernica","Impression, Sunrise"),1),
        ):
            self.assert_answer(g,q,c,i)
    def test_all_declared_concepts(self):
        for g in (hist,lit,art):
            for item in g.items:
                for k in (0,-1):
                    text="; ".join(group[k] for group in item.criteria)
                    self.assert_answer(g,"Which concept best describes "+text+"?",(item.name,"unrelated answer"),0)
                    self.assert_answer(g,"What is "+item.name+"?",("unrelated answer",text),1)
    def test_abstention(self):
        self.assertIsNone(lit.infer("Who wrote Hamlet?",("William Shakespeare","Shakespeare","Cervantes")))
        self.assertIsNone(lit.infer("Who did not write Hamlet?",("Shakespeare","Cervantes")))
        self.assertIsNone(hist.infer("Which event occurred earliest?",("Treaty of Westphalia","Unknown event")))
        self.assertIsNone(hist.infer("Which historical concept refers to peasants who are not bound to land and owe labor dues?",("serfdom","feudalism")))
        self.assertIsNone(art.infer("Which artistic technique is characterized by colored pigment?",("fresco","tempera","oil painting")))
        self.assertIsNone(art.infer("What is the creator of an unknown work?",("Raphael","Da Vinci")))

if __name__=="__main__":unittest.main()
