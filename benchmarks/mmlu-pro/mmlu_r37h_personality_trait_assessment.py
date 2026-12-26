# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: personality trait assessment."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_personality_trait_assessment",concept_rows("""
aggregation principle in personality~~personality and individual differences~averaging behavior across occasions improves stable trait estimate;individual events include situation variance~function=improve trait measurement reliability
person environment fit~~personality and individual differences~individual characteristics align with environmental demands or resources;compatibility can influence adjustment and performance~function=evaluate environmental compatibility
facet level trait~~personality and individual differences~specific dimension nested within broader personality domain;facet captures narrower behavioral tendency~function=improve trait description resolution
circumplex trait model~~personality and individual differences~interpersonal characteristics arranged around circular dimensions;adjacent styles share combinations of axes~function=map interpersonal style relationships
person centered personality analysis~~personality and individual differences~profiles across measures compared as patterns;classification focuses on within person configuration~function=describe holistic trait profiles
variable centered personality analysis~~personality and individual differences~trait relationships estimated across persons;factor models capture population covariation~function=analyze trait distribution
implicit personality theory~~personality and individual differences~perceiver assumes some personal traits co occur;inferred characteristics exceed direct evidence~function=explain trait inference from cues
idiographic assessment~~personality and individual differences~individual characterized through person specific context and patterns;differs from universal group norm comparison~function=capture unique functioning
nomothetic assessment~~personality and individual differences~scores mapped to dimensions comparable across people;standardized measurements support comparison~function=characterize population based traits
response inconsistency index~~personality and individual differences~assessment detects contradictory answers across similar items;high values may signal low engagement~function=evaluate self report interpretability
acquiescence response style~~personality and individual differences~respondent endorses statements regardless of direction;bias can distort scales~function=identify agreement bias
"""),entity_rows("""

"""))
infer=G.infer
