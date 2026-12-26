# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: cognitive attention."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_cognitive_attention",concept_rows("""
repetition blindness~~cognitive psychology of attention~same item appears twice in rapid sequence;second occurrence may be missed despite recognition~function=explain difficulty individuating repeated tokens
priming of pop out~~cognitive psychology of attention~dominant target feature repeats across search trials;selection becomes faster without deliberate cuing~function=describe implicit search facilitation
guided search model~~cognitive psychology of attention~bottom-up salience and top-down goals prioritize locations;candidate locations are selected for inspection~function=describe allocation of visual search
contingent capture~~cognitive psychology of attention~distractor shares current attentional control setting;irrelevant location receives priority from matching feature~function=describe goal-dependent distraction
attentional disengagement~~cognitive psychology of attention~focus must be released from current stimulus;delayed release interferes with shifting attention~function=describe transition from existing focus
negative priming~~cognitive psychology of attention~previously ignored item becomes target;response is delayed relative to neutral item~function=describe persistence of prior suppression
positive priming~~cognitive psychology of attention~prior stimulus facilitates subsequent processing;related or repeated target response accelerates~function=describe preparatory influence of earlier exposure
global precedence~~cognitive psychology of attention~overall diagram shape is processed readily;local details can receive lower initial priority~function=describe priority of whole pattern perception
central bottleneck theory~~cognitive psychology of attention~two tasks require overlapping response selection;second selection waits for shared central process~function=explain dual task interference
psychological refractory period~~cognitive psychology of attention~two speeded tasks occur close together;response latency of second task increases~function=measure temporal overlap cost
"""),entity_rows("""

"""))
infer=G.infer
