"""Original synthetic observations for general domain reasoning."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from contextlib import ExitStack
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_statement_models as acc
import mmlu_macro_equilibrium as mac
import mmlu_epidemiology_models as epi
import mmlu_decision_models as dec
import mmlu_quantified_reasoning as logic
from mmlu_pro_proof import find_proof,verify_proof

CASES=(
 (acc,"A firm has sales=$1,000, cogs=$400, operating expenses=$100. Calculate operating margin.",("40%","50%","60%"),1),
 (acc,"Sales=190; cogs=80; operating expenses=25; interest expense=10; income tax=15. Find net income.",("60","70","75"),0),
 (acc,"Current assets=800; current liabilities=400; inventory=200; prepaid expenses=100. What is quick ratio?",("1.25","2","1"),0),
 (acc,"Current assets=490; current liabilities=300. Calculate working capital.",("180","200","190"),2),
 (acc,"Assets=570; liabilities=320. Compute equity.",("230","250","270"),1),
 (acc,"Net income=30; average equity=200. Determine return on equity.",("10%","15%","20%"),1),
 (acc,"Net income=90; preferred dividends=10; weighted average shares outstanding=20. Calculate basic earnings per share.",("3.5","4","4.5"),1),
 (acc,"Beginning retained earnings=100; net income=30; dividends declared=20. Determine ending retained earnings.",("90","110","130"),1),
 (acc,"Opening cash=50; cash receipts=220; cash payments=180. Determine ending cash balance.",("80","90","100"),1),
 (acc,"Bank balance=800; deposits in transit=200; outstanding checks=90. Calculate adjusted bank balance.",("710","890","910"),2),
 (acc,"Book balance=600; bank collections=90; bank charges=10; nsf checks=30. Calculate adjusted book balance.",("650","670","680"),0),
 (acc,"Fixed costs=200; selling price per unit=20; variable cost per unit=10. Calculate break-even sales revenue.",("200","300","400"),2),
 (acc,"Fixed costs=200; selling price per unit=20; variable cost per unit=10; target profit=100. Find target sales units.",("20","30","40"),1),
 (acc,"Fixed costs=200; selling price per unit=20; variable cost per unit=10; quantity=40. Calculate margin of safety ratio.",("25%","50%","75%"),1),
 (acc,"Actual quantity=25; actual price=12; standard price=10. Compute materials price variance.",("$50 favorable","$25 unfavorable","$50 unfavorable"),2),
 (mac,"Keynesian model: autonomous consumption=100; mpc=0.8; investment=160; government spending=100; lump-sum taxes=50. Determine equilibrium income.",("1600","1800","1400"),0),
 (mac,"Autonomous consumption=200; mpc=0.75; investment=100; government=100; tax rate=20%; net exports=-20. Compute equilibrium income.",("850","950","1000"),1),
 (mac,"Mpc=0.8; tax rate=25%; change in government spending=40; change in taxes=10. Find change in equilibrium income.",("64","80","100"),1),
 (mac,"Mpc=0.75. Determine lump-sum tax multiplier.",("-4","-3","3"),1),
 (mac,"Mpc=0.75. Determine balanced-budget multiplier.",("0.25","1","4"),1),
 (mac,"Consumption=100; investment=20; government=30; exports=15; imports=5. Find gross domestic product.",("140","160","170"),1),
 (mac,"Real gdp=320; gdp deflator=125. Determine nominal gdp.",("256","385","400"),2),
 (mac,"Nominal gdp=400; real gdp=320. Determine gdp deflator.",("80","125","128"),1),
 (mac,"Old cpi=120; new cpi=126. Calculate inflation rate.",("5%","6%","8%"),0),
 (mac,"Real gdp=8400; population=120. Find real gdp per capita.",("60","70","80"),1),
 (mac,"Currency ratio=0.1; required reserve ratio=0.15; excess reserve ratio=0.025; monetary base=100. Find money supply.",("300","350","400"),2),
 (mac,"Demand quantity intercept=100; demand slope=2; supply intercept=20; supply slope=2; per-unit tax=4. Determine quantity after tax.",("52","56","60"),1),
 (mac,"Demand quantity intercept=100; demand slope=2; supply intercept=20; supply slope=2; per-unit tax=4. Determine deadweight loss from tax.",("4","8","12"),1),
 (epi,"Trial data: treatment events=10; treatment total=100; control events=20; control total=100. What is number needed to treat?",("10","20","5"),0),
 (epi,"Exposed events=24; exposed total=120; unexposed events=12; unexposed total=120. Find risk ratio.",("0.5","1","2"),2),
 (epi,"Exposed events=30; exposed total=100; unexposed events=20; unexposed total=100. Find odds ratio.",("12/7","7/12","3/2"),0),
 (epi,"True positives=75; false positives=15; true negatives=60; false negatives=25. What is sensitivity?",("70%","75%","80%"),1),
 (epi,"True positives=75; false positives=15; true negatives=60; false negatives=25. What is positive likelihood ratio?",("3","3.5","3.75"),2),
 (epi,"Prevalent cases=27; total population=450. Compute point prevalence.",("5%","6%","7%"),1),
 (epi,"New cases=5; person-time=250. Calculate incidence per 1000 person-years.",("2","20","200"),1),
 (epi,"Case subjects exposed=24; case subjects unexposed=16; exposed controls=15; unexposed controls=30. Find case-control odds ratio.",("2","3","4"),1),
 (dec,"Payoff matrix=[[5,9],[7,6]]; alternatives=[alpha,beta]; state probabilities=[0.25,0.75]. Determine best action under expected monetary value.",("alpha","beta","gamma"),0),
 (dec,"Payoff matrix=[[5,9],[7,6]]; alternatives=[alpha,beta]. Determine best action under maximin.",("alpha","beta","gamma"),1),
 (dec,"Payoff matrix=[[5,9],[7,6]]; actions=[alpha,beta]. Determine best action under minimax regret.",("alpha","beta","gamma"),0),
 (dec,"Payoff matrix=[[5,9],[7,6]]; actions=[alpha,beta]; probabilities=[0.25,0.75]. Determine expected value of perfect information.",("0","0.5","1"),1),
 (dec,"Prior probability=10%; sensitivity=80%; false positive rate=20%. What is posterior probability of event given positive?",("2/13","4/13","8/13"),1),
 (logic,"Premises: All painters are artists. No artists are judges. Some painters are occupants. Which conclusion follows logically?",("Some occupants are not judges","No occupants are artists","All judges are painters","Some judges are artists"),0),
 (logic,"Premises: Only readers are archivists. Some archivists are scholars. Which conclusion is entailed?",("Every reader is archivists","Some scholars are readers","No scholars are readers","Some readers are not archivists"),1),
 (logic,"Premises: All delegates are voters. No voters are interns. Individual A is delegates. Which statement must be true?",("Individual A is interns","Individual A is not interns","Individual A is not voters"),1),
 (logic,"Premises: All kites are colorful. Some kites are red. All red are bright. Which conclusion follows?",("Some colorful are bright","All colorful are bright","All bright are kites"),0),
 (logic,"Premises: No sprites exist. All sprites are hidden. Which conclusion must be true?",("No sprites are hidden","Some hidden are sprites","Some sprites are hidden"),0),
)
class GeneralDecisionModels(unittest.TestCase):
    def test_direct_original(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                p=mod.infer(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                self.assertEqual(mod.infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
                self.assertIsNone(mod.infer(q,c+(c[i],)))
    def test_integrated_and_prior_priority(self):
        for mod,q,c,i in CASES:
            with self.subTest(q=q):
                with ExitStack() as stack:
                    for name in ("statement_models","macro_equilibrium","epidemiology_models","decision_models","quantified_reasoning"):
                        stack.enter_context(patch("mmlu_pro_proof.infer_"+name,return_value=None))
                    old=find_proof(q,c)
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                if old is not None:self.assertEqual(p,old)
                self.assertTrue(verify_proof(q,c,p))
    def test_abstention(self):
        cases=(
          (acc,"Sales=100; sales=110; cogs=50. Find gross profit.",("50","60")),
          (acc,"Sales=100; cogs=50; donations=10. Find gross profit.",("50","40")),
          (acc,"Current assets=100; current liabilities=0. Find current ratio.",("0","1")),
          (acc,"Fixed costs=15; selling price per unit=3; variable cost per unit=1. Find break-even units.",("7","8")),
          (mac,"Mpc=1. Find spending multiplier.",("1","10")),
          (mac,"Currency ratio=0.1; reserve ratio=0.9; excess ratio=0.2. Determine money multiplier.",("1","2")),
          (epi,"Exposed events=120; exposed total=100; unexposed events=5; unexposed total=100. Determine risk ratio.",("12","24")),
          (epi,"Existing cases=5; total=200. Determine cumulative incidence.",("2.5%","5%")),
          (epi,"New cases=3; total=20. Determine prevalence.",("10%","15%")),
          (dec,"Payoff matrix=[[5,9],[7,6]]; actions=[alpha,beta]; probabilities=[0.2,0.6]. Determine best action under expected value.",("alpha","beta")),
          (dec,"Payoff matrix=[[5,9],[5,6]]; actions=[alpha,beta]. Determine best action under maximin.",("alpha","beta")),
          (dec,"Payoff matrix=[[5,9],[7,6]]; actions=[alpha,beta]. Determine minimum maximin.",("5","6")),
          (logic,"Premises: All painters are artists. Which conclusion follows?",("Some artists are painters","Some painters are artists")),
          (logic,"Premises: All painters are artists. No painters are artists. Some painters exist. Which conclusion follows?",("Some artists exist","All artists are painters")),
          (logic,"Premises: All painters are artists. Some painters exist. Which conclusion follows?",("Some artists exist","Some painters are artists")),
        )
        for mod,q,c in cases:
            with self.subTest(q=q): self.assertIsNone(mod.infer(q,c))

if __name__=="__main__":unittest.main()
