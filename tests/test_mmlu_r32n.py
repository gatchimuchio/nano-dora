# SPDX-License-Identifier: Apache-2.0
"""Independent generated cross-domain questions, not evaluation data."""
import importlib,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
CASES=[
("exact_named_subject","What is false sharing?",("processors update distinct data on same cache line; coherence traffic despite distinct locations","hardware executes instructions in program order","memory allocation is independent of cache lines"),0),
("exact_named_subject","What causes false sharing?",("shared cache line","infinite memory","independent process identifiers"),0),
("scoped_truth","Which statement is false regarding Magna Carta?",("The year of Magna Carta was 1512","The year of Magna Carta was 1215","The location of Magna Carta was England"),0),
("temporal_comparisons","Which document was signed between Magna Carta and Treaty of Versailles?",("declaration of independence","Magna Carta","treaty of versailles"),0),
("role_values_pair","Which pair correctly identifies the capital and location of Japan, respectively?",("(Tokyo, Asia)","(Asia, Tokyo)","(Rome, Europe)"),0),
("finite_quantifiers","Finite universe U={a,b,c}; predicate p={a,b}; predicate q={b}. Which formula is true?",("forall x: q(x) -> p(x)","forall x: p(x) -> q(x)","exists x: q(x) & !p(x)"),0),
("finite_quantifiers","Finite universe U={a,b}; relation r={(a,b),(b,a)}. Which formula is true?",("forall x: exists y: r(x,y)","exists x: forall y: r(x,y)","forall x: r(x,x)"),0),
("taxonomy_lca","What is the most specific common category of mitochondrion and chloroplast?",("organelle","historical institution","country"),0),
("model_compiler","A regular finite continued fraction with partial quotients in order: partial quotients = [1,2,2]. Find value",("7/5","5/7","5/3"),0),
("model_respectively","A small-tax incidence model: absolute elasticity of demand and elasticity of supply are two and three, respectively. Find share of tax borne by buyers",("60%","40%","50%"),0),
("model_goal_first","Find share of tax borne by buyers given that a small-tax incidence model has absolute elasticity of demand of two. Elasticity of supply of three.",("60%","40%","50%"),0),
("temperature_scale","Convert 68 degrees Fahrenheit to Celsius.",("20 °C","36 °C","25 °C"),0),
("temperature_scale","Convert a temperature difference of 18 degrees Fahrenheit to Celsius.",("10 °C","-7.8 °C","18 °C"),0),
("unit_comparisons","Which measurement has the greatest magnitude?",("2 kPa","1900 Pa","1.8 kPa"),0),
("rounding","Round 0.0062743 to 3 significant figures.",("0.00627","0.0063","0.006"),0),
("rounding","Round 12.345 to 2 decimal places using round half to even.",("12.34","12.35","12.3"),0),
("role_paths","What is the capital of the country where Abu Simbel is located?",("Cairo","Rome","Tokyo"),0),
("role_paths","What is the capital of the location of Abu Simbel?",("Cairo","Rome","Tokyo"),0),
("role_queries","What is Japan's capital?",("Tokyo","Rome","Cairo"),0),
("role_queries","Which country has Tokyo as its capital?",("Japan","Egypt","France"),0),
("ontology_filter","Which is an instance of organelle that produces ATP?",("mitochondrion","chloroplast","feudalism"),0),
("role_join_inverse","Which country is located in the location of France?",("Italy","Egypt","Japan"),0),
("role_analogy","Japan is to Tokyo as Egypt is to what?",("Cairo","Rome","Paris"),0),
("natural_entailment","Premises: If the sensor is active then the lamp is lit; the lamp is not lit. Which statement must follow?",("the sensor is not active","the sensor is active","the window is closed"),0),
("natural_entailment","Premises: either the lamp is lit or the sensor is active, but not both; the lamp is lit. Which statement must be true?",("the sensor is not active","the sensor is active","the window is closed"),0),
("necessary_sufficient","Premises: If p then q. Classify p as a condition for q.",("sufficient but not necessary","necessary but not sufficient","necessary and sufficient"),0),
("necessary_sufficient","Premises: If p then q. Classify q as a condition for p.",("necessary but not sufficient","sufficient but not necessary","necessary and sufficient"),0),
("natural_equivalence","Which statement is logically equivalent to if the sensor is active then the lamp is lit?",("if the lamp is not lit then the sensor is not active","if the lamp is lit then the sensor is active","the sensor is active and the lamp is lit"),0),
("order_models","a, b, c and d are arranged in a line. a is immediately before b; c is first; d is after b. Which item must be third?",("b","a","d"),0),
("order_models","a, b, c are arranged in a line. a is before b. How many arrangements are possible?",("3","2","6"),0),
("bijection_models","a, b and c are assigned one-to-one to x, y and z. a gets x; b does not get y. What must c receive?",("y","x","z"),0),
("bijection_models","a, b, c are matched one-to-one with x, y, z. a gets x. How many matchings are possible?",("2","3","6"),0),
("boolean_forms","Which formula is an equivalent conjunctive normal form of p -> q?",("!p | q","p -> q","p & q"),0),
("boolean_count","Premises: p -> q; p | r. How many truth assignments satisfy all of the premises?",("4","5","8"),0),
("boolean_count","Premises: p -> q; q. Conclusion: p. How many countermodels?",("1","2","4"),0),
("finite_sets","Given A={1,2,3}; B={2,3,4}. Find A intersection B.",("{2,3}","{1,4}","{1,2,3}"),0),
("finite_sets","Given U={1,2,3,4}; A={1,4}; B={2}. Find the cardinality of ~(A union B).",("1","2","3"),0),
("finite_sets","Given A={1,2,3}. What is the cardinality of the power set of A?",("8","6","3"),0),
("set_relations","Given A={1,2}; B={1,2,3}; C={4}. Which statement is true?",("A is a proper subset of B","A is disjoint from B","C is a subset of B"),0),
("finite_relation","Given set U={a,b,c}; relation R={(a,b),(b,c),(a,c)}. Which property is true?",("transitive","reflexive","symmetric"),0),
("finite_relation","Given set U={a,b,c}; relation R={(a,b),(b,c)}. Find the inverse of R.",("{(b,a),(c,b)}","{(a,b),(b,c)}","{(a,c)}"),0),
("argument_forms","Premises: p -> q; !q. Conclusion: !p. Which argument form is illustrated?",("modus tollens","affirming the consequent","modus ponens"),0),
]
NEGATIVE=[
("rounding","Round 12.345 to 2 decimal places.",("12.34","12.35")),
("unit_comparisons","Which measurement has the greatest magnitude?",("2 kPa","1900 m")),
("temperature_scale","Convert -300 degrees Celsius to kelvin.",("0 K","27 K")),

("role_paths","What is the capital of the capital of Japan?",("Tokyo","Rome","Cairo")),
("natural_entailment","Premises: the lamp is lit; the lamp is not lit. Which statement must be true?",("the sensor is active","the sensor is not active")),
("natural_entailment","Premises: if p then q; q. Which statement must be true?",("p","!p")),
("order_models","a, b, c are arranged in a line. a is first; b is first. How many arrangements are possible?",("0","1","2")),
("bijection_models","a, b, c are matched one-to-one with x, y, z. a gets x; b gets x. How many matchings are possible?",("0","1","2")),
("finite_sets","Given A={1,2}; B={2,3}. Find complement A.",("{3}","{1,2}")),
("finite_relation","Given set U={a,b}; relation R={(a,c)}. Which property is true?",("reflexive","transitive")),
]
def reader(name):return importlib.import_module("mmlu_r32n_"+name).infer
class R32CrossTests(unittest.TestCase):
    def test_positive(self):
        for name,q,cs,i in CASES:
            with self.subTest(name=name,q=q):
                f=reader(name);p=f(q,cs)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],i)
                self.assertEqual(f(q,cs[::-1])[0],len(cs)-1-i)
                self.assertIsNone(f(q,(*cs,cs[i])))
    def test_negative(self):
        for name,q,cs in NEGATIVE:
            with self.subTest(name=name,q=q):self.assertIsNone(reader(name)(q,cs))
if __name__=="__main__":unittest.main()
