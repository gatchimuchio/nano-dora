# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: pragmatics discourse."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_pragmatics_discourse",concept_rows("""
deictic center~~linguistic pragmatics and discourse~reference system is anchored to speaker time and place;expressions depend on contextual origin~function=organize contextual interpretation of indexicals
person deixis~~linguistic pragmatics and discourse~pronouns encode discourse participant roles;speaker addressee and others are distinguished~function=identify participant-relative reference
spatial deixis~~linguistic pragmatics and discourse~expressions refer relative to contextual location;proximal and distal forms depend on position~function=identify location-relative reference
temporal deixis~~linguistic pragmatics and discourse~expressions refer relative to utterance time;yesterday or tomorrow changes with speaking occasion~function=identify time-relative reference
social deixis~~linguistic pragmatics and discourse~linguistic form marks social relation or status;honorific choices depend on participant relationship~function=identify socially contextual reference
discourse deixis~~linguistic pragmatics and discourse~expression points to portion of unfolding discourse;reference concerns adjacent utterance or text~function=identify discourse-internal pointing
cataphora~~linguistic pragmatics and discourse~referring expression precedes explanatory referent;interpretation depends on later text~function=describe forward discourse reference
bridging inference~~linguistic pragmatics and discourse~new referring expression depends on implied relation;referent was not explicitly introduced~function=link implicit discourse entity
shared common ground~~linguistic pragmatics and discourse~participants treat certain propositions as mutually available;utterances depend on accepted contextual information~function=represent presumed shared knowledge
accommodation presupposition~~linguistic pragmatics and discourse~hearer adopts assumed background proposition;interpretation proceeds despite it not being previously explicit~function=describe updating context for presupposition
presupposition cancellation~~linguistic pragmatics and discourse~background assumption loses ordinary projection;context explicitly undermines it~function=describe suspension of assumed content
scalar implicature~~linguistic pragmatics and discourse~speaker selects weaker term on ordered scale;hearer infers stronger alternative may not hold~function=derive defeasible ordered-choice inference
particularized conversational implicature~~linguistic pragmatics and discourse~inference requires specific conversational context;literal wording alone does not determine conclusion~function=describe context-sensitive implied meaning
generalized conversational implicature~~linguistic pragmatics and discourse~ordinary conversational inference arises across contexts;additional information can cancel it~function=describe default pragmatic enrichment
explicature~~linguistic pragmatics and discourse~context fills logical form to obtain explicit proposition;enrichment contributes to truth-evaluable content~function=describe pragmatic completion of stated meaning
illocutionary force~~linguistic pragmatics and discourse~utterance performs linguistic act;speaker intention determines act type under conditions~function=identify action performed by speaking
perlocutionary effect~~linguistic pragmatics and discourse~utterance changes hearer's feelings beliefs or behavior;effect is consequence rather than conventional act~function=describe outcome produced by utterance
felicity conditions~~linguistic pragmatics and discourse~speech act requires contextual appropriateness;authority or circumstances determine successful performance~function=specify conditions for successful speech act
adjacency pair~~linguistic pragmatics and discourse~two turns form conventional sequential relation;question invites answer or greeting invites return greeting~function=describe paired conversation organization
repair sequence~~linguistic pragmatics and discourse~participant detects trouble in production or understanding;clarification restores conversational progress~function=describe interactional correction mechanism
topic continuity~~linguistic pragmatics and discourse~successive clauses sustain a discourse referent;reference devices preserve interpretation across turns~function=describe maintenance of discourse subject
"""),entity_rows("""

"""))
infer=G.infer
