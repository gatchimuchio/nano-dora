# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: measurement construct validation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_measurement_construct_validation",concept_rows("""
reflective measurement model~~psychological and educational measurement concepts~latent construct is assumed to cause observed indicator responses;indicator covariance is expected under common factor~function=measure latent trait through manifestations
formative measurement model~~psychological and educational measurement concepts~observed indicators combine to define composite construct;indicators need not correlate strongly because they contribute distinct dimensions~function=construct index from contributing components
multitrait multimethod matrix~~psychological and educational measurement concepts~multiple constructs are measured using multiple methods;within trait and across method associations are compared~function=evaluate convergent and discriminant validity
known groups validation~~psychological and educational measurement concepts~measure distinguishes groups independently expected to differ on construct;difference supports predicted interpretation~function=evaluate construct related evidence
criterion deficiency~~psychological and educational measurement concepts~external criterion captures only part of target performance domain;relevant outcomes are unmeasured~function=identify incomplete validity benchmark
uniform differential item functioning~~psychological and educational measurement concepts~group response probability differs consistently across ability range;trait by group interaction is not needed for difference~function=classify constant directional item bias pattern
nonuniform differential item functioning~~psychological and educational measurement concepts~group effect on response changes with ability level;item behavior requires group by trait interaction~function=classify trait dependent item performance difference
configural measurement invariance~~psychological and educational measurement concepts~same factor pattern of item relationships holds across groups;parameters may vary despite comparable structure~function=establish basic common construct configuration
metric measurement invariance~~psychological and educational measurement concepts~factor loadings are constrained equal across groups;relationships involving latent construct become more comparable~function=assess equivalence of measurement units
scalar measurement invariance~~psychological and educational measurement concepts~intercepts or thresholds also align across groups under relevant model;latent mean comparisons become interpretable~function=assess common measurement origin
test information function~~psychological and educational measurement concepts~item information is summed across assessed trait levels;precision varies by ability rather than constant reliability~function=identify score precision across latent continuum
"""),entity_rows("""

"""))
infer=G.infer
