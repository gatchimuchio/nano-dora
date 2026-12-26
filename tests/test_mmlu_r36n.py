# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic observations and invalid-input cases for R36 reasoning."""
from pathlib import Path
import importlib,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
B="Labeled knowledge base: a:p; b:not p; c:q; d:p implies q. "
P="Planning problem: atoms={k,d,g}; initial={}; goal={g}; goal absent={}; actions: get(pre={},absent={},add={k},delete={},cost=2); open(pre={k},absent={},add={d},delete={},cost=2); finish(pre={d},absent={},add={g},delete={},cost=1); shortcut(pre={},absent={},add={g},delete={},cost=9). "
W="Weighted belief base: hard: true. soft: 3:p; 2:not p; 1:q. "
L="Priority belief base: hard: true. soft tiers: 1:p; 2:not p; 2:q. "
A="Abductive problem: background: p implies obs; q implies obs. hypotheses: a:p; b:q; c:r. observation: obs. "
D="Conflict diagnosis: components={a,b,c}; conflict sets: {a,b}; {b,c}. "
CASES=[
("belief_max_consistency",B+"How many premises can be retained consistently?",("3","2","4")),
("belief_max_consistency",B+"Which labeled subset is maximum-cardinality consistent?",("{a,c,d}","{a,b,c}","{a,c}")),
("belief_correction_sets",B+"What is the minimum number of premises to delete for consistency?",("1","2","0")),
("belief_correction_sets",B+"Which labeled subset is a minimum-cardinality correction set?",("{a}","{c}","{d}")),
("belief_inclusion_repairs",B+"How many inclusion-maximal consistent subsets exist?",("2","3","1")),
("belief_inclusion_repairs",B+"Which is an inclusion-maximal consistent subset?",("{b,c,d}","{a,b}","{b,d}")),
("belief_repair_entailment",B+"Is q entailed by every inclusion-maximal consistent subset?",("yes","no")),
("belief_repair_entailment",B+"Is p entailed by every inclusion-maximal consistent subset?",("no","yes")),
("belief_repair_entailment",B+"Is p entailed by some inclusion-maximal consistent subset?",("yes","no")),
("belief_unsat_core",B+"What is the minimum cardinality of an inconsistent subset?",("2","1","3")),
("belief_unsat_core",B+"Which is a minimum-cardinality inconsistent subset?",("{a,b}","{a,c}","{b,d}")),
("belief_entailment_core",B+"What is the minimum cardinality of a consistent support for q?",("1","2","3")),
("belief_entailment_core",B+"Which is a minimum-cardinality consistent support for q?",("{c}","{d}","{a,d}")),
("belief_essential_premise","Labeled knowledge base: a:p; b:p implies q. Is premise a necessary for entailing q?",("yes","no")),
("belief_distance_revision","Belief revision: atoms={p,q}; prior: p and q; new information: not p. What is the minimum revision distance?",("1","0","2")),
("belief_distance_revision","Belief revision: atoms={p,q}; prior: p and q; new information: not p. Is q entailed after revision?",("yes","no")),
("belief_abduction",A+"What is the minimum number of hypotheses?",("1","2","3")),
("belief_abduction",A+"Which is a minimum-cardinality explanation?",("{a}","{c}","{a,b}")),
("belief_weighted_defaults",W+"What is the maximum soft weight?",("4","3","5")),
("belief_weighted_defaults",W+"Is p and q true in all optimal valuations?",("yes","no")),
("belief_priority_defaults",L+"Is p true in all optimal valuations?",("yes","no")),
("belief_priority_defaults",L+"How many optimal valuations exist?",("1","2","3")),
("diagnosis_hitting_sets",D+"What is the minimum diagnosis size?",("1","2","3")),
("diagnosis_hitting_sets",D+"Which is a minimum-cardinality diagnosis?",("{b}","{a}","{a,c}")),
("plan_reachability",P+"Is the goal reachable?",("yes","no")),
("plan_reachability",P+"How many distinct states are reachable?",("6","5","8")),
("plan_shortest",P+"What is the shortest plan length?",("1","2","3")),
("plan_shortest",P+"How many shortest plans achieve the goal?",("1","2","3")),
("plan_min_cost",P+"What is the minimum plan cost?",("5","9","4")),
("plan_first_action",P+"Which action can start a minimum-cost plan?",("get","shortcut","open")),
("plan_necessary_action",P+"Is action get necessary in every successful plan?",("no","yes")),
("plan_verify",P+"Does the sequence get,open,finish achieve the goal?",("yes","no")),
("plan_verify",P+"Does the sequence open,finish achieve the goal?",("no","yes")),
("plan_state_projection",P+"What is the final state after get,open?",("{k,d}","{k}","{d,g}")),
]
NEGATIVE=[
("belief_unsat_core","Labeled knowledge base: a:p; b:p implies q. What is the minimum cardinality of an inconsistent subset?",("1","2")),
("belief_repair_entailment",B+"Is z entailed by every inclusion-maximal consistent subset?",("yes","no")),
("belief_essential_premise",B+"Is premise a necessary for entailing q?",("yes","no")),
("belief_distance_revision","Belief revision: atoms={p,q}; prior: p and not p; new information: not p. What is the minimum revision distance?",("1","0")),
("belief_abduction",A.replace("observation: obs","observation: not obs")+"What is the minimum number of hypotheses?",("1","2")),
("belief_weighted_defaults",W.replace("3:p","0:p")+"What is the maximum soft weight?",("3","4")),
("plan_min_cost",P.replace("cost=2","cost=0",1)+"What is the minimum plan cost?",("3","5")),
("plan_verify",P+"Does the sequence missing achieve the goal?",("yes","no")),
("plan_state_projection",P+"What is the final state after finish?",("{g}","{}")),
]
C="Decision alternatives: criteria=(cost:min,quality:max,reliability:max); values: a=(4,8,4); b=(6,10,8); c=(8,3,2). "
F="Goods allocation: goods=(x,y,z); valuations: alice=(4,3,2); bob=(2,5,1); allocation: alice={x,z}; bob={y}. "
CASES.extend([
("criteria_pareto",C+"How many alternatives are Pareto efficient?",("2","1","3")),
("criteria_pareto",C+"What is the Pareto frontier?",("{a,b}","{a,c}","{b}")),
("criteria_pareto",C+"Does a Pareto dominate c?",("yes","no")),
("criteria_weighted_sum",C+"Raw commensurate utility weights=(1/2,1/4,1/4); Which alternative maximizes weighted utility?",("b","a","c")),
("criteria_normalized_sum",C+"Range-normalized weights=(1/2,1/4,1/4); Which alternative maximizes normalized utility?",("a","b","c")),
("criteria_normalized_sum",C+"Range-normalized weights=(1/2,1/4,1/4); What is the normalized utility of a?",("16/21","3/4","1/2")),
("criteria_lexicographic",C+"Priority order=(quality,cost,reliability); Which alternative is lexicographically best?",("b","a","c")),
("criteria_balanced",C+"Which alternative maximizes its worst range-normalized criterion?",("b","a","c")),
("criteria_achievement",C+"Aspiration levels=(6,7,4); How many alternatives meet every aspiration?",("2","1","3")),
("criteria_achievement",C+"Aspiration levels=(6,7,4); Which feasible alternative is best on cost?",("a","b","c")),
("criteria_concordance",C+"Criterion weights=(1/2,1/4,1/4); What is the concordance of a over b?",("1/2","1/4","1")),
("criteria_veto",C+"Criterion weights=(1/2,1/4,1/4); Concordance threshold=1/2; Normalized veto gaps=(1/2,1/2,1/2); Does a outrank b?",("no","yes")),
("allocation_envy",F+"Is this allocation envy-free?",("yes","no")),
("allocation_envy",F+"How many ordered envy pairs are there?",("0","1","2")),
("allocation_ef1",F+"Is this allocation EF1?",("yes","no")),
("allocation_ef1",F+"Is this allocation EFX for positively valued goods?",("yes","no")),
("allocation_proportionality",F+"How many agents receive at least their proportional share?",("2","1","0")),
("allocation_maximin_share",F+"What is the maximin share of alice?",("4","3","5")),
("allocation_maximin_share",F+"Does the allocation give at least the maximin share to bob?",("yes","no")),
("allocation_welfare",F+"What is the utilitarian welfare?",("11","5","30")),
("allocation_welfare",F+"What is the egalitarian welfare?",("5","6","11")),
("allocation_welfare",F+"What is the Nash welfare product?",("30","11","5")),
])
NEGATIVE.extend([
("criteria_normalized_sum",C.replace("b=(6,10,8)","b=(4,10,8)").replace("c=(8,3,2)","c=(4,3,2)")+"Range-normalized weights=(1/2,1/4,1/4); Which alternative maximizes normalized utility?",("a","b","c")),
("criteria_weighted_sum",C+"Raw commensurate utility weights=(1,1,1); Which alternative maximizes weighted utility?",("a","b","c")),
("allocation_envy",F.replace("bob={y}","bob={x,y}")+"Is this allocation envy-free?",("yes","no")),
("allocation_welfare",F.replace("alice={x,z}","alice={x}")+"What is the utilitarian welfare?",("9","11")),
])

