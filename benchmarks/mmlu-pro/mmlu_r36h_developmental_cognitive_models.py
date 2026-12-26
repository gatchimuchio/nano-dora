# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: developmental cognitive models."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_developmental_cognitive_models",concept_rows("""
joint attention triadic~~cognitive developmental psychology concepts~child and social partner orient toward shared external object;each can coordinate attention with other toward referent~function=support early social communication
deferred imitation~~cognitive developmental psychology concepts~observed action is reproduced after model no longer present;delay implies representation of prior action~function=measure retention of observed behavior
habituation novelty preference~~cognitive developmental psychology concepts~looking duration decreases during repeated exposure;new stimulus restores interest when discrimination occurs~function=study infant perception and memory
violation of expectation paradigm~~cognitive developmental psychology concepts~infant looking time compares expected and anomalous event;longer attention may indicate violated learned expectation~function=investigate early event representation
object permanence search~~cognitive developmental psychology concepts~infant seeks object hidden from view;behavior indicates representation of continuing existence beyond perception~function=assess object continuity understanding
infant perseverative search error~A-not-B error~cognitive developmental psychology concepts~infant repeatedly retrieves object at old hiding location despite seeing new hiding location;prior response history competes with updated location~function=study developing memory and inhibitory control
scale error development~~cognitive developmental psychology concepts~young child attempts full size action on miniature object;object recognition and action scaling are imperfectly coordinated~function=investigate perception action development
fast mapping lexical~~cognitive developmental psychology concepts~child acquires preliminary word referent link after limited exposure;initial mapping may be incomplete and later refined~function=support rapid vocabulary acquisition
mutual exclusivity word learning~~cognitive developmental psychology concepts~child tends to assign unfamiliar label to previously unnamed object;known object label guides exclusion of alternative referent~function=infer new word reference
whole object assumption~~cognitive developmental psychology concepts~novel noun is initially interpreted as referring to entire object;part or material interpretation is comparatively disfavored~function=constrain early referent search
shape bias word learning~~cognitive developmental psychology concepts~children generalize learned names by object shape in suitable contexts;material color or texture may receive less weight~function=organize count noun generalization
overregularization language~~cognitive developmental psychology concepts~child applies productive grammatical rule to irregular form;nonstandard form reveals rule generalization rather than simple imitation~function=infer productive language learning
semantic bootstrapping~~cognitive developmental psychology concepts~child uses conceptual roles to infer syntactic category;meaning assists grammatical acquisition~function=connect event representation with syntax learning
syntactic bootstrapping~~cognitive developmental psychology concepts~child uses grammatical frame to infer unfamiliar word meaning;sentence structure constrains candidate interpretations~function=support vocabulary learning from grammar
theory of mind second order~~cognitive developmental psychology concepts~person represents one agent belief about another agent belief;recursive perspective structure exceeds first order belief~function=assess nested mental state attribution
"""),entity_rows("""

"""))
infer=G.infer
