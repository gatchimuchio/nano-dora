# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: social attribution intergroup."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_social_attribution_intergroup",concept_rows("""
discounting principle in attribution~~social cognition and intergroup relations~causal weight decreases when alternative plausible causes are present;multiple sufficient explanations reduce need for inferred factor~function=adjust attribution under competing explanations
augmentation principle in attribution~~social cognition and intergroup relations~causal weight of facilitating factor increases with inhibitory force present;outcome despite obstacle implies stronger contribution~function=adjust attribution against opposing causes
counterfactual mutability~~social cognition and intergroup relations~simulation more readily alters exceptional controllable or recent event features;ease of alternatives influences judgment~function=explain selection of counterfactual antecedents
correspondence inference~~social cognition and intergroup relations~observer infers disposition from behavior;choice effects and desirability affect informativeness~function=explain trait inference from action
ingroup projection~~social cognition and intergroup relations~ingroup characteristics treated as prototypical of wider category;comparison legitimizes ingroup norms as general~function=analyze bias in shared identity
mutual intergroup differentiation~~social cognition and intergroup relations~groups cooperate while retaining valued distinct identities;interdependence encourages positive attitude without erasure~function=explain contact with subgroup preservation
imagined intergroup contact~~social cognition and intergroup relations~mental simulation of positive outgroup interaction affects attitudes;effects depend on context and simulation quality~function=study simulated contact
realistic group conflict theory~~social cognition and intergroup relations~competition for scarce resources promotes intergroup hostility;shared goals can reduce conflict~function=explain material basis of prejudice
relative deprivation theory~~social cognition and intergroup relations~perceived disparity between deserved and attained outcomes causes dissatisfaction;comparison group shapes grievance~function=explain discontent from social comparison
"""),entity_rows("""

"""))
infer=G.infer
