# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: ethics metaethical arguments."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_ethics_metaethical_arguments",concept_rows("""
error theory morality~~metaethical and ethical theory concepts~ordinary moral judgments purport to state objective moral facts;systematic falsehood is proposed because such facts do not exist~function=explain moral discourse without moral facts
moral fictionalism~~metaethical and ethical theory concepts~moral language can be useful despite rejecting literal truth commitments;speakers may engage moral discourse as if claims were true~function=preserve practical role without realist ontology
moral particularism reasons~~metaethical and ethical theory concepts~consideration can count differently depending on context;moral judgment need not be governed by exceptionless principles~function=explain holism of moral reasons
holism of reasons~~metaethical and ethical theory concepts~feature favoring action in one context can oppose or lack force in another;normative relevance depends on surrounding circumstances~function=reject invariant polarity of individual considerations
moral supervenience~~metaethical and ethical theory concepts~morally differing situations must differ in some underlying nonmoral respect;dependency does not itself identify explanatory moral property~function=constrain consistency of moral properties
open question argument~~metaethical and ethical theory concepts~question whether proposed natural property is good remains intelligible;argument challenges simple analytic identification of goodness~function=test reductive definition of moral term
frege geach problem~~metaethical and ethical theory concepts~moral terms retain role in embedded contexts like conditionals and negations;simple attitude expression theory struggles to explain valid inference~function=challenge noncognitivist semantics
quasi realism~~metaethical and ethical theory concepts~expressivist account explains realist sounding moral discourse;project is to vindicate truth and objectivity talk without robust realist starting ontology~function=reconstruct moral discourse from attitudes
constructivism morality~~metaethical and ethical theory concepts~normative truths are explained through appropriate deliberative or constructive procedure;validity depends on construction conditions rather than antecedent moral facts under theory~function=ground morality in procedure
constitutivism normativity~~metaethical and ethical theory concepts~normative reasons are derived from features constitutive of agency or practical activity;standard is tied to what it is to act under account~function=explain authority of practical norms
buck passing account value~~metaethical and ethical theory concepts~to call object good is to say it has other properties giving reasons for favorable response;goodness itself need not be independent reason giving property~function=analyze value in terms of normative reasons
fitting attitude account value~~metaethical and ethical theory concepts~value is explained through appropriateness of favorable or unfavorable attitudes;correctness of response matters rather than actual desire alone~function=account for evaluative property through fitting response
wrong kind of reasons problem~~metaethical and ethical theory concepts~reason to adopt attitude may concern benefit of having attitude rather than merits of its target;issue challenges value analyses based on reasons for attitudes~function=distinguish object directed from state directed reasons
agent centered prerogative~~metaethical and ethical theory concepts~person can give special weight to own projects within moral permissions;morality does not always require impartial maximum good~function=explain permitted partiality
"""),entity_rows("""

"""))
infer=G.infer