G="CNF grammar: start=S; productions: S -> A B | B A; A -> x; B -> y. "
G2="CNF grammar: start=S; productions: S -> A A | B A; A -> x; B -> x. "
H="Hidden Markov model: states=(a,b); symbols=(x,y); prior=(1/2,1/2); transition rows=[(3/4,1/4);(1/4,3/4)]; emission rows=[(1,0);(1/2,1/2)]; observations=(x,y). "
CTX="binary probabilistic forecasts with paired realized outcomes"
OBS="predicted probability vector=[1/4,3/4]; realized binary outcome vector=[0,1]"
M=CTX+": "+OBS+". Find mean brier score"
X="each participant pays its submitted bid; highest bid receives allocation"
Y="highest bidder obtains the item; winner pays the second highest bid"
CASES.extend([
("grammar_membership",G+'Does the grammar generate "x y"?',("yes","no")),
("grammar_membership",G+"Which word is generated?",('"x y"','"x x"','"y y"')),
("grammar_parse_count",G2+'How many parse trees generate "x x"?',("2","1","3")),
("grammar_parse_count",G2+'Is there more than one parse tree for "x x"?',("yes","no")),
("grammar_span",G+'Which nonterminal generates the span [0,1) of "x y"?',("A","B","S")),
("grammar_useful","context-free grammar: start=S; productions: S -> A B | C; A -> x; B -> y; C -> C; D -> z. How many useful nonterminals are there?",("3","4","5")),
("grammar_useful","context-free grammar: start=S; productions: S -> A; A -> S. Is the language empty?",("yes","no")),
("grammar_finiteness",G+"Is the language infinite?",("no","yes")),
("grammar_finiteness","CNF grammar: start=S; productions: S -> A S | x; A -> x. Is the language infinite?",("yes","no")),
("grammar_ll1","context-free grammar: start=S; productions: S -> x A | y; A -> z | epsilon. Is this grammar LL(1)?",("yes","no")),
("grammar_ll1","context-free grammar: start=S; productions: S -> x A | x B; A -> y; B -> z. How many overlapping pairs of SELECT sets share a left-hand side?",("1","0","2")),
("hmm_likelihood",H+"What is the observation sequence likelihood?",("5/32","1/8","3/32")),
("hmm_filter",H+"What is the filtering probability of state a after observation 1?",("2/3","2/5","1/2")),
("hmm_smoothing",H+"What is the smoothing probability of state a at observation 1?",("2/5","2/3","1/2")),
("hmm_predict",H+"What is the probability that the next state is a?",("1/4","1/2","3/4")),
("hmm_predict",H+"What is the probability that the next observation is x?",("5/8","3/4","1/2")),
("hmm_viterbi",H+"Which is the unique most probable hidden state sequence?",("(b,b)","(a,b)","(a,a)")),
("hmm_viterbi",H+"What is the maximum joint path and observation probability?",("3/32","1/16","5/32")),
("hmm_transition_expectation",H+"What is the expected number of transitions from a to b?",("2/5","3/5","1/2")),
("model_context_question",f"In {CTX}, what is the mean brier score if {OBS}?",("1/16","1/4","1/2")),
("model_context_tail",f"Given {OBS}, for {CTX}, find the mean brier score?",("1/16","1/4","1/2")),
("model_target_prefix",f"What would the mean brier score be for {CTX} with {OBS}?",("1/16","1/4","1/2")),
("model_counterfactual",f"Baseline: {M}. Change only: predicted probability vector=[0,1]. Find the new output.",("0","1/16","1/4")),
("model_counterfactual",f"Baseline: {M}. Change only: predicted probability vector=[0,1]. Find the change in output.",("-1/16","0","1/16")),
("model_multi_output",f"{CTX}: {OBS}. Find the ordered outputs: mean brier score; mean forecast probability",("1/16;1/2","1/2;1/16","1/4;1/2")),
("model_goal_change",M+". Instead, find event base rate.",("1/2","1/16","1/4")),
("definition_pair","Which ordered pair of descriptions correctly describes all pay auction and second price sealed bid auction, respectively?",(X+" || "+Y,Y+" || "+X,X+" || "+X)),
("concept_feature_and_role","Which concept is described by "+X+" and has the function of model competitions with sunk bidding expenditures?",("all pay auction","second price sealed bid auction","ascending clock auction")),
("entity_role_pairs","Which pair of entities respectively has the function of model competitions with sunk bidding expenditures and the function of describe threshold price allocation?",("all pay auction; second price sealed bid auction","second price sealed bid auction; all pay auction","ascending clock auction; all pay auction")),
])
NEGATIVE.extend([
("grammar_membership",G.replace("S -> A B | B A","S -> A")+'Does the grammar generate "x y"?',("yes","no")),
("grammar_span",G+'Which nonterminal generates the span [0,3) of "x y"?',("A","S")),
("hmm_likelihood",H.replace("prior=(1/2,1/2)","prior=(1/2,1/4)")+"What is the observation sequence likelihood?",("5/32","1/8")),
("hmm_filter",H+"What is the filtering probability of state a after observation 3?",("0","1")),
("model_counterfactual",f"Baseline: {M}. Change only: unsupported parameter=1. Find the new output.",("0","1")),
("model_context_question",f"In {CTX}, what is the mean brier score if predicted probability vector=[1/4,3/4]?",("1/16","1/4")),
])

