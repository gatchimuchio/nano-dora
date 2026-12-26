# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: psychological attention control."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_psychological_attention_control",concept_rows("""
attentional control setting~~cognitive attention mechanisms~task establishes target relevant features;matching stimuli receive prioritized processing~function=guide selective attention according to goal
contingent attentional capture~~cognitive attention mechanisms~distractor captures attention when matching current target setting;capture depends on selected goal~function=explain selective involuntary orientation
attentional blink recovery~~cognitive attention mechanisms~second stream target detection impaired after first target;accuracy recovers with increasing interval~function=characterize temporal clearance of attention bottleneck
spatial cueing validity~~cognitive attention mechanisms~cue predicts probable target location with defined reliability;valid cue generally facilitates response~function=measure expectation guided spatial attention
visual marking~~cognitive attention mechanisms~previously inspected items are deprioritized when new items appear;selection favors newly introduced objects~function=suppress old distractors during search
preview benefit~~cognitive attention mechanisms~earlier displayed distractors interfere less with later display target;preview restricts search to new items~function=measure temporal segregation efficiency
object based attention~~cognitive attention mechanisms~selection spreads among features of same perceived object;within object changes processed more efficiently~function=explain structural grouping effects on selection
feature based attention~~cognitive attention mechanisms~selected visual feature enhanced across spatial positions;prioritization operates beyond attended location~function=guide selection by attribute
attentional zoom lens~~cognitive attention mechanisms~spatial attention narrows or widens with demand;broader focus trades resolution for coverage~function=model flexible attentional field
dilution effect in selective attention~~cognitive attention mechanisms~extra neutral distractors reduce competing distractor interference;competition among representations contributes~function=explain reduced interference with additional stimuli
divided attention cost~~cognitive attention mechanisms~performance declines when demanding tasks overlap;shared resources or coordination limits contribute~function=measure multitask interference
task set inertia~~cognitive attention mechanisms~previous processing configuration persists after switch;residual interference slows new task~function=explain part of switch cost
"""),entity_rows("""

"""))
infer=G.infer
