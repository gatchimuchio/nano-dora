# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_philosophical_traditions_knowledge import G as phil
from mmlu_social_anthropological_knowledge import G as soc
from mmlu_political_economy_knowledge import G as econ
class KnowledgeRelationsR31(unittest.TestCase):
    def assert_answer(self,g,q,options,i):
        p=g.infer(q,options)
        self.assertIsNotNone(p,(g.domain,q))
        self.assertEqual(p[0],i,(g.domain,q,p))
        reverse=g.infer(q,options[::-1])
        self.assertEqual(reverse[0],len(options)-i-1)
        self.assertEqual(reverse[1:],p[1:])
    def test_queries(self):
        for g,q,c,i in (
          (phil,"Which philosophical concept is illustrated by different paradigms and no common neutral standard?",("falsifiability","incommensurability","instrumentalism"),1),
          (phil,"Which philosophical concept refers to choosing principles of justice without knowledge of own social position?",("negative liberty","veil of ignorance","difference principle"),1),
          (phil,"What is the function of the formal cause?",("explain organizing form","explain material composition"),0),
          (phil,"Who wrote the Critique of Pure Reason?",("David Hume","Immanuel Kant","John Locke"),1),
          (phil,"Which document was published earliest?",("A Theory of Justice","Discourse on Method","Being and Time"),1),
          (soc,"Which sociological concept refers to durable dispositions formed through social experience that guide practices?",("symbolic capital","habitus","social closure"),1),
          (soc,"Which anthropological concept refers to a married couple living near the wife's family?",("matrilocal residence","patrilocal residence","neolocal residence"),0),
          (soc,"Which sociological concept refers to specialized division of labor and interdependence of roles?",("organic solidarity","mechanical solidarity"),0),
          (soc,"Who wrote The Presentation of Self in Everyday Life?",("Max Weber","Erving Goffman","Emile Durkheim"),1),
          (econ,"Which economic concept describes lower-cost member imports that replace higher-cost domestic production?",("trade creation","trade diversion","rent seeking"),0),
          (econ,"Which economic policy refers to domestic production replaces imports under protective tariffs or quotas?",("import substitution industrialization","export-oriented industrialization"),0),
          (econ,"Which concept best describes past choices shape current options through self-reinforcing processes?",("path dependence","creative destruction","economic rent"),0),
          (econ,"In which year was the Wealth of Nations published?",("1798","1776","1936"),1),
          (econ,"Who wrote Development as Freedom?",("Amartya Sen","Milton Friedman","David Ricardo"),0),
        ):self.assert_answer(g,q,c,i)
    def test_all_conditions(self):
        for g in (phil,soc,econ):
            for item in g.items:
                for k in (0,-1):
                    text="; ".join(group[k] for group in item.criteria)
                    self.assert_answer(g,"Which concept best describes "+text+"?",(item.name,"unrelated answer"),0)
                    self.assert_answer(g,"What is "+item.name+"?",("unrelated answer",text),1)
    def test_refusals(self):
        self.assertIsNone(phil.infer("Which document was published earliest?",("A Theory of Justice","Leviathan by Hobbes","Unknown Work")))
        self.assertIsNone(soc.infer("Which sociological concept describes close personal ties?",("primary group","secondary group")))
        self.assertIsNone(econ.infer("Which economic approach protects domestic producers but not with tariffs quotas or other barriers?",("protectionism","industrial policy")))
        self.assertIsNone(econ.infer("Who wrote Wealth of Nations?",("Adam Smith","Adam Smith","John Keynes")))
if __name__=="__main__":unittest.main()
