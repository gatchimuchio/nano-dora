# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: health behavior psychology."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_health_behavior_psychology",concept_rows("""
action planning behavior~~health behavior and wellbeing psychology concepts~person specifies when where and how intended action will occur;general goal is converted to concrete execution plan~function=operationalize behavioral intention
coping planning behavior~~health behavior and wellbeing psychology concepts~anticipated barriers are paired with alternative responses;plan specifies how to continue despite obstacle~function=support persistence when disruptions occur
self monitoring behavior~~health behavior and wellbeing psychology concepts~individual systematically tracks own relevant actions or states;recorded information enables feedback and adjustment~function=increase awareness of behavior patterns
behavioral automaticity~~health behavior and wellbeing psychology concepts~repeated response becomes triggered by contextual cue with little deliberation;habit strength differs from mere frequency~function=explain automatic initiation of learned action
environmental restructuring behavior~~health behavior and wellbeing psychology concepts~physical or social surroundings are altered to support desired action;changes reduce barriers or increase helpful cues~function=support conditions conducive to behavior
response efficacy perception~~health behavior and wellbeing psychology concepts~person believes recommended action can reduce relevant threat;belief concerns effectiveness of action rather than personal ability~function=distinguish outcome expectation from confidence
perceived severity health beliefs~~health behavior and wellbeing psychology concepts~person evaluates seriousness of possible condition or consequence;assessment influences perceived threat~function=characterize belief about harm magnitude
perceived susceptibility health beliefs~~health behavior and wellbeing psychology concepts~person evaluates personal likelihood of condition;assessment differs from condition seriousness~function=characterize belief about personal risk
perceived barrier behavior~~health behavior and wellbeing psychology concepts~person identifies cost difficulty or obstacle to recommended behavior;expected impediment reduces behavior likelihood~function=measure subjective obstacles
cue to action health belief~~health behavior and wellbeing psychology concepts~internal or external trigger prompts consideration or initiation of health behavior;threat belief alone need not trigger action~function=describe proximal behavioral prompt
decisional balance behavior change~~health behavior and wellbeing psychology concepts~perceived advantages and disadvantages of changing are compared;relative evaluation can shift across motivation stages~function=analyze readiness related tradeoffs
psychological flexibility~~health behavior and wellbeing psychology concepts~person adapts action to changing circumstances while remaining guided by values;internal experience need not dictate avoidance or rigid response~function=describe context responsive valued behavior
intolerance of uncertainty~~health behavior and wellbeing psychology concepts~individual reacts negatively to unknown possible outcomes;uncertainty itself contributes to distress independently of outcome valence~function=characterize cognitive emotional response to ambiguity
"""),entity_rows("""

"""))
infer=G.infer
