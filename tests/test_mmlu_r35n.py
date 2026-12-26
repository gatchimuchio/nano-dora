# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic premises for R35 compositional proof capabilities."""
from pathlib import Path
import importlib,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
K="Kripke model: worlds={w0,w1,w2}; accessibility={w0->w1,w1->w1,w2->w2}; valuation: p={w1}; q={w0}. "
E="Epistemic model: worlds={w0,w1,w2}; relation alice={w0->w0,w0->w1,w1->w0,w1->w1,w2->w2}; relation bob={w0->w0,w1->w1,w1->w2,w2->w1,w2->w2}; valuation: p={w0,w1}; q={w0}. "
T="Finite temporal trace: positions=4; valuation: p={0,1}; q={2}. "
CTL="CTL transition system: states={a,b,c}; transitions={a->b,a->c,b->b,c->c}; valuation: p={b}; q={b,c}. "
CASES=[
("modal_truth",K+"At w0, which formula is true?",("box(p)","p","diamond(q)")),
("modal_truth",K+"At w0, is diamond(q) true?",("no","yes")),
("modal_validity",K+"Which formula is valid in all worlds?",("implies(box(p),diamond(p))","p","box(p)")),
("modal_validity",K+"How many worlds satisfy box(p)?",("2","1","3")),
("modal_frame",K+"Is the accessibility relation symmetric?",("no","yes")),
("modal_frame",K+"Which listed property does the accessibility relation satisfy?",("serial","reflexive","symmetric")),
("epistemic_truth",E+"At w0, which formula is true?",("know(alice,p)","common(p)","know(alice,q)")),
("epistemic_truth",E+"At w0, is distributed(q) true?",("yes","no")),
("epistemic_announcement",E+"After public announcement of p; at w0, which formula is true?",("common(p)","common(q)","not p")),
("epistemic_announcement",E+"After public announcement of p, how many worlds remain?",("2","1","3")),
("temporal_truth",T+"At position 0, which formula is true?",("until(p,q)","always(p)","previous(p)")),
("temporal_truth",T+"At position 3, is next(true) true?",("no","yes")),
("temporal_truth",T+"At position 3, is weak_next(false) true?",("yes","no")),
("temporal_occurrence",T+"How many positions satisfy once(q)?",("2","1","3")),
("temporal_occurrence",T+"Find the earliest position satisfying q.",("2","0","3")),
("ctl_truth",CTL+"At a, which formula is true?",("ef(p)","af(p)","ag(q)")),
("ctl_truth",CTL+"At a, is ax(q) true?",("yes","no")),
("ctl_satisfaction",CTL+"What states satisfy ef(p)?",("{a,b}","{b}","{a,c}")),
("ctl_satisfaction",CTL+"How many states satisfy af(p)?",("1","2","3")),
]
NEGATIVE=[
("modal_truth",K+"At w0, which formula is true?",("box(p)","box(z)","p")),
("epistemic_truth","Epistemic model: worlds={a,b}; relation x={a->b}; valuation: p={a}. At a, is know(x,p) true?",("yes","no")),
("epistemic_announcement",E+"After public announcement of not p; at w0, which formula is true?",("common(p)","common(q)")),
("temporal_truth",T+"At position 4, is q true?",("yes","no")),
("ctl_truth","CTL transition system: states={a,b}; transitions={a->b}; valuation: p={a}. At a, is ef(p) true?",("yes","no")),
]
V="Voting profile: 5: a>b>c; 3: b>c>a; 1: c>a>b. "
G="Normal-form game: rows={x,y}; columns={u,v}; payoffs: x,u=(4,3); x,v=(2,1); y,u=(1,2); y,v=(0,0). "
J="Joint distribution: variables=(x,y); masses: (0,0)=1/4; (0,1)=1/4; (1,1)=1/2. "
R="Tables: a(id,n)={(i,2),(j,3)}; b(key,p)={(i,5),(k,7)}. "
H="Table: a(id,g,n)={(i,a,2),(j,a,3),(k,b,6),(l,b,6),(m,c,1)}. "
CASES.extend([
("election_copeland",V+"Who wins under Copeland?",("a","b","c")),
("election_copeland",V+"What is the Copeland wins minus losses score of b?",("0","-2","2")),
("election_pairwise_maximin",V+"Who wins under pairwise maximin?",("a","b","c")),
("election_schulze",V+"Who wins under Schulze?",("a","b","c")),
("election_schulze",V+"What is the Schulze winning-votes path strength from a to c?",("6","5","8")),
("election_smith",V+"How many candidates are in the Smith set?",("1","2","3")),
("election_smith",V+"What is the Smith set?",("{a}","{b}","{a,b}")),
("election_ranked_pairs",V+"Who wins under ranked pairs?",("a","b","c")),
("election_kemeny",V+"Who wins under Kemeny-Young?",("a","b","c")),
("election_kemeny",V+"What is the maximum Kemeny agreement score?",("19","18","20")),
("game_pure_nash",G+"Which action pair is a pure Nash equilibrium?",("(x,u)","(x,v)","(y,u)")),
("game_pure_nash",G+"How many pure Nash equilibria are there?",("1","0","2")),
("game_strict_dominance",G+"Does x strictly dominate y for the row player?",("yes","no")),
("game_strict_dominance",G+"Which action is strictly dominant for the column player?",("u","v")),
("game_iterated_elimination",G+"Which action pair survives iterated elimination of strictly dominated pure strategies?",("(x,u)","(x,v)","(y,u)")),
("game_pareto",G+"How many action pairs are Pareto efficient?",("1","2","3")),
("game_welfare",G+"What is the maximum total payoff?",("7","3","4")),
("game_security",G+"What is the pure security level for the row player?",("2","0","3")),
("game_backward_induction","Game tree: root=a; nodes: a=row(b,c); c=column(d,e); terminals: b=(3,0); d=(2,4); e=(8,1). Which terminal is reached by backward induction?",("b","d","e")),
("joint_event",J+"Probability of x==1 given y==1?",("2/3","1/2","1/3")),
("joint_expectation",J+"Expected value of x+y?",("5/4","3/4","3/2")),
("joint_independence",J+"Are x and y independent?",("no","yes")),
("joint_covariance",J+"Covariance of x and y?",("1/8","0","1/4")),
("joint_total_variance",J+"Expected conditional variance of x given y?",("1/6","1/4","1/12")),
("joint_total_variance",J+"Variance of conditional expectation of x given y?",("1/12","1/4","1/6")),
("joint_stochastic_dominance",J+"Does y weakly first-order stochastically dominate x?",("yes","no")),
("joint_variance",J+"Variance of x?",("1/4","1/2","1/8")),
("relational_outer_join",R+"How many rows result from full outer join a and b on id=key?",("3","2","1")),
("relational_outer_join",R+"What rows result from left outer join a and b on id=key?",("{(i,2,i,5),(j,3,null,null)}","{(i,2,i,5)}","{}")),
("relational_having",H+"How many groups in a grouped by g having sum(n)>=5?",("2","1","3")),
("relational_rank",H+"What is rank in a ordered by n desc for id=j?",("3","2","1")),
("relational_rank",H+"What is dense_rank in a ordered by n desc for id=j?",("2","3","1")),
("transaction_count","Schedule: w1(x),r2(x),w3(y). How many conflict-equivalent serial orders are there?",("3","2","6")),
("transaction_view","Compare schedules: A: w1(x),w2(x),w1(x),c2,c1. B: w2(x),w1(x),w1(x),c2,c1. Are these schedules view-equivalent?",("yes","no")),
])
NEGATIVE.extend([
("election_ranked_pairs","Voting profile: 3: a>b>c. Who wins under ranked pairs?",("a","b","c")),
("game_pure_nash",G.replace("; y,v=(0,0)","")+"Which action pair is a pure Nash equilibrium?",("(x,u)","(y,u)")),
("game_backward_induction","Game tree: root=a; nodes: a=row(b,c); terminals: b=(3,0); c=(3,2). Which terminal is reached by backward induction?",("b","c")),
("joint_event",J.replace("1/2","1/4")+"Probability of x==1?",("1/4","1/2")),
("joint_event",J+"Probability of x==1 given y==3?",("0","1")),
("joint_expectation",J+"Expected value of z?",("0","1")),
("relational_outer_join",R+"How many rows result from full outer join a and b on z=key?",("1","2")),
("transaction_view","Compare schedules: A: w1(x),r2(x),c1. B: r2(x),w1(x),c1. Are these schedules view-equivalent?",("yes","no")),
])

