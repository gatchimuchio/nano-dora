# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_geographical_knowledge import G as geo
from mmlu_religious_knowledge import G as rel
from mmlu_international_law_knowledge import G as law
from mmlu_language_structure_knowledge import G as ling

class KnowledgeRelationsR30(unittest.TestCase):
    def assert_answer(self,g,q,options,i):
        p=g.infer(q,options)
        self.assertIsNotNone(p,(g.domain,q))
        self.assertEqual(p[0],i,(g.domain,q,p))
        reverse=g.infer(q,options[::-1])
        self.assertEqual(reverse[0],len(options)-i-1)
        self.assertEqual(reverse[1:],p[1:])
    def test_independent_queries(self):
        for g,q,c,i in (
          (geo,"Which geographic concept describes an area organized around interactions with a central node?",("formal region","functional region","perceptual region"),1),
          (geo,"Which geographic concept best describes lines connecting points of equal values?",("dot density map","cartogram","isoline map"),2),
          (geo,"What is the capital city of Australia?",("Sydney","Canberra","Melbourne"),1),
          (geo,"Which country has Brasilia as its capital?",("Argentina","Brazil","Paraguay"),1),
          (geo,"Which continent is the Atacama Desert located in?",("Asia","South America","Africa"),1),
          (rel,"Which religious concept refers to voluntary renunciation for spiritual discipline?",("pilgrimage","asceticism","monasticism"),1),
          (rel,"What is the function of langar?",("provide egalitarian communal meals","honor deceased lineage members"),0),
          (rel,"In which language was the Analects written?",("Classical Chinese","Sanskrit","Arabic"),0),
          (rel,"Which religious tradition is the Avesta associated with?",("Sikhism","Judaism","Zoroastrianism"),2),
          (law,"Which legal concept refers to general practice of states accepted as law?",("treaty","customary international law","reservation"),1),
          (law,"Which international legal concept best describes a neutral third party who facilitates negotiations without imposed binding decision?",("arbitration","mediation","adjudication"),1),
          (law,"What is the headquarters of the International Labour Organization?",("Geneva","London","Paris"),0),
          (law,"Which international court is headquartered in Strasbourg?",("International Court of Justice","European Court of Human Rights","International Criminal Court"),1),
          (law,"In which year was the Vienna Convention on the Law of Treaties adopted?",("1945","1969","1998"),1),
          (ling,"Which linguistic concept refers to the smallest distinctive writing unit in a writing system?",("morpheme","phoneme","grapheme"),2),
          (ling,"Which linguistic concept describes a complete closure of airflow followed by release of closure?",("fricative","stop consonant"),1),
          (ling,"Which grammatical phenomenon is characterized by one morpheme expressing multiple grammatical features?",("fusional morphology","agglutination"),0),
        ):
            self.assert_answer(g,q,c,i)
    def test_all_declared_conditions(self):
        for g in (geo,rel,law,ling):
            for item in g.items:
                for k in (0,-1):
                    text="; ".join(group[k] for group in item.criteria)
                    self.assert_answer(g,"Which concept best describes "+text+"?",(item.name,"unrelated answer"),0)
                    self.assert_answer(g,"What is "+item.name+"?",("unrelated answer",text),1)
    def test_relations(self):
        count=0
        for g in (geo,rel,law):
            for e in g.entities:
                for kind,values in e.facts:
                    prompts={
                        "capital":"What is the capital of {}?",
                        "location":"Where is {} located?",
                        "seat":"What is the headquarters of {}?",
                        "function":"What is the function of {}?",
                        "domain":"What is the subject of {}?",
                        "language":"In which language was {} written?",
                        "year":"What is the year of {}?",
                    }
                    if kind not in prompts:continue
                    self.assert_answer(g,prompts[kind].format(e.name),(values[0],"unrelated answer"),0)
                    count+=1
        self.assertGreater(count,280)
    def test_refusals(self):
        self.assertIsNone(geo.infer("Which country has a large population?",("China","India")))
        self.assertIsNone(geo.infer("What is the capital of Bolivia?",("Sucre","La Paz","sucre")))
        self.assertIsNone(rel.infer("Which religious tradition is not associated with the Avesta?",("Zoroastrianism","Judaism")))
        self.assertIsNone(ling.infer("Which linguistic term best describes a consonant?",("fricative","affricate")))
        self.assertIsNone(law.infer("Which law term describes a treaty not in force that is performed in good faith?",("pacta sunt servanda","reservation")))
if __name__=="__main__":unittest.main()
