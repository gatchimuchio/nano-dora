# SPDX-License-Identifier: Apache-2.0
"""Synthetic independent cases for deterministic social and conceptual models."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_social_choice import infer as vote,profile,winner
from mmlu_regression_effects import infer as regression
from mmlu_structural_counterfactual import infer as causal
from mmlu_linguistic_mechanisms import infer as linguistics
from mmlu_market_structure import infer as market
from mmlu_normative_reasoning import infer as moral

class ModelTest(unittest.TestCase):
    def ok(self,fn,q,a,*wrong):
        obs=fn(q,(*wrong,a));self.assertIsNotNone(obs,q);self.assertEqual(obs[0],len(wrong),(q,obs))
    def test_social_choice(self):
        source="Voter rankings: 5 voters: a>b>c; 4 voters: b>c>a; 3 voters: c>b>a. "
        for task,a in (("Which candidate wins under plurality?","a"),("Which candidate wins under Borda count?","b"),("Which candidate wins under instant-runoff?","b"),("Which candidate wins under two-round runoff?","b"),("Which candidate is the Condorcet winner?","b"),("Which candidate wins under veto?","b")):
            self.ok(vote,source+task,a,*[x for x in "abc" if x!=a])
        self.ok(vote,source+"How many voters prefer b to a?","7","4","5")
        self.ok(vote,source+"What is the Borda score for b?","16","13","12")
        self.ok(vote,source+"What is the first-choice vote share of a?","41.67%","50%","25%")
        self.assertIsNone(vote(source+"Which candidate wins under majority?",("a","b","c")))
        cycle="Voting profile: 2: a>b>c; 2: b>c>a; 2: c>a>b. "
        self.ok(vote,cycle+"Does a Condorcet winner exist?","no","yes")
        self.assertIsNone(vote(cycle+"Which candidate wins under instant-runoff?",("a","b","c")))
        self.assertIsNone(vote("Voting profile: 4:a>b; 3:b>c. Which candidate wins under plurality?",("a","b","c")))
    def test_regression(self):
        self.ok(regression,"Before-after study: treated before=10, treated after=18, control before=9, control after=12. Estimate difference-in-differences.","5","8","3")
        self.ok(regression,"Two-period study: treated before=10%, treated after=18%, control before=9%, control after=12%. What is the difference in changes?","5%","8%","3%")
        p="Linear interaction model: intercept=1, x coefficient=2, z coefficient=3, interaction coefficient=4. "
        self.ok(regression,p+"Predict y at x=2 and z=3.","38","15","18")
        self.ok(regression,p+"What is the slope of x when z=3?","14","2","11")
        self.ok(regression,p+"What is the marginal effect of z when x=2?","11","14","3")
        s="Two independent samples: group a mean=14, group a sd=4, group a n=16, group b mean=10, group b sd=4, group b n=16. "
        self.ok(regression,s+"Find pooled standard deviation.","4","8","16")
        self.ok(regression,s+"Calculate Cohen's d for a minus b.","1","4","0.25")
        self.ok(regression,s+"Find standard error of the difference in means.","1.414","2","0.707")
        self.assertIsNone(regression(s+"Calculate Cohen's d.",("1","-1")))
        r="Multiple regression: sample size=11, predictor count=2, r squared=0.6. "
        self.ok(regression,r+"Calculate adjusted r squared.","0.5","0.6","0.8")
        self.ok(regression,r+"Calculate overall F statistic.","6","3","8")
        self.assertIsNone(regression("Before-after study: treated before=10, treated after=18, control before=9. Estimate difference-in-differences.",("5","8")))
    def test_structural(self):
        s="Structural causal model: x=u+1; z=3*x; y=x+z+v. Fixed context: u=1; v=2. "
        self.ok(causal,s+"What is the value of y after setting x=4?","18","10","16")
        self.ok(causal,s+"Calculate total effect on y of changing x from 2 to 4.","8","2","6")
        self.ok(causal,s+"What is the counterfactual value of y under do(z=0)?","4","10","2")
        self.ok(causal,s+"What is the value of y under intervention x=4, z=0?","6","18","4")
        b="Structural causal model: a=u and v; b=a or w; c=not b. Exogenous values: u=true; v=true; w=false. "
        self.ok(causal,b+"What is the value of c after setting a=false?","true","false")
        self.assertIsNone(causal(b+"What is the value of c after setting a=0?",("true","false")))
        self.assertIsNone(causal("Structural causal model: a=b; b=a. Fixed context: u=1. What is the value of b after setting a=2?",("1","2")))
        self.assertIsNone(causal("Structural causal model: a=u+bad. Fixed context: u=1. What is the value of a after setting u=2?",("1","2")))
        self.assertIsNone(causal("Structural causal model: a=abs(u). Fixed context: u=1. What is the value of a after setting u=2?",("1","2")))
    def test_linguistic(self):
        pairs=[
          ("Two sounds occur in complementary distribution and are phonetically similar","phonological relationship","allophones"),
          ("Two segments contrast in the same phonological environment and the substitution changes meaning","phonological relationship","distinct phonemes"),
          ("Two words differ in exactly one sound in the same position and have different meanings","phonological phenomenon","minimal pair"),
          ("A segment becomes more similar to an adjacent sound in one or more features","phonological process","assimilation"),
          ("A sound becomes less similar to a neighboring sound in one or more features","phonological process","dissimilation"),
          ("Two adjacent segments exchange their order","phonological process","metathesis"),
          ("A sound is inserted between existing segments","phonological process","epenthesis"),
          ("A segment is omitted from the spoken form","phonological process","deletion"),
          ("An affix attaches to a stem, changes lexical category and forms a new lexeme","morphological process","derivation"),
          ("A morpheme attaches to a stem to mark tense without creating a new lexeme","morphological process","inflection"),
          ("A morpheme has multiple surface forms in different environments, all expressing the same grammatical function or meaning","morphological phenomenon","allomorphy"),
          ("Two existing word stems are combined to form a new lexeme","morphological process","compounding"),
          ("Part of the base is repeated to mark a grammatical or lexical contrast","morphological process","reduplication"),
          ("A word changes its word class without adding any affix","morphological process","conversion"),
          ("The truth of statement A guarantees the truth of statement B, but not vice versa","semantic relationship","entailment"),
          ("Statement A entails statement B and statement B entails statement A","semantic relationship","paraphrase"),
          ("Two statements cannot both be true but can both be false","semantic relationship","contrariety"),
          ("Two statements cannot both be true and cannot both be false","semantic relationship","contradiction"),
          ("A sentence takes a proposition for granted, and that proposition survives ordinary sentential negation","pragmatic phenomenon","presupposition"),
          ("A speaker conveys a proposition not literally asserted, by reliance on conversational cooperation, and the inference can be explicitly cancelled","pragmatic phenomenon","implicature"),
          ("An utterance has two interpretations because one word has distinct meanings","semantic phenomenon","lexical ambiguity"),
          ("An utterance has multiple interpretations because the words admit different syntactic structures","semantic phenomenon","syntactic ambiguity"),
        ]
        for s,t,a in pairs:
            with self.subTest(a=a):self.ok(linguistics,s+". Which "+t+" is illustrated?",a,"unrelated term","irrelevant concept")
        self.assertIsNone(linguistics(pairs[0][0]+". Which morphological process is illustrated?",("allophones","compounding")))
    def test_market(self):
        self.ok(market,"Market shares: [0.5,0.3,0.2]. Calculate HHI on a 0 to 10000 scale.","3800","10000","2500")
        self.ok(market,"Market share percentages: [50,30,20]. What is the Herfindahl-Hirschman index as a fraction?","0.38","0.50","0.80")
        self.ok(market,"Market shares: [0.5,0.3,0.2]. What is the 2-firm concentration ratio?","80%","30%","50%")
        self.ok(market,"Price: 12; marginal cost: 8. Calculate the Lerner index.","1/3","50%","20%")
        self.ok(market,"Price: 12; marginal cost: 8. Calculate markup on marginal cost.","50%","1/3","20%")
        s="Per-worker output: a can produce 10 apples or 20 pears; b can produce 6 apples or 18 pears. "
        self.ok(market,s+"Which country has comparative advantage in producing apples?","a","b")
        self.ok(market,s+"Which producer has comparative advantage in producing pears?","b","a")
        self.ok(market,s+"Which country has absolute advantage in producing pears?","a","b")
        self.ok(market,s+"Calculate the opportunity cost of one apples for a in units of pears.","2","3","0.5")
        self.ok(market,"Individual incomes: [0,0,3]. Calculate Gini coefficient of the population.","2/3","0.5","1")
        self.assertIsNone(market("Market shares: [0.6,0.6]. Calculate HHI on a 0 to 10000 scale.",("7200","10000")))
        self.assertIsNone(market("Market shares: [0.6,0.4]. Calculate HHI.",("5200","0.52")))
    def test_normative(self):
        pairs=[
            ("An ethicist judges actions as morally right or wrong solely on the basis of their consequences","consequentialism"),
            ("The decision maker chooses the particular action that maximizes aggregate welfare among everyone affected","act utilitarianism"),
            ("A moral theory selects moral rules based on their consequences of general adoption, then evaluates individual actions by conformity to those rules","rule utilitarianism"),
            ("An agent judges actions by conformity to duties even if violating those duties would produce better consequences","deontology"),
            ("A moral theory evaluates actions primarily by the character traits expressed by the agent rather than rules or consequences","virtue ethics"),
            ("A moral theory holds that each agent ought morally to maximize their own self-interest","ethical egoism"),
            ("A psychologist claims as a descriptive matter that every intentional action is ultimately motivated by self-interest","psychological egoism"),
            ("A philosopher argues that the truth of moral judgments depends on a culture's standards and that no culture-independent moral standard determines their truth","moral relativism"),
            ("An observer assesses fairness by the consistency and impartiality of the decision process rather than the distribution of outcomes","procedural justice"),
            ("An evaluator assesses fairness by the allocation of benefits and burdens among individuals rather than the decision process","distributive justice"),
            ("A judge interprets an enacted text by its ordinary public meaning rather than extrinsic purpose","textualism"),
            ("A court construes an enacted text by the purpose it was designed to achieve rather than a strictly literal reading","purposivism"),
        ]
        for s,a in pairs:
            t="form of justice" if "justice" in a else "interpretive approach" if a in ("textualism","purposivism") else "ethical approach"
            with self.subTest(a=a):self.ok(moral,s+". Which "+t+" is illustrated?",a,"unrelated concept")
        self.assertIsNone(moral(pairs[0][0]+". Which ethical theory is described?",("consequentialism","consequentialism")))

class PublicProofR26(unittest.TestCase):
    def test_proof_routes(self):
        from mmlu_pro_proof import find_proof,verify_proof
        cases=[
          ("Voter rankings: 5 voters: a>b>c; 4 voters: b>c>a; 3 voters: c>b>a. Which candidate wins under Borda count?",("b","a","c")),
          ("Before-after study: treated before=10, treated after=18, control before=9, control after=12. Estimate difference-in-differences.",("5","8","3")),
          ("Structural causal model: x=u+1; z=3*x; y=x+z+v. Fixed context: u=1; v=2. What is the value of y after setting x=4?",("18","10","16")),
          ("Two adjacent segments exchange their order. Which phonological process is illustrated?",("metathesis","epenthesis","deletion")),
          ("Market shares: [0.5,0.3,0.2]. Calculate HHI on a 0 to 10000 scale.",("3800","10000","2500")),
          ("A judge interprets an enacted text by its ordinary public meaning rather than extrinsic purpose. Which interpretive approach is illustrated?",("textualism","purposivism")),
        ]
        for q,c in cases:
            with self.subTest(q=q):
                p=find_proof(q,c);self.assertIsNotNone(p,q);self.assertEqual(p.index,0)
                self.assertTrue(verify_proof(q,c,p))
                p=find_proof(q,c[::-1]);self.assertIsNotNone(p,q);self.assertEqual(p.index,len(c)-1)
                self.assertTrue(verify_proof(q,c[::-1],p))
