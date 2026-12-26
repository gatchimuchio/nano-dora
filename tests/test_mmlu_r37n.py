# SPDX-License-Identifier: Apache-2.0
"""Independent constructed observations for R37 finite structure solvers."""
from pathlib import Path
import sys,unittest,importlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
A="Argumentation framework: arguments={a,b,c}; attacks={a->b,b->a,b->c}. "
F="Balanced two-level factorial design: factors=(a,b); replicates=3; means: (-,-)=2; (+,-)=4; (-,+)=6; (+,+)=12. "
C="Formal context: objects={o1,o2,o3}; attributes={a,b}; incidence: o1={a,b}; o2={a}; o3={b}. "
P="Capacity-constrained Petri net: places=(a,b); capacity=(1,1); initial=(1,0); transitions: go(pre=(1,0),post=(0,1)); back(pre=(0,1),post=(1,0)). "
D="Positive Datalog: facts: edge(a,b); edge(b,c); edge(c,d); rules: path(?x,?y) :- edge(?x,?y); path(?x,?z) :- path(?x,?y) & edge(?y,?z). "
R="Rough set system: universe={a,b,c,d,e}; equivalence classes: {a,b}; {c,d}; {e}; target={a,b,c}. "
CASES=[
("argument_count",A+"How many preferred extensions exist?",("2","1","3")),
("argument_count",A+"How many stable extensions exist?",("2","1","3")),
("argument_extension",A+"Which set is an admissible extension?",("{a,c}","{a,b}","{c}")),
("argument_acceptance",A+"Is argument a skeptically accepted under preferred semantics?",("no","yes")),
("argument_acceptance",A+"Is argument a credulously accepted under preferred semantics?",("yes","no")),
("argument_defense",A+"Does {a} defend argument c?",("yes","no")),
("argument_defense",A+"Does {c} defend argument c?",("no","yes")),
("argument_label",A+"What is the label of argument a in the grounded labeling?",("undecided","in","out")),
("argument_maximum",A+"What is the maximum cardinality of an admissible set?",("2","1","3")),
("factorial_main_effect",F+"What is the main effect of a?",("4","2","6")),
("factorial_interaction",F+"What is the factorial interaction effect of a,b?",("2","4","6")),
("factorial_simple_effect",F+"What is the simple effect of a at b=+?",("6","2","4")),
("factorial_sum_squares",F+"What is the treatment sum of squares for a,b?",("12","16","4")),
("factorial_marginal",F+"What is the marginal mean for b=+?",("9","6","12")),
("factorial_model_prediction",F+"What is the fitted mean at (+,-)?",("4","2","12")),
("factorial_grand_mean",F+"What is the grand mean?",("6","4","9")),
("concept_extent",C+"What is the extent of attribute set {a}?",("{o1,o2}","{o1}","{o2,o3}")),
("concept_intent",C+"What is the intent of object set {o1,o3}?",("{b}","{a}","{}")),
("concept_closure",C+"What is the closure of attribute set {a}?",("{a}","{b}","{a,b}")),
("concept_implication",C+"Does attribute set {a} imply {b}?",("no","yes")),
("concept_confidence",C+"What is the confidence of attribute rule {a} -> {b}?",("1/2","1/3","2/3")),
("concept_support_rate",C+"What is the support fraction of attribute set {a,b}?",("1/3","1/2","2/3")),
("concept_count",C+"How many formal concepts exist?",("4","3","6")),
("concept_meet",C+"What is the intent of the meet of concepts with intents {a} and {b}?",("{a,b}","{}","{a}")),
("concept_join",C+"What is the intent of the join of concepts with intents {a} and {b}?",("{}","{a,b}","{b}")),
("petri_reachability",P+"Is marking (0,1) reachable?",("yes","no")),
("petri_reachability",P+"Is marking (0,0) reachable?",("no","yes")),
("petri_distance",P+"What is the minimum number of firings to reach marking (0,1)?",("1","0","2")),
("petri_marking_count",P+"How many markings are reachable?",("2","1","4")),
("petri_deadlock",P+"Is a deadlock reachable?",("no","yes")),
("petri_liveness",P+"Is transition go live?",("yes","no")),
("petri_enabled",P+"Is transition back enabled at marking (1,0)?",("no","yes")),
("petri_reversible",P+"Is the net reversible?",("yes","no")),
("petri_execution",P+"What is the final marking after firing go,back,go?",("[0,1]","[1,0]","[0,0]")),
("petri_conservation",P+"Is weight vector (1,1) a place invariant?",("yes","no")),
("datalog_entailment",D+"Is path(a,d) entailed?",("yes","no")),
("datalog_entailment",D+"Is path(d,a) entailed?",("no","yes")),
("datalog_count",D+"How many tuples satisfy predicate path?",("6","4","3")),
("datalog_new_count",D+"How many new facts are derived?",("6","3","9")),
("datalog_round",D+"In which round is path(a,d) first derived?",("3","2","1")),
("datalog_projection",D+"What is the set of values of ?x satisfying path(?x,d) & edge(?x,?y)?",("{a,b,c}","{a,b}","{d}")),
("datalog_join_count",D+"How many assignments satisfy path(?x,?y) & edge(?y,?z)?",("3","6","2")),
("datalog_essential_fact",D+"Is base fact edge(b,c) necessary to entail path(a,d)?",("yes","no")),
("rough_lower",R+"What is the lower approximation?",("{a,b}","{c}","{a,b,c}")),
("rough_upper",R+"What is the upper approximation?",("{a,b,c,d}","{a,b,c}","{a,b,c,d,e}")),
("rough_boundary",R+"What is the boundary region?",("{c,d}","{c}","{a,b}")),
("rough_negative",R+"What is the negative region?",("{e}","{d,e}","{d}")),
("rough_accuracy",R+"What is the approximation accuracy?",("1/2","2/3","3/4")),
("rough_definable",R+"Is the target exactly definable?",("no","yes")),
("rough_membership",R+"What is the rough membership of c?",("1/2","1","0")),
]
NEGATIVE=[
("argument_acceptance","Argumentation framework: arguments={a}; attacks={a->a}. Is argument a skeptically accepted under stable semantics?",("yes","no")),
("argument_count",A.replace("b->c","b->z")+"How many preferred extensions exist?",("2","1")),
("factorial_main_effect",F.replace("; (+,+)=12","")+"What is the main effect of a?",("4","6")),
("factorial_interaction",F+"What is the factorial interaction effect of a,a?",("4","6")),
("factorial_simple_effect",F+"What is the simple effect of a at a=+?",("4","6")),
("concept_count",C.replace("; o3={b}","")+"How many formal concepts exist?",("4","3")),
("concept_meet",C+"What is the intent of the meet of concepts with intents {z} and {b}?",("{a,b}","{}")),
("concept_confidence",C.replace("o1={a,b}","o1={a}").replace("o3={b}","o3={}")+"What is the confidence of attribute rule {b} -> {a}?",("0","1")),
("petri_execution",P+"What is the final marking after firing back?",("[0,1]","[1,0]")),
("petri_reachability",P.replace("capacity=(1,1)","capacity=(0,1)")+"Is marking (0,1) reachable?",("yes","no")),
("petri_distance",P+"What is the minimum number of firings to reach marking (0,0)?",("0","2")),
("datalog_entailment",D.replace("path(?x,?y) :- edge(?x,?y)","path(?x,?z) :- edge(?x,?y)")+"Is path(a,d) entailed?",("yes","no")),
("datalog_count",D.replace("edge(c,d)","edge(c,d,e)")+"How many tuples satisfy predicate path?",("6","3")),
("datalog_essential_fact",D+"Is base fact edge(a,b) necessary to entail path(d,a)?",("yes","no")),
("rough_lower",R.replace("{c,d}","{b,c,d}")+"What is the lower approximation?",("{a,b}","{c,d}")),
("rough_accuracy",R.replace("target={a,b,c}","target={}")+"What is the approximation accuracy?",("0","1")),
]
CTX="binary probabilistic forecasts with paired realized outcomes"
OBS="predicted probability vector=[1/4,3/4]; realized binary outcome vector=[0,1]"
M=CTX+": "+OBS+". Find mean brier score"
X="each participant pays its submitted bid; highest bid receives allocation"
Y="bids are submitted without observing competitors bids; winner pays its own bid"
CASES.extend([
("model_sectioned",f"Goal: mean brier score. Observations: {OBS}. Context: {CTX}.",("1/16","1/4","1/2")),
("model_scenario_rank",f"Exact scenarios with a common model: Scenario a: {M}. Scenario b: {M.replace('[1/4,3/4]','[0,1]')}. Scenario c: {M.replace('[1/4,3/4]','[1/2,1/2]')}. Which scenario has the largest output?",("c","a","b")),
("model_counterfactual_direction",f"Baseline: {M}. Change only: predicted probability vector=[0,1]. Does the output increase, decrease, or remain unchanged?",("decrease","increase","remain unchanged")),
("model_missing_field",f"Model with one missing observation: {M.replace('[1/4,3/4]','[@missing,3/4]')}. Allowed numeric values={{0,1/4,1/2}}. Required output=1/16. Which value fills the missing observation?",("1/4","0","1/2")),
("semantic_distinction","Which statement correctly distinguishes all pay auction from first price sealed bid auction?",("all pay auction: "+X.replace(";"," and")+"; first price sealed bid auction: "+Y.replace(";"," and"),"all pay auction: "+Y.replace(";"," and")+"; first price sealed bid auction: "+X.replace(";"," and"))),
])
NEGATIVE.extend([
("model_sectioned",f"Goal: mean brier score. Observations: predicted probability vector=[1/4,3/4]. Context: {CTX}.",("1/16","1/4")),
("model_counterfactual_direction",f"Baseline: {M}. Change only: unknown field=4. Does the output increase, decrease, or remain unchanged?",("decrease","increase")),
("semantic_distinction","Which statement correctly distinguishes all pay auction from first price sealed bid auction?",("all pay auction: "+Y.replace(";"," and")+"; first price sealed bid auction: "+X.replace(";"," and"),"first price sealed bid auction: "+Y.replace(";"," and")+"; all pay auction: "+X.replace(";"," and"))),
])
E="Belief mass: frame={a,b}; masses: {a}=1/2; {a,b}=1/2. "
T="Independent evidence sources: frame={a,b}; source a: {a}=1/2; {a,b}=1/2; source b: {b}=1/3; {a,b}=2/3. "
Z="Finite fuzzy sets: universe=(x,y,z); memberships: a=(1,1/2,0); b=(1/2,1/2,1). "
CASES.extend([
("evidence_belief",E+"What is the belief of {a}?",("1/2","1","0")),
("evidence_plausibility",E+"What is the plausibility of {a}?",("1","1/2","0")),
("evidence_ignorance",E+"What is the uncertainty gap of {a}?",("1/2","1","0")),
("evidence_pignistic",E+"What is the pignistic probability of a?",("3/4","1/2","1")),
("evidence_conflict",T+"What is the conflict mass?",("1/6","1/3","1/2")),
("evidence_combined_mass",T+"What is the combined normalized mass of {b}?",("1/5","1/6","2/5")),
("evidence_combined_belief",T+"What is the combined belief of {a}?",("2/5","1/3","4/5")),
("evidence_combined_plausibility",T+"What is the combined plausibility of {a}?",("4/5","2/5","1")),
("fuzzy_alpha_cut",Z+"What is the weak alpha-cut of a at 1/2?",("{x,y}","{x}","{y}")),
("fuzzy_alpha_cut",Z+"What is the strong alpha-cut of a at 1/2?",("{x}","{x,y}","{y}")),
("fuzzy_intersection",Z+"What is the minimum intersection membership vector of a and b?",("[1/2,1/2,0]","[1/2,1/4,0]","[1,1/2,1]")),
("fuzzy_intersection",Z+"What is the product intersection membership vector of a and b?",("[1/2,1/4,0]","[1/2,1/2,0]","[1,1/2,1]")),
("fuzzy_union",Z+"What is the maximum union membership vector of a and b?",("[1,1/2,1]","[1,3/4,1]","[0,1/2,1]")),
("fuzzy_union",Z+"What is the probabilistic sum union membership vector of a and b?",("[1,3/4,1]","[1,1/2,1]","[0,1/2,1]")),
("fuzzy_complement",Z+"What is the standard complement membership vector of a?",("[0,1/2,1]","[1,1/2,0]","[1/2,1/2,0]")),
("fuzzy_subset",Z+"Is a a fuzzy subset of b?",("no","yes")),
("fuzzy_cardinality",Z+"What is the sigma-count cardinality of a?",("3/2","1","2")),
("fuzzy_similarity",Z+"What is the fuzzy Jaccard similarity of a and b?",("2/5","1/2","3/5")),
])
NEGATIVE.extend([
("evidence_belief",E.replace("{a}=1/2","{a}=1/4")+"What is the belief of {a}?",("1/4","1/2")),
("evidence_combined_mass","Independent evidence sources: frame={a,b}; source a: {a}=1; source b: {b}=1. What is the combined normalized mass of {a}?",("0","1")),
("evidence_plausibility",E+"What is the plausibility of {c}?",("0","1")),
("fuzzy_similarity",Z.replace("a=(1,1/2,0); b=(1/2,1/2,1)","a=(0,0,0); b=(0,0,0)")+"What is the fuzzy Jaccard similarity of a and b?",("0","1")),
("fuzzy_cardinality",Z.replace("a=(1,1/2,0)","a=(2,1/2,0)")+"What is the sigma-count cardinality of a?",("5/2","2")),
("fuzzy_alpha_cut",Z+"What is the weak alpha-cut of a at 2?",("{}","{x}")),
])
I="block sliding down a straight inclined plane with constant kinetic friction and stipulated sine cosine: positive block mass=2; gravitational acceleration=10; inclination sine=3/5; inclination cosine=4/5; kinetic friction coefficient=1/4; positive downslope travel distance=5. Find normal reaction magnitude"
CASES.extend([
("model_relative_input",I.join(("Baseline: ",". Increase only positive block mass by 50% relative to baseline. Find the new output.")),("24","16","32")),
("model_relative_input",I.join(("Baseline: ",". Increase only positive block mass by 50% relative to baseline. Find the relative change in output.")),("1/2","1/4","3/4")),
("model_ratio",f"Compare exact scenarios: A: {I}. B: {I.replace('mass=2','mass=3')}. Find the ratio of output B to output A.",("3/2","1/2","2")),
("model_sensitivity",f"Model sensitivity: {I.replace('mass=2','mass=@x')}. Change @x from 2 to 3. Find the output change per unit of @x.",("8","16","24")),
("model_sweep",f"Model sweep: {I.replace('mass=2','mass=@x')}. Domain of @x={{1,2,3}}. Find the maximum output.",("24","16","8")),
("model_weighted",f"Weighted scenarios: weight=1/2: {I} || weight=1/2: {I.replace('mass=2','mass=3')}. Find the weighted mean output.",("20","24","16")),
])
NEGATIVE.extend([
("model_relative_input",I.join(("Baseline: ",". Decrease only positive block mass by 200% relative to baseline. Find the new output.")),("0","16")),
("model_relative_input",I.join(("Baseline: ",". Increase only unknown field by 50% relative to baseline. Find the new output.")),("24","16")),
])
CASES.append(("semantic_role_intersection","What is a shared creator of discourse on method and meditations on first philosophy?",("rené descartes","immanuel kant","david hume")))
NEGATIVE.append(("semantic_role_intersection","What is a shared creator of discourse on method and discourse on method?",("rené descartes","immanuel kant")))
def reader(name):return importlib.import_module("mmlu_r37n_"+name).infer
class R37Reasoning(unittest.TestCase):
    def test_positive(self):
        for name,q,c in CASES:
            with self.subTest(name=name,question=q):
                f=reader(name);p=f(q,c);self.assertIsNotNone(p,q);self.assertEqual(p[0],0,p)
                self.assertEqual(f(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(f(q,(*c,c[0])))
    def test_negative(self):
        for name,q,c in NEGATIVE:
            with self.subTest(name=name,question=q):self.assertIsNone(reader(name)(q,c))
if __name__=="__main__":unittest.main()
