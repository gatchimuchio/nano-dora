# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: motivation self regulation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_motivation_self_regulation",concept_rows("""
approach motivation~~motivational and self-regulation psychology~behavior moves toward desirable outcome;positive incentives organize action~function=describe reward-directed engagement
avoidance motivation~~motivational and self-regulation psychology~behavior aims to prevent undesirable outcome;anticipated threat guides action~function=describe harm-avoidance orientation
task value~~motivational and self-regulation psychology~individual evaluates usefulness interest or importance of task;perceived benefit shapes engagement~function=explain motivational value judgments
effort discounting~~motivational and self-regulation psychology~required effort lowers subjective reward value;more demanding action becomes less attractive~function=describe cost of exertion in decisions
goal gradient effect~~motivational and self-regulation psychology~effort increases near anticipated goal completion;perceived remaining distance decreases~function=describe acceleration as goal approaches
implementation intention~~motivational and self-regulation psychology~goal is linked to specific if-then cue;environmental trigger specifies planned response~function=translate intention into executable cue-response plan
action shielding~~motivational and self-regulation psychology~activated goal suppresses competing goal accessibility;attention stays devoted to selected objective~function=protect ongoing goal pursuit
goal disengagement~~motivational and self-regulation psychology~individual reduces commitment to unattainable aim;resources become available for reallocation~function=permit adaptive withdrawal from failed pursuits
goal reengagement~~motivational and self-regulation psychology~individual adopts alternative meaningful objective;released resources support renewed pursuit~function=support recovery of purposeful engagement
self handicapping~~motivational and self-regulation psychology~person creates obstacle before evaluation;potential failure can be attributed externally~function=protect self-image at performance cost
defensive pessimism~~motivational and self-regulation psychology~individual anticipates low performance despite prior success;preparation channels anxiety toward action~function=describe anticipatory coping strategy
possible selves~~motivational and self-regulation psychology~future identity representations organize anticipation;desired and feared identities guide current effort~function=describe motivational self-projections
identity based motivation~~motivational and self-regulation psychology~action is construed as consistent with salient identity;difficulty receives meaning from self-concept~function=explain identity-guided persistence
self concordance~~motivational and self-regulation psychology~goal aligns with personally endorsed values;internal commitment supports continued pursuit~function=describe autonomous goal alignment
self determination continuum~~motivational and self-regulation psychology~regulation ranges from external control toward internal endorsement;different motivational forms vary in perceived autonomy~function=organize degrees of self-endorsed motivation
"""),entity_rows("""

"""))
infer=G.infer
