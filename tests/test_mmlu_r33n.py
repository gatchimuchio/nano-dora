# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic examples for R33 reasoning capabilities."""
import importlib,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
CASES=[
("nested_roles","What is the capital of the country where Iwate Prefecture is located?",("Tokyo","Rome","Cairo"),0),
("model_compiler","A nonnegative integer solutions of a times x plus b times y equals c has coefficient a of three. Coefficient b of five. Constant c of thirty. Find maximum x.",("10","6","5"),0),
("goal_first","Find maximum y given that nonnegative integer solutions of a times x plus b times y equals c: coefficient a=3; coefficient b=5; constant c=30.",("6","10","3"),0),
("respective_fields","Nonnegative integer solutions of a times x plus b times y equals c: coefficient a, coefficient b, and constant c are 3, 5, and 30, respectively. Find number of nonnegative solutions.",("3","2","4"),0),
("difference_entailment","Real difference constraints: a-b<=3; b-c<2. Which inequality must be true?",("a-c<5","c-a<0","a-c<=4"),0),
("difference_entailment","Difference constraints: a is exactly 2 units greater than b; b is at least 3 units greater than c. Which constraint cannot be true?",("a-c<5","a-c=5","a-c>=5"),0),
("difference_extrema","Difference constraints: a-b<=3; b-c<=2. Find the maximum of a-c.",("5","3","4"),0),
("difference_extrema","Difference constraints: a-b<3; b-c<=2. Find the supremum of a-c.",("5","3","4"),0),
("relational_selection","Table: t(id,dept,amount)={(a,x,10),(b,x,20),(c,y,7)}. Query: select distinct dept from t where amount>=10",("{(x)}","{(y)}","{(x),(y)}"),0),
("relational_selection","Table: t(id,amount)={(a,10),(b,20),(c,7)}. How many rows satisfy amount>=10 in t?",("2","1","3"),0),
("relational_join","Relations: t(id,dept)={(a,x),(b,x),(c,y)}; u(dept,city)={(x,p),(y,q)}. Query: select id,city from t natural join u",("{(a,p),(b,p),(c,q)}","{(a,q),(b,q),(c,p)}","{(a,p)}"),0),
("relational_join","Relations: t(id,dept)={(a,x),(b,x),(c,y)}; u(dept,city)={(x,p),(x,q)}. How many rows are in the natural join of t and u?",("4","2","3"),0),
("relational_aggregate","Table: t(id,dept,amount)={(a,x,10),(b,x,20),(c,y,7)}. Query: select sum(amount) from t where dept=x",("30","37","20"),0),
("relational_aggregate","Table: t(id,dept,amount)={(a,x,10),(b,x,20),(c,y,7)}. Query: select dept,sum(amount) from t group by dept",("{(x,30),(y,7)}","{(x,20),(y,7)}","{(x,37)}"),0),
("attribute_closure","Attributes: A,B,C. Functional dependencies: A -> B; B -> C. Find the attribute closure of {A}.",("{A,B,C}","{A,B}","{A,C}"),0),
("attribute_closure","Attributes: A,B,C. Functional dependencies: A -> B; B -> C. Which functional dependency is implied?",("A -> C","C -> A","B -> A"),0),
("candidate_keys","Attributes: A,B,C. Functional dependencies: A -> B; B -> C. Which set is a candidate key?",("{A}","{A,B}","{B}"),0),
("candidate_keys","Attributes: A,B,C. Functional dependencies: A -> B; B -> A. How many candidate keys are there?",("2","1","3"),0),
("database_normal_forms","Attributes: A,B,C. Functional dependencies: A -> B; B -> C. Assuming the relation is in first normal form, what is the highest normal form guaranteed?",("2NF","BCNF","3NF"),0),
("partial_interpretations","Partial interpretation: universe={a,b}; predicate p: true={a}, false={}. Which formula must be true?",("exists x: p(x)","forall x: p(x)","exists x: !p(x)"),0),
("partial_interpretations","Partial interpretation: universe={a,b}; relation r: true={(a,b)}, false={(a,a),(b,b)}. Which formula cannot be true?",("forall x: r(x,x)","exists x: exists y: r(x,y)","forall x: !r(x,x)"),0),
("partial_truth_tables","Formula: p | q. Partial valuation: p=false. How many completions make the formula true?",("1","0","2"),0),
("partial_truth_tables","Formula: p & q. Partial valuation: p=false. What is the truth status of the formula?",("necessarily false","necessarily true","undetermined"),0),
("causal_population","Structural causal model: y=x and u. Independent binary exogenous probabilities: x=1/3; u=1/2. Find probability that y=true under do(x=true).",("50%","1/3","1/6"),0),
("causal_population","Structural causal model: y=x and u. Independent binary exogenous probabilities: x=1/3; u=1/2. Find average causal effect of x on y.",("50%","1/3","1/6"),0),
("causal_direct_effect","Structural equations: m=2*x; y=x+3*m. Context: x=1. Find total effect on y of changing x from 1 to 2.",("7","1","3"),0),
("causal_direct_effect","Structural equations: m=2*x; y=x+3*m. Context: x=1. Find controlled direct effect on y of changing x from 1 to 2 holding m=2 fixed.",("1","7","3"),0),
("nested_roles","What is the capital of the country where Abu Simbel is located?",("Cairo","Tokyo","Rome"),0),
("role_scope","What is the function of mitochondrion within organelle?",("aerobic ATP production","photosynthesis","protein sorting"),0),
("shared_role_pairs","Which pair shares the same location?",("(France, Italy)","(Japan, Egypt)","(Italy, Japan)"),0),
("role_constraint","Which country has a capital of Tokyo and has a location of Asia?",("Japan","Italy","Egypt"),0),
("model_pipeline","Step 1: A small-tax incidence model has absolute elasticity of demand of two. Elasticity of supply of three. Find share of tax borne by buyers as @tax. Step 2: A small-tax incidence model has absolute elasticity of demand of @tax. Elasticity of supply of two. Find share of tax borne by buyers",("10/13","3/13","3/5"),0),
("compound_units","Convert 2 kN/m^2 to Pa.",("2000 Pa","20 Pa","200 Pa"),0),
("compound_units","Convert 1 g/cm^3 to kg/m^3.",("1000 kg/m^3","1 kg/m^3","100 kg/m^3"),0),
("dimensional_equivalence","Which unit is dimensionally equivalent to N*m?",("J","W","Pa"),0),
("dimensional_equivalence","Which unit is exactly equivalent to the unit kg*m/s^2?",("N","kN","Pa"),0),
("dimensional_product","What is the dimensionally consistent unit for the quotient of J and s?",("W","Pa","N"),0),
]
NEGATIVE=[
("difference_entailment","Difference constraints: a-b<0; b-a<=0. Which inequality must be true?",("a-b<0","b-a<0")),
("difference_extrema","Difference constraints: a-b<3; b-c<=2. Find the maximum of a-c.",("5","4")),
("relational_selection","Table: t(id,dept)={(a,x),(b,x)}. Query: select dept from t",("{(x)}","{(y)}")),
("partial_interpretations","Partial interpretation: universe={a,b}; predicate p: true={a}, false={a}. Which formula must be true?",("exists x: p(x)","forall x: p(x)")),
("compound_units","Convert 2 kg to Pa.",("2 Pa","2000 Pa")),
("causal_population","Structural causal model: y=x and u. Independent binary exogenous probabilities: x=1/3; u=3/2. Find average causal effect of x on y.",("50%","100%")),
]
def reader(name):return importlib.import_module("mmlu_r33n_"+name).infer
class R33ReasoningTests(unittest.TestCase):
    def test_positive(self):
        for name,q,cs,i in CASES:
            with self.subTest(name=name,q=q):
                f=reader(name);p=f(q,cs)
                self.assertIsNotNone(p);self.assertEqual(p[0],i)
                self.assertEqual(f(q,cs[::-1])[0],len(cs)-1-i)
                self.assertIsNone(f(q,(*cs,cs[i])))
    def test_negative(self):
        for name,q,cs in NEGATIVE:
            with self.subTest(name=name,q=q):self.assertIsNone(reader(name)(q,cs))
if __name__=="__main__":unittest.main()