I="Continuous intervals: a=[0,4); b=[2,5); c=[5,7); d=[9,10). "
N="Allen network: intervals={a,b,c}; constraints: a before b; b before c. "
J="Weighted interval jobs: a=[0,3),weight=5; b=[3,5),weight=3; c=[0,5),weight=8. "
CASES.extend([
("interval_relation",I+"What is the Allen relation of a to b?",("overlaps","during","meets")),
("interval_relation",I+"What is the Allen relation of b to c?",("meets","before","overlaps")),
("interval_overlap",I+"What is the duration of overlap for a and b?",("2","1","3")),
("interval_overlap",I+"What is the duration of union for a and b?",("5","3","7")),
("interval_union",I+"What is the total covered duration?",("8","7","10")),
("interval_union",I+"What is the total uncovered duration between the earliest start and latest end?",("2","1","3")),
("interval_concurrency",I+"What is the maximum number of simultaneously active intervals?",("2","3","1")),
("interval_concurrency",I+"What is the total duration at peak concurrency?",("2","3","1")),
("interval_composition","Allen composition: a meets b; b before c. Which relation must hold from a to c?",("before","meets","overlaps")),
("interval_network",N+"Which relation must hold from a to c?",("before","overlaps","meets")),
("interval_network",N.replace("b before c","b before c; c before a")+"Is the network consistent?",("no","yes")),
("interval_weighted_scheduling",J+"What is the maximum compatible total weight?",("8","13","5")),
("interval_weighted_scheduling",J+"How many optimal compatible job subsets exist?",("2","1","3")),
])
NEGATIVE.extend([
("interval_relation",I.replace("a=[0,4)","a=[4,4)")+"What is the Allen relation of a to b?",("before","meets")),
("interval_composition","Allen composition: a overlaps b; b overlaps c. Which relation must hold from a to c?",("before","meets","overlaps")),
("interval_network",N.replace("b before c","b before c; c before a")+"Which relation must hold from a to c?",("before","meets")),
("interval_weighted_scheduling",J.replace("c=[0,5)","c=[5,5)")+"What is the maximum compatible total weight?",("8","5")),
])

