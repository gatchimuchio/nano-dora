# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy logic language."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_philosophy_logic_language",concept_rows("""
type token distinction~~philosophy and reasoning concepts~general repeatable pattern differs from individual occurrence;multiple inscriptions can instantiate same type~function=separate abstract form from particular instance
analytic synthetic distinction~~philosophy and reasoning concepts~truth based on meanings contrasts with truth requiring world facts;classification concerns justification of proposition~function=distinguish semantic and empirical truth grounds
a priori justification~~philosophy and reasoning concepts~justification does not require specific sensory evidence;reasoning supports proposition independently of particular experience~function=describe experience-independent justification
a posteriori justification~~philosophy and reasoning concepts~knowledge depends on empirical observation;experience supplies warrant for proposition~function=describe experience-dependent justification
nonrigid designator~~philosophy and reasoning concepts~designation varies with contingent circumstances;different objects satisfy description across worlds~function=describe description-dependent world reference
reference fixing description~~philosophy and reasoning concepts~description initially identifies intended entity;later reference can remain despite changed properties~function=distinguish reference introduction from continued use
possible world semantics~~philosophy and reasoning concepts~truth is evaluated relative to possible worlds;necessity and possibility quantify across accessible worlds~function=interpret modal statements
accessibility relation modality~~philosophy and reasoning concepts~relation links worlds for modal evaluation;different relation properties yield different modal logics~function=model relevant modal alternatives
counterpart theory~~philosophy and reasoning concepts~possibility is analyzed via resembling entities in other worlds;cross-world identity is replaced by counterpart relation~function=interpret de re modality without literal cross-world identity
internalism about content~~philosophy and reasoning concepts~content determination emphasizes subject-internal conditions;environmental variation alone need not alter content~function=describe internal determination of meaning
inferentialism semantics~~philosophy and reasoning concepts~meaning is understood through rules of inference;conceptual content depends on warranted inferential relations~function=interpret meaning via inferential role
"""),entity_rows("""

"""))
infer=G.infer
