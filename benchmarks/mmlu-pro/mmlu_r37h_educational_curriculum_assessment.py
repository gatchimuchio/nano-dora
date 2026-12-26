# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: educational curriculum assessment."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_educational_curriculum_assessment",concept_rows("""
vertical articulation~~instructional curriculum and assessment~expectations arranged across successive levels;later content builds on prerequisites~function=ensure developmental continuity
horizontal articulation~~instructional curriculum and assessment~courses at comparable level coordinate expectations;alignment reduces inconsistent opportunities~function=ensure coherence within level
criterion referenced interpretation~~instructional curriculum and assessment~performance evaluated against specified competency standard;peer relative rank not required~function=judge attainment of learning criteria
norm referenced interpretation~~instructional curriculum and assessment~performance compared with reference population;rank indicates comparative standing~function=describe relative academic performance
ipsative assessment~~instructional curriculum and assessment~current performance compared with same learner's previous performance;focus is individual improvement~function=measure longitudinal progress
mastery assessment~~instructional curriculum and assessment~learner demonstrates predefined competency threshold;instruction and reassessment continue as needed~function=verify achieved skills
performance task assessment~~instructional curriculum and assessment~learner produces application of knowledge in realistic task;evaluation uses performance criteria~function=assess practical demonstration
anchor paper~~instructional curriculum and assessment~sample response represents rubric level;scorers compare with shared examples~function=calibrate scoring judgment
moderation of marking~~instructional curriculum and assessment~assessors compare judgments against common standards;process resolves inconsistent interpretation~function=improve comparability
"""),entity_rows("""

"""))
infer=G.infer
