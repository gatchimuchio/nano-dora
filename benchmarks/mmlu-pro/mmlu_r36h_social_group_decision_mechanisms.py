# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: social group decision mechanisms."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_social_group_decision_mechanisms",concept_rows("""
common knowledge effect group~~social psychology group interaction concepts~discussion favors information known by several members;uniquely held evidence is less likely to be shared~function=explain incomplete pooling in collective decisions
hidden profile task~~social psychology group interaction concepts~correct choice requires combining distributed information across participants;individual initial information favors inferior option~function=study group information pooling failures
shared information bias~~social psychology group interaction concepts~participants disproportionately mention already known facts;unique relevant evidence receives less discussion time~function=diagnose redundancy in group reasoning
social projection process~~social psychology group interaction concepts~person uses own attitudes to infer attitudes of others;perceived similarity may reflect self based inference~function=explain egocentric social prediction
outgroup homogeneity bias~~social psychology group interaction concepts~members of external group are perceived as more similar than own group members;within group variability is underestimated~function=describe asymmetry in social differentiation
aversive racism theory~~social psychology group interaction concepts~person endorses explicit equality while automatic bias may remain;ambiguous decision criteria can permit differential behavior~function=model discrepancy between stated values and behavior
system justification motive~~social psychology group interaction concepts~existing social arrangements are defended as legitimate;people may rationalize systems even when personally disadvantaged~function=explain motivation to preserve perceived order
social dominance orientation~~social psychology group interaction concepts~individual endorses greater hierarchy between social groups;preference concerns group based inequality~function=characterize attitude toward intergroup dominance
optimal distinctiveness theory~~social psychology group interaction concepts~group identification balances needs for belonging and differentiation;identity becomes attractive when both needs are served~function=explain selection of social category affiliation
intergroup contact optimal conditions~~social psychology group interaction concepts~equal status common goals cooperation and institutional support characterize favorable contact;contact quality influences potential prejudice reduction~function=explain conditions supporting constructive group relations
extended contact effect~~social psychology group interaction concepts~knowledge that ingroup member has outgroup friend alters attitudes;direct personal cross group interaction is unnecessary~function=describe indirect contact mechanism
recategorization common ingroup~~social psychology group interaction concepts~former opposing groups are represented within inclusive shared identity;group boundary shift changes social evaluation~function=reduce intergroup bias through categorization change
"""),entity_rows("""

"""))
infer=G.infer
