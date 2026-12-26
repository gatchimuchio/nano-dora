# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: philosophy knowledge social."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_philosophy_knowledge_social",concept_rows("""
epistemic dependence~~social epistemology~person relies on other knowers for justified knowledge;division of intellectual labor makes reliance unavoidable in many domains~function=analyze dependence on expertise
expert disagreement~~social epistemology~recognized specialists offer incompatible conclusions;nonexpert must evaluate credibility evidence and independence~function=study rational reliance under disagreement
peer disagreement~~social epistemology~agents comparable in evidence and epistemic ability hold opposed beliefs;disagreement provides higher order evidence about judgment~function=evaluate rational belief revision among peers
conciliationism about disagreement~~social epistemology~agent should reduce confidence after discovering peer disagreement in specified circumstances;opponent's judgment is treated as evidence about own reliability~function=model belief adjustment to epistemic peers
steadfast view of disagreement~~social epistemology~agent may retain belief despite peer disagreement under defended conditions;first order reasons can remain decisive~function=model persistence under conflicting judgment
higher order evidence~~social epistemology~information concerns quality or reliability of evidence processing;can alter rational confidence without changing direct evidence~function=evaluate confidence in reasoning
defeat by undercutting~~social epistemology~new evidence weakens connection between reason and conclusion;does not necessarily support opposite proposition~function=identify loss of evidential support
defeat by rebuttal~~social epistemology~new evidence directly supports contrary conclusion;competes with previous positive evidence~function=identify conflict about proposition truth
epistemic exploitation~~social epistemology~marginalized person expected to supply burdensome explanatory labor;demand transfers costs of understanding to vulnerable knower~function=analyze unfair knowledge production demands
epistemic trespassing~~social epistemology~expert asserts judgments outside their competence based on inadequate expertise;reputation in one domain may mislead audience about another~function=identify authority boundary violation
doxastic voluntarism~~social epistemology~belief is subject to voluntary control under thesis;theory distinguishes direct belief choice from indirect evidence seeking~function=assess agency over convictions
"""),entity_rows("""

"""))
infer=G.infer
