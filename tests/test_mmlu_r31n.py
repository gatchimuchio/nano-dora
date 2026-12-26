# SPDX-License-Identifier: Apache-2.0
"""Independent semantic, logical and dimensional tests of R31."""
import importlib,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
CASES=[
("categorical_models","Premises: All A are B; No B are C; Some D are A. Which conclusion must follow?",("Some D are not C","All C are D","Some A are C"),0),
("categorical_models","Premises: Some A are B; All B are C. Which statement cannot be true?",("No A are C","Some C are A","All A are C"),0),
("role_queries","What does feudalism do?",("bind land tenure to service","elect a president","produce electricity"),0),
("role_pairs","Which pair correctly matches a country with its capital?",("Japan: Tokyo","France: Rome","Italy: Cairo"),0),
("role_conjunction","Which country has a capital of Cairo and is located in Africa?",("Egypt","Japan","Italy"),0),
("joint_ontology","Which is an example of a historical institution?",("feudalism","chloroplast","photosynthesis"),0),
("vignette_frames","A trade association sets standards of quality and regulates entry. Which concept is being demonstrated?",("guild system","feudalism","industrialization"),0),
("scoped_claim","Which statement is most accurate regarding Magna Carta?",("The year of Magna Carta was 1215","The year of Magna Carta was 1512","The year of Magna Carta was 1600"),0),
("claim_list","Consider the following statements about Magna Carta: I. The year of Magna Carta was 1215. II. The year of Magna Carta was 1512. III. The location of Magna Carta was England. Which statements are correct?",("I and III","II only","I and II"),0),
("comparison_facts","Which pair correctly identifies the capital of Japan and Egypt, respectively?",("Tokyo, Cairo","Cairo, Tokyo","Rome, Tokyo"),0),
("history_intervals","How many years did the Heian period last?",("391 years","390 years","490 years"),0),
("shared_roles","Which country shares the same location as France?",("Italy","Japan","Egypt"),0),
("taxonomy_pairs","Which pair correctly matches a concept with its category?",("feudalism: historical institution","chloroplast: historical institution","photosynthesis: historical institution"),0),
("logic_equations","Which formula is logically equivalent to p -> q?",("!p | q","p & q","q -> p"),0),
("logic_equations","Which formula is a tautology?",("p | !p","p & !p","p -> q"),0),
("logic_equations","How many truth assignments satisfy p | q?",("3","1","4"),0),
("logic_valuation","Given p=true, q=false. What is the truth value of p -> q?",("false","true","undetermined"),0),
("logic_countermodels","Premises: p -> q; q. Conclusion: p. Which valuation is a counterexample?",("p=false, q=true","p=true, q=true","p=false, q=false"),0),
("number_words","Convert three quarters to a percentage.",("75%","25%","3%"),0),
("conversion","Convert three kilopascals to pascals.",("3000 Pa","300 Pa","30 Pa"),0),
("quant_compiler","A small-tax incidence model has absolute elasticity of demand of two. Elasticity of supply of three. Find share of tax borne by buyers",("60%","40%","50%"),0),
("quant_compiler","A linear elastic cantilever beam with a tip point load has load of 1 kN. Length of 2 m. Elastic modulus of 200 GPa. Area moment of inertia of 100 cm^4. Find maximum deflection in meters",("1/75 m","1/7.5 m","1/15 m"),0),
]
NEGATIVE=[
("categorical_models","Premises: All A are B; No A are B; Some A are A. Which conclusion must follow?",("Some A are B","No A are A","All B are A")),
("quant_compiler","A small-tax incidence model has absolute elasticity of demand of two. Elasticity of supply of three. Elasticity of supply of four. Find share of tax borne by buyers",("60%","40%","50%")),
("quant_compiler","A small-tax incidence model has absolute elasticity of demand of two. Elasticity of supply of three. An unrelated subsidy is active. Find share of tax borne by buyers",("60%","40%","50%")),
("logic_countermodels","Premises: p; !p. Which formula must follow?",("q","!q","r")),
("logic_valuation","Given p=true. What is the truth value of p -> q?",("false","true","undetermined")),
("conversion","Convert 3 Pa to meters.",("3 m","300 m")),
("role_conjunction","Which country has a capital of Cairo and is located in Europe?",("Egypt","Japan","Italy")),
]
def reader(name):return importlib.import_module("mmlu_r31n_"+name).infer
class TestR31N(unittest.TestCase):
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
