# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: learning behavior processes."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_learning_behavior_processes",concept_rows("""
differential reinforcement of alternative behavior~~behavioral learning processes~reinforcement follows specified replacement response;target response receives different consequence arrangement~function=increase adaptive alternative
noncontingent reinforcement~~behavioral learning processes~reinforcer delivered on time schedule independent of target response;arrangement changes relation between response and reward~function=reduce motivation through scheduled access
motivating operation~~behavioral learning processes~environment changes effectiveness of consequence;also changes likelihood of associated behavior~function=describe momentary motivation
establishing operation~~behavioral learning processes~condition increases reinforcing value of consequence;related behavior becomes more likely~function=identify increased reinforcement value
abolishing operation~~behavioral learning processes~condition decreases reinforcing value of consequence;related behavior becomes less likely~function=identify decreased reinforcement value
stimulus overselectivity~~behavioral learning processes~response controlled by narrow subset of stimulus features;other dimensions receive insufficient control~function=explain restricted cue use
prompt dependency~~behavioral learning processes~correct response occurs chiefly with supplementary help;natural cue fails to establish independent control~function=identify excessive assistance reliance
least to most prompting~~behavioral learning processes~initial opportunity uses minimal assistance;support increases after unsuccessful response~function=organize graduated assistance
most to least prompting~~behavioral learning processes~strong assistance introduced first;support fades as correct performance develops~function=organize error reducing assistance
time delay prompting~~behavioral learning processes~interval from natural cue to prompt manipulated;independent response opportunity occurs before help~function=transfer control to natural cue
forward chaining~~behavioral learning processes~first sequence step taught before subsequent steps;mastered steps accumulate naturally~function=teach multistep activity from start
backward chaining~~behavioral learning processes~last sequence step taught first with earlier assistance;progressively earlier steps become independent~function=teach with immediate terminal consequence
generalization gradient~~behavioral learning processes~response strength varies by resemblance to trained stimulus;gradient width indicates cue discrimination~function=measure transfer across stimuli
"""),entity_rows("""

"""))
infer=G.infer
