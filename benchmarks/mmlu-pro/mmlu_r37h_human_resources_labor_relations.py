# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: human resources labor relations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_human_resources_labor_relations",concept_rows("""
wage inversion~~workforce governance and employment concepts~salary for newer or lower ranked employees exceeds established comparable staff;market hiring pressure can reverse internal pay order~function=detect anomalous compensation hierarchy
red circle pay~~workforce governance and employment concepts~employee salary exceeds established range maximum;adjustment may be limited until range catches up~function=manage incumbent wage above grade limit
green circle pay~~workforce governance and employment concepts~employee salary falls below established pay range minimum;organization may raise compensation toward range~function=identify wage below grade standard
comparable worth principle~~workforce governance and employment concepts~jobs with comparable assessed organizational value receive comparable compensation;job evaluation rather than title alone determines comparison~function=evaluate internal compensation equity
profit sharing plan~~workforce governance and employment concepts~employee payments depend on organization profit measure;individual effort connection is indirect~function=share financial results with workforce
deferred compensation~~workforce governance and employment concepts~earned rewards are paid at later specified period;deferral may support retention or tax planning~function=separate reward accrual from payout timing
cliff vesting~~workforce governance and employment concepts~ownership entitlement becomes effective fully at designated milestone;little or no gradual entitlement before milestone~function=define discrete vesting schedule
graded vesting~~workforce governance and employment concepts~entitlement increases incrementally across specified service intervals;worker acquires partial rights before full vesting~function=define staged ownership schedule
career lattice~~workforce governance and employment concepts~career progression involves lateral and diagonal movements across roles;advancement is broader than single promotion ladder~function=expand employee development pathways
succession slate~~workforce governance and employment concepts~organization identifies candidate replacements for critical roles;readiness assessment guides leadership continuity planning~function=reduce vacancy continuity risk
pattern bargaining~~workforce governance and employment concepts~agreement with one employer establishes benchmark for others;negotiation terms spread within sector~function=coordinate bargaining standards across employers
"""),entity_rows("""

"""))
infer=G.infer
