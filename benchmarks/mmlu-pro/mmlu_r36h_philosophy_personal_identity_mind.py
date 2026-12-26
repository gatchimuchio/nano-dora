# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy personal identity mind."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_philosophy_personal_identity_mind",concept_rows("""
animalism personal identity~~philosophy of mind and identity concepts~human person is fundamentally biological animal;continued existence follows organism identity rather than memory alone~function=explain persistence through biological continuity
psychological connectedness~~philosophy of mind and identity concepts~direct links such as memories intentions and beliefs bind mental states across times;strength can vary without requiring chain model~function=characterize degree of immediate psychological relation
branching identity problem~~philosophy of mind and identity concepts~psychological pattern is copied into multiple distinct continuers;numerical identity cannot straightforwardly hold between original and both successors~function=test continuity based identity criteria
unity of consciousness problem~~philosophy of mind and identity concepts~diverse simultaneous experiences are presented as belonging to unified subject;issue concerns binding experience rather than mere information colocation~function=investigate structure of conscious experience
phenomenal character~~philosophy of mind and identity concepts~experience has qualitative what it is like aspect;description concerns appearance to experiencing subject~function=characterize subjective aspect of mental state
intentional inexistence~~philosophy of mind and identity concepts~mental act can be directed toward object that does not exist;target of thought is distinct from existing external object~function=explain aboutness without ontological commitment
representationalism consciousness~~philosophy of mind and identity concepts~phenomenal character is explained in terms of representational content;experience quality depends on represented properties under theory~function=relate consciousness to representation
higher order thought theory~~philosophy of mind and identity concepts~mental state is conscious in virtue of suitable higher order representation of that state;first order state can exist without conscious awareness~function=explain access to first order mental states
higher order perception theory~~philosophy of mind and identity concepts~inner sense represents first order mental occurrences;conscious awareness arises through perceptual type monitoring under theory~function=describe higher order monitoring account
dispositional higher order theory~~philosophy of mind and identity concepts~state qualifies as conscious through availability for suitable higher order thought;actual monitoring event need not occur at every moment~function=explain consciousness via representational disposition
causal exclusion problem~~philosophy of mind and identity concepts~physical event appears to have sufficient physical cause;distinct mental cause threatens systematic causal overdetermination under assumptions~function=examine mental causal efficacy
type identity theory mind~~philosophy of mind and identity concepts~mental state types are identified with neural or physical state types;identity is stronger than mere correlation~function=describe reductive account of mental kinds
token identity theory mind~~philosophy of mind and identity concepts~each particular mental event is identical with particular physical event;different tokens of same psychological type need not share physical type~function=describe weaker event identity physicalism
multiple realization argument~~philosophy of mind and identity concepts~same mental function can be instantiated by distinct physical substrates;functional type does not necessarily map to single neural type~function=challenge strict psychophysical type identity
"""),entity_rows("""

"""))
infer=G.infer