NEGATIVE.extend([("grammar_membership",'CNF grammar: start=S; productions: S -> x |. Does the grammar generate "epsilon"?',("yes","no")),("grammar_membership",'CNF grammar: start=S; productions: S -> x epsilon. Does the grammar generate "x epsilon"?',("yes","no"))])
NEGATIVE.append(("belief_distance_revision","Belief revision: atoms={p,true}; prior: p; new information: not p. How many revised valuations remain?",("1","2")))
CASES.extend([
("semantic_query","What is the function of all pay auction?",("model competitions with sunk bidding expenditures","describe threshold price allocation","protect minimum sale valuation")),
("semantic_query","What does all pay auction mean?",(X,Y,"auctioneer raises a posted price sequentially; participants drop out as price increases")),
("semantic_phrase","What does all pay auction mean?",("every participant pays its bid submitted; largest bid receives allocation",Y,"posted price starts high then falls; first bidder accepting the price obtains the item")),
])
NEGATIVE.extend([
("semantic_phrase","What does all pay auction mean?",("not every participant pays its submitted bid; largest bid receives allocation",Y)),
("semantic_query","Which concept is characterized by each participant pays its submitted bid. Another participant wins another game. Highest bid receives allocation?",("all pay auction","second price sealed bid auction")),
])

NEGATIVE.append(("model_context_question",f"In {CTX}, what is the mean brier score if predicted probability vector=[1e1000000000,1/2]; realized binary outcome vector=[0,1]?",("1/16","1/4")))
def reader(name):return importlib.import_module("mmlu_r36n_"+name).infer
class R36Reasoning(unittest.TestCase):
    def test_positive(self):
        for name,q,cs in CASES:
            with self.subTest(name=name,q=q):
                f=reader(name);p=f(q,cs);self.assertIsNotNone(p,q);self.assertEqual(p[0],0,p)
                self.assertEqual(f(q,cs[::-1])[0],len(cs)-1)
                self.assertIsNone(f(q,(*cs,cs[0])))
    def test_negative(self):
        for name,q,cs in NEGATIVE:
            with self.subTest(name=name,q=q):self.assertIsNone(reader(name)(q,cs))
if __name__=="__main__":unittest.main()
