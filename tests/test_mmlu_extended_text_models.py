"""Original scenarios for definition scope, logical forms, bias, and stratification."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
import mmlu_definition_scope as definition
import mmlu_argument_forms as arg
import mmlu_bias_mechanisms as bias
import mmlu_stratified_comparisons as strat
REF="Reference definition: The object is a dax if and only if the object is red and the object is square."
DEF=("The object is a dax if and only if the object is red","The object is a dax if and only if the object is red and the object is square","The object is a dax if and only if the object is red and the object is square and the object is heavy")
TABLE="Stratified study: In stratum north, 9 of 10 in group a were successful and 80 of 100 in group b were successful. In stratum south, 30 of 100 in group a were successful and 2 of 10 in group b were successful."
CASES=(
(definition,REF+" Which proposed definition is too broad?",DEF,0),
(definition,REF+" Which proposed definition is too narrow?",DEF,2),
(definition,REF+" Which proposed definition is equivalent to the reference?",DEF,1),
(definition,REF+" Which proposed definition is circular?",(DEF[0],"The object is a dax if and only if the object is a dax and the object is red",DEF[2]),1),
(definition,REF+" Which proposed definition is both too broad and too narrow?",(DEF[1],"The object is a dax if and only if the object is blue",DEF[2]),1),
(definition,"Definition of alpha: the object is red and the object is square. Definition of beta: the object is red. Which relationship holds between alpha and beta?",("alpha and beta are equal","alpha is a proper subset of beta","beta is a proper subset of alpha"),1),
(definition,"Definition of alpha: the object is red. Definition of beta: the object is not red. Which relationship holds between alpha and beta?",("alpha and beta are equal","alpha and beta are disjoint","alpha and beta overlap but neither contains the other"),1),
(definition,"Category definitions: alpha: the object is red and the object is square; beta: the object is blue; gamma: the object is red and the object is not square. Case facts: the object is red; the object is square. Which category must the object belong to?",("alpha","beta","gamma"),0),
(arg,"Premises: If the gate is open, the room is lit. The room is lit. Conclusion: the gate is open. Which formal fallacy is committed?",("affirming the consequent","denying the antecedent","modus ponens"),0),
(arg,"Premises: If the gate is open, the room is lit. The gate is not open. Conclusion: the room is not lit. Which formal fallacy is committed?",("affirming the consequent","denying the antecedent","modus tollens"),1),
(arg,"Premises: If the gate is open, the room is lit. The room is not lit. Conclusion: the gate is not open. Which rule of inference is used?",("modus ponens","modus tollens","hypothetical syllogism"),1),
(arg,"Premises: If the gate is open, the room is lit. The gate is open. Conclusion: the room is lit. Which rule of inference is used?",("modus ponens","modus tollens","hypothetical syllogism"),0),
(arg,"Premises: If the gate is open, the room is lit. If the room is lit, the office is visible. Conclusion: If the gate is open, the office is visible. Which rule of inference is used?",("modus ponens","modus tollens","hypothetical syllogism"),2),
(arg,"Premises: The gate is open or the door is unlocked. The gate is not open. Conclusion: the door is unlocked. Which rule of inference is used?",("addition","disjunctive syllogism","modus tollens"),1),
(arg,"Premises: The gate is open and the door is unlocked. Conclusion: the gate is open. Which rule of inference is used?",("conjunction","simplification","addition"),1),
(arg,"Premises: If the gate is open, the room is lit. Conclusion: if the room is lit, the gate is open. Is the argument deductively valid?",("valid","invalid"),1),
(arg,"Premises: All artists are writers. Conclusion: all writers are artists. Which formal fallacy is committed?",("illicit conversion","existential fallacy","contraposition"),0),
(arg,"Premises: All artists are writers. Conclusion: some artists are writers. Which formal fallacy is committed?",("illicit conversion","existential fallacy","contraposition"),1),
(arg,"Premises: No artists are writers. Conclusion: no writers are artists. Which rule of inference is used?",("conversion","simplification","contraposition"),0),
(bias,"Participants with disease recall prior exposure more readily than controls. Which bias is illustrated?",("recall bias","publication bias","nonresponse bias"),0),
(bias,"More participants drop out from the treatment group than from the control group. Which threat to internal validity is illustrated?",("differential attrition","history effect","instrumentation"),0),
(bias,"The sampling frame excludes some members of the target population. Which bias is illustrated?",("recall bias","undercoverage","nonresponse bias"),1),
(bias,"Respondents differ from nonrespondents on the outcome. Which bias is illustrated?",("recall bias","undercoverage","nonresponse bias"),2),
(bias,"Participants know the hypothesis and change their behavior to match the expected result. Which phenomenon is illustrated?",("demand characteristics","placebo effect","regression to the mean"),0),
(bias,"Workers improve their performance simply because they are being observed. Which phenomenon is illustrated?",("demand characteristics","hawthorne effect","regression to the mean"),1),
(bias,"An individual estimates the frequency of an event based on how easily examples are recalled. Which heuristic is illustrated?",("availability heuristic","anchoring bias","representativeness heuristic"),0),
(bias,"An arbitrary initial number influences a later estimate, which is closer to the initial number. Which bias is illustrated?",("availability heuristic","anchoring bias","representativeness heuristic"),1),
(bias,"An individual seeks evidence that supports an existing belief and ignores contradictory evidence. Which cognitive bias is illustrated?",("anchoring bias","confirmation bias","nonresponse bias"),1),
(strat,TABLE+" Which group has the higher event rate in every stratum?",("a","b"),0),
(strat,TABLE+" Which group has the higher event rate overall?",("a","b"),1),
(strat,TABLE+" Is there a Simpson's paradox reversal?",("yes","no"),0),
(strat,TABLE+" Which paradox is illustrated?",("berkson's paradox","simpson's paradox","birthday paradox"),1),
(strat,TABLE+" What is the pooled event rate for group a?",("39/110","82/110","9/10"),0),
(strat,TABLE+" What is event rate for group b in stratum south?",("10%","20%","30%"),1),
(strat,TABLE+" Common stratum weights: north=60%, south=40%. What is the standardized event rate for group a?",("56%","66%","76%"),1),
(strat,TABLE+" What is pooled risk ratio for group a versus group b?",("39/82","82/39","1"),0),
)
INVALID=(
(definition,REF+" Which proposed definition is too broad?",(DEF[0],DEF[0],DEF[2])),
(definition,"Reference definition: The object is a dax if and only if the object is a dax. Which proposed definition is equivalent?",DEF),
(arg,"Premises: The gate is open. The gate is not open. Conclusion: the room is lit. Is this argument valid?",("yes","no")),
(arg,"Premises: All artists are writers. Conclusion: some artists are not writers. Which formal fallacy is committed?",("illicit conversion","existential fallacy","contraposition")),
(bias,"Participants recall prior exposure. Which bias is illustrated?",("recall bias","undercoverage","nonresponse bias")),
(bias,"The target population includes residents. The sampling frame excludes tourists. Which bias is illustrated?",("undercoverage","recall bias")),
(bias,"The individual might seek evidence that confirms an existing belief and ignore contradictory evidence. Which bias is illustrated?",("confirmation bias","anchoring bias")),
(strat,TABLE.replace("30 of 100","130 of 100")+" Which group has the higher event rate overall?",("a","b")),
(strat,TABLE+" What is the standardized event rate for group a?",("56%","66%","76%")),
(strat,TABLE.replace("group b were successful.","group c were successful.",1)+" Which group has the higher event rate overall?",("a","b")),
)
class ExtendedTextModels(unittest.TestCase):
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
class ExtendedIntegration(unittest.TestCase):
    def test_proofs(self):
        from mmlu_pro_proof import find_proof,verify_proof
        for _,q,c,i in CASES:
            with self.subTest(q=q):
                p=find_proof(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,i)
                self.assertTrue(verify_proof(q,c,p))

if __name__=="__main__":unittest.main()
