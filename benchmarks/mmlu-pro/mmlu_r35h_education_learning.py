# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: education learning."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_education_learning",concept_rows("""
case-based learning~~Educational design~bounded contextual case;application of disciplinary concepts~function=practice analytical judgment using concrete scenarios
worked-example effect~~Educational design~complete demonstrated solution;novice learning with reduced search~function=promote schema acquisition by studying solution steps
fading guidance~~Educational design~gradual reduction of support;increasing learner competence~function=transfer responsibility progressively to the learner
interleaving~~Educational design~alternating related problem types;distributed category discrimination~function=improve selection of appropriate strategies
formative feedback~~Educational design~information during learning;opportunity for refinement~function=guide ongoing improvement before final judgment
"""),entity_rows("""

"""))
infer=G.infer
