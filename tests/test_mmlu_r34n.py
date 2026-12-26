# SPDX-License-Identifier: Apache-2.0
"""Independent synthesized premises, positive, order and ambiguity tests."""
from pathlib import Path
import importlib,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
CSP="Finite constraint problem: domains: x={1,2,3}; y={1,2,3}. Constraints: x<y; x+y<=4. "
R="Relations: t(id,dept)={(a,x),(b,y),(c,x)}; u(dept)={(x)}. "
D="Decision table: states=[bad,good]; payoffs: a=[0,12]; b=[4,6]; c=[-2,2]. "
P="Structural causal model: y=x and u. Independent binary exogenous probabilities: x=1/3; u=1/2. "
G="Causal DAG: nodes={x,y,z}; edges={z->x,z->y,x->y}. "
FD="Attributes: A,B,C. Functional dependencies: A -> B; B -> C. "
CASES=[
("dag_reachability","Causal DAG: nodes={x,y,z,w}; edges={x->y,x->z,y->w,z->w}. How many directed paths are there from x to w?",("2","1","3")),
("dag_reachability","Causal DAG: nodes={x,y,z}; edges={x->y,y->z}. What are the strict ancestors of z?",("{x,y}","{y}","{x,z}")),
("role_common","What is the common location of Berat County and Durrës County?",("Albania","Bulgaria","Canada")),
("role_same_different","Which pair has the same location but a different capital?",("(France, Italy)","(Japan, Italy)","(France, Japan)")),
("role_triple","Which triple correctly lists the author, genre, and publication year of Pride and Prejudice, respectively?",("Jane Austen; novel; 1813","Jane Austen; novel; 1913","Shakespeare; novel; 1813")),
("role_shortest_taxonomy","What is the minimum number of taxonomy edges from mitochondrion to organelle?",("1","2","0")),
("role_chronology","Which sequence puts the following in chronological order by year: Treaty of Versailles; Treaty of Tordesillas?",("Treaty of Tordesillas; Treaty of Versailles","Treaty of Versailles; Treaty of Tordesillas")),
("claim_list","Consider the following statements: I. Berat County is located in Albania; II. Durrës County is located in Albania. Which statements are true?",("I and II","I only","II only")),
("model_compiler","A positive integer prime factorization arithmetic with divisor functions has positive target integer of three hundred sixty. Find Euler totient.",("96","144","48")),
("goal_first","Find euler totient given that positive integer prime factorization arithmetic with divisor functions: positive target integer=360.",("96","144","48")),
("respective_fields","Real householder vector reflection in euclidean coordinates: original vector and normal vector are [5,1,4] and [1,1,0], respectively. Find projection scalar along normal.",("3","5","1")),
("model_inverse","Inverse model: positive integer prime factorization arithmetic with divisor functions: positive target integer=@x. Find euler totient. Domain of @x={5,6,9}. Observed output=2. Find @x",("6","5","9")),
("model_comparison","Compare exact scenarios: A: positive integer prime factorization arithmetic with divisor functions: positive target integer=9. Find euler totient. B: positive integer prime factorization arithmetic with divisor functions: positive target integer=10. Find euler totient. Find output B minus output A",("-2","2","0")),
("constraint_counts",CSP+"How many solutions are there?",("2","3","1")),
("constraint_counts",CSP+"How many solutions also satisfy y==3?",("1","2","0")),
("constraint_modal",CSP+"Which condition must be true?",("x==1","y==3","y==2")),
("constraint_optimize",CSP+"Find the maximum of x*y.",("3","2","4")),
("constraint_projection",CSP+"What are the possible values of y?",("{2,3}","{1,2}","{3}")),
("constraint_projection",CSP+"How many distinct values can y take?",("2","1","3")),
("constraint_redundancy","Finite constraint problem: domains: x={1,2,3}. Constraints: x>=2; x<=3; x<3. Which numbered constraint is redundant?",("2","1","3")),
("relational_setops","Relations: t(x)={(a),(b)}; u(x)={(b),(c)}. t union u",("{(a),(b),(c)}","{(b)}","{(a),(c)}")),
("relational_setops","Relations: t(x)={(a),(b)}; u(x)={(b),(c)}. Count t except u",("1","2","3")),
("relational_semijoin",R+"Return the left semijoin of t and u",("{(a,x),(c,x)}","{(b,y)}","{(a,x)}")),
("relational_semijoin",R+"Count the left antijoin of t and u",("1","2","3")),
("relational_division","Relations: t(person,course)={(a,x),(a,y),(b,x)}; u(course)={(x),(y)}. Return relational division of t by u",("{(a)}","{(b)}","{(a),(b)}")),
("relational_cartesian","Relations: t(x)={(a),(b)}; u(y)={(1),(2),(3)}. Count the cartesian product of t and u",("6","5","2")),
("relational_integrity","Table: t(id,dept)={(a,x),(b,y),(c,x)}. Which column set uniquely identifies every row of t",("{id}","{dept}")),
("relational_integrity",R+"How many rows of t violate the foreign key (dept) referencing u(dept)",("1","2","3")),
("fd_decomposition",FD+"Which binary decomposition is lossy?",("{A,C},{B,C}","{A,B},{B,C}","{A,B},{A,C}")),
("fd_preservation",FD+"Which decomposition is dependency preserving?",("{A,B},{B,C}","{A,B},{A,C}","{A,C},{B,C}")),
("causal_conditional",P+"Find the observational probability of y=true given x=true.",("1/2","1/6","1/3")),
("causal_abduction",P+"Find the counterfactual probability of y=true under do(x=true) given factual y=false.",("2/5","1/2","0")),
("causal_potential_outcomes",P+"Find the probability that y would be true under do(x=true) and false under do(x=false).",("1/2","1/3","1/6")),
("d_separation","Causal DAG: nodes={x,y,z}; edges={x->z,y->z}. Which conditioning set d-separates {x} from {y}?",("{}","{z}")),
("d_separation","Causal DAG: nodes={x,y,z}; edges={z->x,z->y}. Are {x} and {y} d-separated given {z}?",("yes","no")),
("backdoor_adjustment",G+"Which set satisfies the back-door criterion for the effect of x on y?",("{z}","{}")),
("decision_expected",D+"Probabilities=[3/4,1/4]. Which action maximizes expected payoff?",("b","a","c")),
("decision_expected",D+"Probabilities=[3/4,1/4]. Find the expected payoff of b.",("9/2","3","6")),
("decision_regret",D+"Which action minimizes maximum regret?",("a","b","c")),
("decision_regret",D+"Find the maximum regret of b.",("6","4","8")),
("decision_conservative",D+"Which action is selected by maximin?",("b","c","a")),
("decision_conservative",D+"Which action maximizes the Hurwicz criterion with optimism coefficient 1/2?",("a","b","c")),
("decision_dominance",D+"Which action is strictly dominated?",("c","a","b")),
("decision_dominance",D+"How many actions are on the Pareto frontier?",("2","1","3")),
("decision_information",D+"Probabilities=[3/4,1/4]. Find the expected value of perfect information.",("3/2","3","0")),
]
NEGATIVE=[
("constraint_counts","Finite constraint problem: domains: x={1,1}. Constraints: x>0. How many solutions are there?",("1","2")),
("constraint_modal","Finite constraint problem: domains: x={1}. Constraints: x>2. Which condition must be true?",("x==1","x==2")),
("constraint_optimize","Finite constraint problem: domains: x={1}. Constraints: x>0. Find the maximum of z.",("1","2")),
("relational_setops","Relations: t(x)={(a)}; u(y)={(b)}. Count t union u",("1","2")),
("relational_integrity","Relations: t(x)={(a)}; u(y,id)={(a,1),(a,2)}. How many rows of t violate the foreign key (x) referencing u(y)",("0","1")),
("backdoor_adjustment","Causal DAG: nodes={x,y}; edges={x->y,y->x}. Which set satisfies the back-door criterion for the effect of x on y?",("{}","{y}")),
("causal_abduction",P+"Find the counterfactual probability of y=true under do(x=true) given factual z=true.",("1","0")),
("decision_expected",D+"Probabilities=[1,1]. Which action maximizes expected payoff?",("a","b","c")),
("decision_expected",D+"Which action maximizes expected payoff?",("a","b","c")),
]
def reader(name):return importlib.import_module("mmlu_r34n_"+name).infer
class R34Reasoning(unittest.TestCase):
    def test_pos(self):
        for name,q,c in CASES:
            with self.subTest(name=name,q=q):
                f=reader(name);v=f(q,c);self.assertIsNotNone(v,(name,q))
                self.assertEqual(v[0],0,v)
                self.assertEqual(f(q,c[::-1])[0],len(c)-1)
                self.assertIsNone(f(q,(*c,c[0])))
    def test_negative(self):
        for name,q,c in NEGATIVE:
            with self.subTest(name=name,q=q):self.assertIsNone(reader(name)(q,c))
if __name__=="__main__":unittest.main()
