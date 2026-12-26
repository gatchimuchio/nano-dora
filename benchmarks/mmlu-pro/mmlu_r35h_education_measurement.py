# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: education measurement."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_education_measurement",concept_rows("""
item difficulty index~~Educational assessment~proportion of examinees correct;classical test theory~function=summarize item easiness
construct-irrelevant variance~~Educational assessment~unintended performance influence;observed scores contaminated~function=identify a validity threat from extraneous differences
differential item functioning~~Educational assessment~equal latent ability;different group response probabilities~function=flag item performance differences conditional on ability
measurement invariance~~Educational assessment~equivalent measurement parameters;comparison across groups~function=support validity of between-group comparisons
vertical scaling~~Educational assessment~scores across grade levels;common developmental scale~function=compare achievement growth across levels
criterion contamination~~Educational assessment~external criterion affected by irrelevant factor;biased validity comparison~function=diagnose distortion of criterion evidence
classical test theory~~Educational assessment~true score and error;observed score decomposition~function=model observed measurement as true score plus random error
latent trait~~Educational assessment~unobserved attribute;inference from observed responses~function=represent an underlying measured characteristic
item characteristic curve~~Educational assessment~response probability;latent ability level~function=describe item response behavior across trait values
"""),entity_rows("""

"""))
infer=G.infer
