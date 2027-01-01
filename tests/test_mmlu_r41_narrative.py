# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic finite-world narratives; no benchmark row reused."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_r41_narrative import infer

# The prose explicitly supplies all observations used in each proof. Each row
# exercises a separate relation, inference operation or numeric output family.
CASES=[
("Ada supplies bronze. Bea supplies copper. What does Ada supply?",["bronze","copper","iron"],0,"relation_forward"),
("Ada manages the west depot. Bea manages the east depot. Who manages the east depot?",["Ada","Bea","Cy"],1,"relation_subject"),
("Aster is owned by Cedar. Birch is owned by Dune. Which item is owned by Dune?",["Aster","Birch","Cedar"],1,"inverse_relation"),
("Ada uses a lathe. Bea does not use a lathe. Cy uses a planer. Who does not use a lathe?",["Ada","Bea","Cy"],1,"negative_relation"),
("Ada owns a lathe. Ada owns a saw. Bea owns a lathe. Cy owns a saw. Which person owns a lathe and a saw?",["Ada","Bea","Cy"],0,"predicate_conjunction"),
("Ada owns a lathe. Ada does not own a saw. Bea owns a saw. Cy owns a lathe. Which person owns a lathe but not a saw?",["Ada","Bea","Cy"],0,"predicate_difference"),
("Ada owns a lathe. Bea owns a drill. Cy owns a saw. Which person owns a lathe or a planer?",["Ada","Bea","Cy"],0,"predicate_disjunction"),
("Ada studies ceramics. Ada studies forestry. Bea studies forestry. Bea studies medicine. What do Ada and Bea both study?",["ceramics","forestry","medicine"],1,"shared_relation_value"),
("Ada owns a kiln. Bea owns a press. Ada produces tiles. Bea produces foil. Which item is produced by an entity that owns a kiln?",["tiles","foil","press"],0,"typed_relative_join"),
("Every alloy is composite. Ember is an alloy. Flint is a pure element. Which item is a composite?",["Ember","Flint","Dune"],0,"typed_classification"),
("Every alloy is composite. No composite is pure element. Ember is an alloy. Flint is a pure element. Which item is not a pure element?",["Ember","Flint","Dune"],0,"negative_relation"),
("Only members of amber group are Ada, Bea and Cy. Only members of blue group are Bea and Dune. Which member belongs to both amber group and blue group?",["Ada","Bea","Cy"],1,"set_intersection"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. Which member belongs to either amber group or blue group?",["Dune","Ada","Fen"],1,"set_union"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. Which member belongs to amber group but not blue group?",["Ada","Bea","Cy"],0,"set_difference"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. Which member belongs to exactly one of amber group and blue group?",["Bea","Cy","Dune"],1,"set_xor"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. How many members belong to both amber group and blue group?",["1","2","3"],0,"set_count_intersection"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. How many members belong to either amber group or blue group?",["1","2","3"],2,"set_count_union"),
("Only members of amber group are Ada, Bea and Dune. Only members of blue group are Bea and Cy. How many members belong to amber group but not blue group?",["1","2","3"],1,"set_count_difference"),
("Only members of amber group are Ada and Bea. Only members of blue group are Bea and Cy. How many members belong to exactly one of amber group and blue group?",["1","2","3"],1,"set_count_xor"),
("Amber group consists of exactly Ada, Bea and Cy. How many members are in amber group?",["2","3","4"],1,"set_cardinality"),
("Only members of alpha group are Ada and Bea. Only members of beta group are Ada, Bea and Cy. Only members of gamma group are Dune and Fen. Which group is a subset of beta group?",["alpha group","gamma group","delta group"],0,"set_inclusion"),
("Only members of amber group are Ada and Bea. Which member is not in amber group?",["Ada","Cy","Bea"],1,"closed_set_complement"),
("Launch precedes transit. Transit precedes docking. Docking precedes return. Which event occurs between launch and docking?",["Transit","Launch","Return"],0,"temporal_interval"),
("Launch precedes transit. Transit precedes docking. Docking precedes return. Which event occurs before both transit and docking?",["Launch","Transit","Return"],0,"temporal_common_before"),
("Launch precedes transit. Transit precedes docking. Docking precedes return. Which event occurs after both transit and docking?",["Launch","Transit","Return"],2,"temporal_common_after"),
("Launch precedes transit. Transit precedes docking. Docking precedes return. Which event occurs immediately before docking?",["Launch","Transit","Return"],1,"temporal_immediate_before"),
("Launch precedes transit. Transit precedes docking. Docking precedes return. Which event occurs immediately after transit?",["Launch","Docking","Return"],1,"temporal_immediate_after"),
("Launch precedes transit. Transit precedes docking. Which event occurs before docking?",["Launch","Docking","Return"],0,"temporal_transitive_before"),
("Launch precedes transit. Transit precedes docking. Which event occurs after launch?",["Launch","Docking","Return"],1,"temporal_transitive_after"),
("Ada is older than Bea. Bea is older than Cy. Which person is older than Cy?",["Ada","Cy","Dune"],0,"order_comparison_age"),
("Ada is taller than Bea. Bea is taller than Cy. Which person is the tallest?",["Ada","Bea","Cy"],0,"order_extremum_height"),
("Launch precedes transit. Launch precedes rendezvous. Transit precedes docking. Rendezvous precedes docking. Which sequence is consistent with all given precedence relations?",["Launch, transit, rendezvous, docking","Transit, launch, rendezvous, docking","Launch, docking, transit, rendezvous"],0,"topological_order"),
("Rain causes runoff. Runoff causes erosion. Drainage causes runoff. Which variable is an indirect cause of erosion?",["Rain","Runoff","Erosion"],0,"causal_indirect_cause"),
("Rain causes runoff. Runoff causes erosion. Which variable is a direct cause of erosion?",["Rain","Runoff","Erosion"],1,"causal_direct_cause"),
("Rain causes runoff. Runoff causes erosion. Which variable is a cause of erosion?",["Rain","Snow","Erosion"],0,"causal_transitive_cause"),
("Rain causes runoff. Runoff causes erosion. Which variable is a direct effect of rain?",["Rain","Runoff","Erosion"],1,"causal_direct_effect"),
("Rain causes runoff. Runoff causes erosion. Which variable is an indirect effect of rain?",["Rain","Runoff","Erosion"],2,"causal_indirect_effect"),
("Rain causes runoff. Runoff causes erosion. Which variable is an effect of rain?",["Rain","Snow","Erosion"],2,"causal_transitive_effect"),
("Rain causes runoff. Rain causes flood. Runoff causes erosion. Which variable is a common cause of both flood and erosion?",["Rain","Runoff","Flood"],0,"causal_common_ancestor"),
("Rain causes runoff. Snow causes meltwater. Runoff causes flood. Meltwater causes flood. Which variable is a common effect of both rain and snow?",["Runoff","Meltwater","Flood"],2,"causal_common_descendant"),
("Rain causes runoff. Runoff causes erosion. Rain causes cloud. Which variable mediates the effect of rain on erosion?",["Runoff","Cloud","Rain"],0,"causal_mediator"),
("Rain causes runoff. Rain causes meltwater. Runoff causes flood. Meltwater causes flood. Flood causes damage. Which variable lies on every recorded causal path from rain to damage?",["Runoff","Meltwater","Flood"],2,"causal_path_cut"),
("Pressure increases monotonically with input. Flow decreases monotonically with pressure. What happens to flow if input increases?",["increases","decreases","unchanged"],1,"causal_signed_path"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the total mass of Aster and Birch?",["2.5 kg","2 kg","500 g"],0,"quantity_total"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the sum of mass of Aster and Birch?",["2.5 kg","2 kg","500 g"],0,"quantity_sum"),
("Aster has a score of 2 points. Birch has a score of 8 points. What is the average score of Aster and Birch?",["3","5","10"],1,"quantity_average"),
("Aster has a score of 2 points. Birch has a score of 8 points. What is the mean score of Aster and Birch?",["3","5","10"],1,"quantity_mean"),
("Aster has a score of 2 points. Birch has a score of 8 points. Cedar has a score of 17 points. What is the median score of Aster, Birch and Cedar?",["2","8","17"],1,"quantity_median"),
("Aster has a score of 2 points. Birch has a score of 8 points. Cedar has a score of 17 points. What is the range score of Aster, Birch and Cedar?",["2","8","15"],2,"quantity_range"),
("Aster has a score of 2 points. Birch has a score of 8 points. Cedar has a score of 17 points. What is the minimum score of Aster, Birch and Cedar?",["2","8","17"],0,"quantity_minimum"),
("Aster has a score of 2 points. Birch has a score of 8 points. Cedar has a score of 17 points. What is the maximum score of Aster, Birch and Cedar?",["2","8","17"],2,"quantity_maximum"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the difference in mass of Aster and Birch?",["1.5 kg","2.5 kg","500 g"],0,"quantity_difference"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the absolute difference in mass of Birch and Aster?",["1.5 kg","2.5 kg","500 g"],0,"quantity_absolute_difference"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the ratio of mass of Aster to Birch?",["1/4","2","4"],2,"quantity_ratio"),
("Aster has a price of $20. Birch has a price of $25. What is the percentage change in price from Aster to Birch?",["20%","25%","80%"],1,"quantity_percentage_change"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. Cedar has a mass of 100 g. Which item has the highest mass?",["Aster","Birch","Cedar"],0,"quantity_rank_extremum"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. Cedar has a mass of 100 g. Which item has a mass greater than 1 kg?",["Aster","Birch","Cedar"],0,"quantity_threshold"),
("Aster has a mass of 2 kg. Birch has a mass of 500 g. Cedar has a mass of 100 g. How many of Aster, Birch and Cedar have a mass at least 500 g?",["1","2","3"],1,"quantity_threshold_count"),
("Aster has a score of 2 points. Aster has a count of 1. Birch has a score of 8 points. Birch has a count of 3. What is the weighted average score of Aster and Birch using their count?",["5","6.5","8"],1,"quantity_weighted_mean"),
("Ada possesses a lathe. Bea owns a lathe. Who owns a lathe?",["Ada","Bea","Cy"],1,"relation_subject"),
("Ada requires a gasket. Bea needs a gasket. Cy depends on a gasket. Who depends on a gasket?",["Ada","Bea","Cy"],2,"relation_subject"),
("Aster is a component of Birch. Cedar is contained in Birch. Which item is a part of Birch?",["Aster","Cedar","Dune"],0,"relation_subject"),
("Aster is directly connected to Birch. Cedar is linked to Birch. Which item is connected to Birch?",["Aster","Cedar","Dune"],0,"relation_subject"),
("Aster is mutually connected to Birch. Cedar is connected to Dune. Which item is connected to Aster?",["Birch","Cedar","Dune"],0,"relation_subject"),
("Alloy is a type of composite. Composite is a type of material. Which item is a type of material?",["alloy","polymer","ceramic"],0,"class_subsumption"),
("Pressure increases monotonically with input. Flow decreases monotonically with pressure. What happens to flow if input decreases?",["increases","decreases","unchanged"],0,"causal_signed_path"),
]

ABSTAINS=[
 ("Ada owns a lathe. Bea owns a saw. Who does not own a lathe?",["Ada","Bea","Cy"]),
 ("Ada owns a lathe. Ada does not own a lathe. Who owns a lathe?",["Ada","Bea","Cy"]),
 ("Ada owns a lathe. Bea owns a lathe. Who owns a lathe?",["Ada","Bea","Cy"]),
 ("Only members of alpha are Ada and Bea. Cy belongs to alpha. Who belongs to alpha?",["Ada","Bea","Cy"]),
 ("Ada belongs to alpha. Bea belongs to alpha. How many members are in alpha?",["1","2","3"]),
 ("Launch precedes transit. Transit precedes launch. Which event occurs before transit?",["Launch","Transit","Return"]),
 ("Launch precedes transit. Launch precedes docking. Which event occurs immediately after launch?",["Launch","Transit","Docking"]),
 ("Pressure increases monotonically with input. Flow decreases monotonically with input. Flow increases monotonically with pressure. What happens to flow if input increases?",["increases","decreases","unchanged"]),
 ("Input causes pressure. Pressure causes input. Which variable is a direct effect of input?",["input","pressure","flow"]),
 ("Aster has a mass of 2 kg. Birch has a mass of 5 s. What is the total mass of Aster and Birch?",["2 kg","7 kg","5 s"]),
 ("Aster has a mass of 2 kg. Aster has a mass of 3 kg. Birch has a mass of 500 g. What is the total mass of Aster and Birch?",["2.5 kg","3.5 kg","5.5 kg"]),
 ("Aster has a mass of 2 kg. Birch has a mass of 500 g. What is the total mass of Aster and Birch?",["2.5 kg","2500 g","3 kg"]),
 ("Ada owns a lathe. She is very kind. Who owns a lathe?",["Ada","Bea","Cy"]),
 ("Aster has a score of 2 points. Birch has a score of 8 points. Which item has the highest score?",["Aster","Birch","Cedar"]),
 ("Ada possesses a lathe. Bea owns a saw. Who owns a lathe?",["Ada","Bea","Cy"]),
 ("Ada owns a lathe. Bea possesses a saw. Who possesses a lathe?",["Ada","Bea","Cy"]),
 ("Ada possesses a lathe. Bea owns a lathe. Who does not own a lathe?",["Ada","Bea","Cy"]),
 ("Ada requires a gasket. Bea needs a gasket. Who depends on a gasket?",["Ada","Bea","Cy"]),
 ("Ada requires a gasket. Bea depends on a valve. Who needs a gasket?",["Ada","Bea","Cy"]),
 ("Ada delivers a box. Bea provides a crate. Who supplies a box?",["Ada","Bea","Cy"]),
 ("Aster contains Cedar. Birch is a part of Dune. Which item is a part of Aster?",["Cedar","Birch","Dune"]),
 ("Aster is a part of Cedar. Birch is a component of Dune. Which item is a component of Cedar?",["Aster","Birch","Dune"]),
 ("Ada is based in Osaka. Bea is located in Kyoto. Which person is located in Osaka?",["Ada","Bea","Cy"]),
 ("Aster is connected to Birch. Cedar is directly connected to Dune. Which item is directly connected to Birch?",["Aster","Cedar","Dune"]),
 ("Aster is connected to Birch. Cedar is connected to Dune. Which item is connected to Aster?",["Birch","Cedar","Dune"]),
 ("Training promotes endurance. Endurance increases efficiency. What happens to efficiency if training increases?",["increases","decreases","unchanged"]),
 ("Training increases endurance. Endurance decreases fatigue. What happens to fatigue if training increases?",["increases","decreases","unchanged"]),
 ("Aster leads to Birch. Birch causes Cedar. Which variable is a direct cause of Birch?",["Aster","Cedar","Birch"]),
 ("Every alloy is conductive. Ember belongs to alloy. Which item is a conductive?",["Ember","Flint","Dune"]),
 ("Ember is classified as alloy. Flint is an alloy. Which item is a conductive?",["Ember","Flint","Dune"]),
 ("Every alloy is conductive. Every polymer is flexible. Which item is a type of conductive?",["alloy","polymer","ceramic"]),
 ("Aster has a weight of 2 kg. Birch has a weight of 1 kg. What is the total weight of Aster and Birch?",["3 kg","1 kg","2 kg"]),
 ("Aster has a price of $2. Birch has a price of 1 USD. What is the total price of Aster and Birch?",["3 USD","1 USD","2 USD"]),
 ("Ada is shorter than Bea. Bea is taller than Cy. Which person is taller than Ada?",["Bea","Cy","Dune"]),
]

class NarrativeR41(unittest.TestCase):
    def test_independent_operations_and_reverse(self):
        observed=set()
        for q,c,expected,rule in CASES:
            with self.subTest(q=q):
                p=infer(q,c)
                self.assertIsNotNone(p)
                self.assertEqual(p[0],expected,p)
                self.assertEqual(p[1],"r41_narrative_"+rule,p)
                reverse=infer(q,c[::-1]); self.assertIsNotNone(reverse)
                self.assertEqual(reverse[0],len(c)-1-expected)
                self.assertEqual(reverse[1:],p[1:])
                observed.add(p[1])
        self.assertGreaterEqual(len(observed),30)
    def test_abstentions(self):
        for q,c in ABSTAINS:
            with self.subTest(q=q):self.assertIsNone(infer(q,c))
    def test_registered_proof_api_and_public_judgment(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        from nanodora import 判断,支援設定
        support=支援設定(登録能力=(SpecialistCalculations(),))
        # Select a variety of proof modes, without asserting that the legacy
        # family must abstain on every synthetic input.
        for i in (0,8,15,22,31,40,42,47,54,58):
            q,c,expected,_=CASES[i]
            with self.subTest(q=q):
                p=find_proof(q,c);self.assertIsNotNone(p)
                self.assertEqual(p.index,expected,p); self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
                result=判断({"問い":q,"候補":c},支援=support)
                self.assertEqual(result["状態"],"COMMIT",result)
                self.assertEqual(result["採用"]["本文"],c[expected])
if __name__=="__main__": unittest.main()
