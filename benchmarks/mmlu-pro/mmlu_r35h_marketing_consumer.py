# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: marketing consumer."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_marketing_consumer",concept_rows("""
brand association~~marketing and consumer behavior~attributes or experiences become linked with brand;linked meanings influence evaluation~function=describe brand-linked memory structure
brand recall~~marketing and consumer behavior~brand is retrieved without brand-name prompt;category cue elicits remembered identity~function=measure unaided mental retrieval
brand recognition~~marketing and consumer behavior~consumer identifies brand when given cue;familiarity is distinguished from unaided recall~function=measure prompted brand awareness
brand architecture~~marketing and consumer behavior~relationship among corporate and product identities is organized;endorsement or independent naming guides portfolio~function=structure brand portfolio identities
branded house~~marketing and consumer behavior~master brand dominates across offerings;subnames retain common identity~function=consolidate offerings under shared brand
house of brands~~marketing and consumer behavior~distinct product brands maintain separate identities;corporate ownership is less prominent~function=differentiate offerings through independent brands
brand dilution~~marketing and consumer behavior~new use weakens associations of original brand;extension inconsistency reduces distinctiveness~function=identify erosion of established brand meaning
co branding~~marketing and consumer behavior~two brand identities appear together in offering;complementary reputations are combined~function=combine brand associations across partners
ingredient branding~~marketing and consumer behavior~a component identity is promoted within host product;component reputation influences final product value~function=differentiate offering through named input
positioning statement~~marketing and consumer behavior~target audience category and distinctive benefit are specified;message anchors intended market perception~function=communicate focused competitive position
microtargeting marketing~~marketing and consumer behavior~highly specific audience characteristics guide communication;messages differ across narrow audience groups~function=describe precision audience segmentation
benefit segmentation~~marketing and consumer behavior~customers are grouped by desired outcome;different benefits distinguish demand patterns~function=segment market by sought utility
customer journey map~~marketing and consumer behavior~touchpoints are organized along customer experience;emotions and tasks are identified across stages~function=visualize customer interaction sequence
service blueprint~~marketing and consumer behavior~customer actions and frontstage activities link with backstage processes;visibility line separates internal work~function=map service delivery dependencies
service recovery paradox~~marketing and consumer behavior~resolved failure can sometimes produce stronger satisfaction;successful response exceeds previously formed expectations~function=describe conditional post-failure response
"""),entity_rows("""

"""))
infer=G.infer