C="Uniform independent coupon draws until a specified number of distinct categories collected: total category count=4; desired distinct category count={}; already collected category count=0. Find expected additional draws"
A=C.format(2);B=C.format(3);X=C.format("@x")
CASES.extend([
("model_compiler","Uniform independent coupon draws until a specified number of distinct categories collected has total category count=4. Desired distinct category count=2. Already collected category count=0. Find expected additional draws.",("7/3","2","3")),
("goal_first","Find expected additional draws given that uniform independent coupon draws until a specified number of distinct categories collected has total category count=4. Desired distinct category count=2. Already collected category count=0.",("7/3","2","3")),
("model_inverse",f"Inverse model: {X}. Domain of @x={{1,2,3}}. Observed output=13/3. Find @x.",("3","2","1")),
("model_comparison",f"Compare exact scenarios: A: {A}. B: {B}. Find output B minus output A.",("2","1","3")),
("model_weighted",f"Weighted scenarios: weight=1/2: {A} || weight=1/2: {B}. Find the weighted mean output.",("10/3","7/3","13/3")),
("model_ratio",f"Compare exact scenarios: A: {A}. B: {B}. Find the ratio of output B to output A.",("13/7","7/13","2")),
("model_sweep",f"Model sweep: {X}. Domain of @x={{1,2,3}}. Which describes the output as @x increases?",("strictly increasing","strictly decreasing","constant")),
("model_sensitivity",f"Model sensitivity: {X}. Change @x from 2 to 3. Find the output change per unit of @x.",("2","1","3")),
("role_ordered_subjects","Which ordered list correctly gives the function of market maker; limit order; market order, respectively?",("provide liquidity through standing quotes; control permissible trade price; prioritize transaction speed over price precision","control permissible trade price; prioritize transaction speed over price precision; provide liquidity through standing quotes","prioritize transaction speed over price precision; provide liquidity through standing quotes; control permissible trade price")),
("role_shared_join","Which entity has category equal to the category of market maker?",("limit order","std::mutex","2-methylpentane")),
])
NEGATIVE.extend([
("model_weighted",f"Weighted scenarios: weight=1/2: {A} || weight=1/3: {B}. Find the weighted mean output.",("10/3","7/3","13/3")),
("model_sensitivity",f"Model sensitivity: {X}. Change @x from 2 to 2. Find the output change per unit of @x.",("0","1")),
])

