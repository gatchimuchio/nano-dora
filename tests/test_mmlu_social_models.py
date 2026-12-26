"""Independent generated scenario tests; never derived from evaluation items."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_condition_entailment as logic
import mmlu_causal_graph as causal
import mmlu_policy_rules as policy
import mmlu_research_designs as research
import mmlu_workflow_capacity as workflow

LINE="A production line has three stages in series. Cutting takes 6 minutes per unit and has 2 identical parallel machines. Welding takes 4 minutes per unit and has 1 machine. Inspection takes 2 minutes per unit and has 1 machine."
CASES=(
(logic,"Premises: If the permit is valid, then the event is allowed. If the event is allowed, then the venue is open. The permit is valid. Which conclusion follows logically?",("The venue is open","The permit is not valid","The venue is not open"),0),
(logic,"Facts: The event is not allowed. The event is allowed if the plan is approved. Which conclusion follows logically?",("The plan is approved","The plan is not approved","The event is allowed"),1),
(logic,"Premises: The gate is open only if the code is correct. The gate is open. Which statement must be true?",("The code is not correct","The code is correct","The gate is not open"),1),
(logic,"Premises: The gate is open unless the timer is active. The timer is not active. Which conclusion must be true?",("The gate is open","The gate is not open","The timer is active"),0),
(logic,"Premises: The project is funded if and only if the report is accepted. The report is not accepted. Which statement must be true?",("The project is funded","The project is not funded","The report is accepted"),1),
(logic,"Premises: If the contract is valid and the payment is complete, then the account is settled. The contract is valid. The payment is complete. Which conclusion follows logically?",("The account is not settled","The account is settled","The payment is not complete"),1),
(logic,"Rules: If the permit is valid, the venue is open. Conclusion: the venue is open. Which additional assumption would make the conclusion follow logically?",("The permit is valid","The permit is not valid","The venue is not open"),0),
(logic,"Rules: The office is open or the alarm is active. Conclusion: the office is open. Which scenario is a counterexample to the conclusion?",("The alarm is active","The office is not open","The alarm is not active"),1),
(logic,"Premises: If the permit is valid, the venue is open. The venue is not open. Which statement cannot be true?",("The permit is not valid","The permit is valid","The venue is not open"),1),
(causal,"Causal graph: z causes x; z causes y; x causes y. Which set satisfies the back-door criterion for x on y?",("z","none","x"),0),
(causal,"Causal DAG: x causes m; y causes m; m causes z. Are x and y d-separated given z?",("yes","no"),1),
(causal,"Causal DAG: x causes m; y causes m; m causes z. Are x and y d-separated?",("yes","no"),0),
(causal,"Causal graph: x causes m; m causes y. Which variable is a mediator between x and y?",("x","m","y"),1),
(causal,"Causal graph: x causes m; m causes y. Which set satisfies the back-door criterion for x on y?",("m","none","y"),1),
(causal,"Causal graph: a causes x; a causes y; b causes y; b causes x. Which set satisfies the back-door criterion for x on y?",("a","b","a and b"),2),
(causal,"Causal graph: a causes b; a causes c; b causes d; c causes d; a causes d. How many directed causal paths are there from a to d?",("2","3","4"),1),
(causal,"Causal graph: a causes k; b causes k. Which variable is a collider between a and b?",("a","k","b"),1),
(causal,"Causal graph: z causes x; z causes y. Which variables d-separate x and y?",("none","z","x"),1),
(policy,"Hypothetical policy: The applicant is eligible if and only if age is at least 18 years and income is below $40000. The applicant is excluded if residency is nonresident. Applicant facts: age is 22 years; income is $30000; residency is resident. Is the applicant eligible?",("Yes","No"),0),
(policy,"Hypothetical policy: The applicant is eligible if and only if age is at least 18 years and income is below $40000. Applicant facts: age is 18 years; income is $40000. Is the applicant eligible?",("Yes","No"),1),
(policy,"Hypothetical policy: The application is eligible if and only if score is at least 60 points. The application is excluded if status is expired. Applicant facts: score is 90 points; status is expired. Is the application eligible?",("Yes","No"),1),
(policy,"Decision rules: Apply the first matching rule: If score is at least 80 points, then classify as gold. If score is at least 60 points, then classify as silver. Otherwise classify as bronze. Record: score is 75 points. Which category applies?",("Gold","Silver","Bronze"),1),
(policy,"Decision rules: Apply the first matching rule: If score is at least 80 points, then classify as gold. If score is at least 60 points, then classify as silver. Otherwise classify as bronze. Record: score is 85 points. Which category applies?",("Gold","Silver","Bronze"),0),
(policy,"Decision rules: Apply the first matching rule: If score is at least 80 points, then classify as gold. If score is at least 60 points, then classify as silver. Otherwise classify as bronze. Record: score is 30 points. Which category applies?",("Gold","Silver","Bronze"),2),
(policy,"Eligibility rules: The case is eligible if and only if membership is current or score is at least 90 points. Case facts: membership is expired; score is 90 points. Is the case eligible?",("Yes","No"),0),
(research,"Researchers randomly assign participants to a treatment group and a control group, then measure outcome scores. Which study design is described?",("randomized controlled trial","case-control study","cross-sectional study"),0),
(research,"Researchers select cases with disease and controls without disease, then compare prior exposure. Which study design is described?",("randomized controlled trial","case-control study","cross-sectional study"),1),
(research,"Researchers enroll exposed and unexposed participants free of the outcome, then follow them over time to compare incidence. Which study design is described?",("prospective cohort study","case-control study","retrospective cohort study"),0),
(research,"Researchers measure exposure and outcome in participants at a single point in time. Which study design is described?",("retrospective cohort study","case-control study","cross-sectional study"),2),
(research,"Researchers separate the population into mutually exclusive strata, then randomly select individuals from each stratum. Which sampling method is described?",("cluster sampling","stratified random sampling","systematic sampling"),1),
(research,"Researchers choose a random starting point on an ordered list, then select every 8th entry. Which sampling method is described?",("cluster sampling","systematic sampling","convenience sampling"),1),
(research,"Researchers administer the same test to the same participants on two occasions, then compare their scores across both occasions. Which type of reliability is being assessed?",("test-retest reliability","interrater reliability","internal consistency"),0),
(research,"Two raters independently score the same responses, then assess agreement between their ratings. Which type of reliability is being assessed?",("test-retest reliability","interrater reliability","internal consistency"),1),
(research,"Researchers check whether a new scale correlates strongly with another established measure of the same construct. Which type of validity is being assessed?",("discriminant validity","predictive validity","convergent validity"),2),
(research,"After a behavior, an aversive stimulus is removed, then the frequency of that behavior increases. Which conditioning process is illustrated?",("positive reinforcement","negative reinforcement","negative punishment"),1),
(research,"After a behavior, a stimulus is presented and the frequency of the behavior decreases. Which conditioning process is illustrated?",("positive punishment","negative reinforcement","negative punishment"),0),
(research,"A previously reinforced behavior is no longer followed by its reinforcer and the frequency of that behavior decreases. Which learning process is illustrated?",("extinction","classical conditioning","observational learning"),0),
(research,"The scale has equal intervals and an arbitrary zero. Which measurement scale is described?",("nominal","interval","ratio"),1),
(research,"Researchers manipulate the temperature and measure plant growth while holding the light intensity constant. Which is the dependent variable?",("temperature","plant growth","light intensity"),1),
(workflow,LINE+" What is capacity in units per hour?",("15","20","30"),0),
(workflow,LINE+" Which stage is the bottleneck?",("cutting","welding","inspection"),1),
(workflow,LINE+" What is cycle time at capacity in minutes?",("3","4","6"),1),
(workflow,LINE+" What is minimum processing time excluding waiting in minutes?",("6","10","12"),2),
(workflow,LINE+" Demand is 12 units per hour. What is throughput in units per hour?",("12","15","20"),0),
(workflow,LINE+" Demand is 12 units per hour. What is utilization of cutting?",("60%","80%","90%"),0),
(workflow,"A batch process requires 10 minutes of setup time per batch and 2 minutes of processing time per unit. Each batch contains 5 units. What is effective capacity in units per hour?",("10","15","20"),1),
)
INVALID=(
(logic,"Premises: If the permit is valid, the venue is open. The venue is open. Which statement must be true?",("The permit is valid","The permit is not valid")),
(logic,"Premises: The permit is valid. The permit is not valid. Which statement follows logically?",("The permit is valid","The venue is open")),
(logic,"Rules: If the permit is valid, the venue is open. Conclusion: the venue is open. Which additional assumption is sufficient for the conclusion?",("The venue is open","The permit is valid")),
(causal,"Causal graph: x causes m; m causes x. Are x and m d-separated?",("yes","no")),
(causal,"Causal graph: x causes m; m causes y. Which set satisfies the back-door criterion for x on y?",("m","y")),
(causal,"Causal graph: z causes x; z causes y. Are x and y d-separated given w?",("yes","no")),
(policy,"Hypothetical policy: The applicant is eligible if and only if age is at least 18 years and income is below $40000. Applicant facts: age is 22 years. Is the applicant eligible?",("yes","no")),
(policy,"Hypothetical policy: The applicant is eligible if and only if age is at least 18 years. Applicant facts: age is 240 months. Is the applicant eligible?",("yes","no")),
(policy,"Decision rules: Apply the first matching rule: If status is active, then classify as gold. If score is at least 60 points, then classify as silver. Otherwise classify as bronze. Record: score is 75 points. Which category applies?",("Gold","Silver","Bronze")),
(research,"Researchers randomly assign participants to a treatment group and a control group, then measure outcomes but assignment is not random. Which study design is described?",("randomized controlled trial","case-control study")),
(research,"After a behavior, a stimulus is removed. Which conditioning process is illustrated?",("negative reinforcement","negative punishment")),
(workflow,LINE.replace("2 identical parallel machines","2 machines")+" What is capacity in units per hour?",("15","20")),
(workflow,LINE+" What is throughput in units per hour?",("15","20")),
)
class SocialModels(unittest.TestCase):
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
    def test_causal_colliders(self):
        e=(("x","m"),("y","m"),("m","z"))
        self.assertTrue(causal.d_separated(e,"x","y",set()))
        self.assertFalse(causal.d_separated(e,"x","y",{"m"}))
        self.assertFalse(causal.d_separated(e,"x","y",{"z"}))
class SocialIntegration(unittest.TestCase):
    def test_proof_pipeline(self):
        from mmlu_pro_proof import find_proof,verify_proof
        for _,q,c,i in CASES:
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                self.assertTrue(verify_proof(q,c,p))

if __name__=="__main__":unittest.main()