FO="Finite first-order structure: domain={a,b,c}; interpretation: p/1={(a),(b)}; r/2={(a,b),(b,c)}. "
D="states={s,a,z}; alphabet={x,y}; start=s; accepting={a}; transitions={(s,x,a),(s,y,z),(a,x,z),(a,y,z),(z,x,z),(z,y,z)}"
I="states={s,a}; alphabet={x,y}; start=s; accepting={a}; transitions={(s,x,a),(s,y,s),(a,x,a),(a,y,s)}"
CASES.extend([
("first_order_truth",FO+"Which formula is true?",("forall(x, implies(p(x), exists(y,r(x,y))))","exists(x, forall(y,r(x,y)))","forall(x,p(x))")),
("first_order_truth",FO+"Is exists(x, p(x) and unique(y,r(x,y))) true?",("yes","no")),
("first_order_witness",FO+"How many values of x satisfy exists(y,r(x,y))?",("2","1","3")),
("first_order_witness",FO+"Which values of x satisfy not p(x)?",("{c}","{a}","{a,b}")),
("dfa_compare",f"Compare complete DFAs: A: {D}. B: {I}. Is language A a subset of language B?",("yes","no")),
("dfa_compare",f"Compare complete DFAs: A: {D}. B: {I}. What is the length of the shortest distinguishing word?",("2","0","1")),
("dfa_cardinality",f"Complete DFA: {D}. How many distinct words are accepted?",("1","0","2")),
("dfa_cardinality",f"Complete DFA: {I}. Is the accepted language infinite?",("yes","no")),
("dfa_word_count",f"Complete DFA: {I}. How many distinct words of length 4 are accepted?",("8","16","4")),
])
NEGATIVE.extend([
("first_order_truth",FO+"Is exists(a,p(a)) true?",("yes","no")),
("first_order_truth",FO+"Is forall(x,p(y)) true?",("yes","no")),
("dfa_compare",f"Compare complete DFAs: A: {D}. B: {D}. What is the length of the shortest distinguishing word?",("0","1","2")),
("dfa_word_count",f"Complete DFA: {I.replace(',(a,y,s)','')}. How many distinct words of length 4 are accepted?",("8","4")),
])

AP="Approval election: candidates={a,b,c}; ballots: 4:{a,b}; 3:{b,c}; 1:{a}. "
CASES.extend([
("election_approval",AP+"Who wins under approval voting?",("b","a","c")),
("election_approval",AP+"What is the approval score of a?",("5","7","3")),
("game_correlated_equilibrium",G+"Correlation device: x,u=1; x,v=0; y,u=0; y,v=0. Is this a correlated equilibrium?",("yes","no")),
("game_correlated_equilibrium",G+"Correlation device: x,u=0; x,v=0; y,u=0; y,v=1. Is this a correlated equilibrium?",("no","yes")),
])
NEGATIVE.append(("election_approval",AP.replace("{b,c}","{b,d}")+"Who wins under approval voting?",("a","b","c")))

NEGATIVE.append(("joint_event",J.replace("(0,0)","(1e1000000000,0)")+"Probability of x==1?",("1/2","1/4")))
NEGATIVE.extend([("election_copeland",V+"What is the Copeland score of b?",("0","1","2")),("election_pairwise_maximin",V+"What is the pairwise maximin score of b?",("3","-3","1"))])
NEGATIVE.extend([("joint_event","Joint distribution: variables=(x); masses: (1/10)=1. Probability of x==0.10000000000000001?",("0","1")),("first_order_witness",FO+"How many values of true satisfy true?",("1","3"))])
def reader(name):return importlib.import_module("mmlu_r35n_"+name).infer
class R35Reasoning(unittest.TestCase):
    def test_positive(self):
        for name,q,choices in CASES:
            with self.subTest(name=name,q=q):
                f=reader(name);p=f(q,choices);self.assertIsNotNone(p,q);self.assertEqual(p[0],0,p)
                self.assertEqual(f(q,choices[::-1])[0],len(choices)-1)
                self.assertIsNone(f(q,(*choices,choices[0])))
    def test_negative(self):
        for name,q,choices in NEGATIVE:
            with self.subTest(name=name,q=q):self.assertIsNone(reader(name)(q,choices))
if __name__=="__main__":unittest.main()
