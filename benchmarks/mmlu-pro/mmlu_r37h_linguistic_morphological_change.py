# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: linguistic morphological change."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_linguistic_morphological_change",concept_rows("""
exaptation in linguistic change~~morphology and historical linguistics~existing form with declining original function acquires novel unrelated function;repurposing differs from straightforward extension~function=explain reuse of morphological material
subjectification~~morphology and historical linguistics~expression develops meaning reflecting speaker attitude or perspective;historical change tends toward subjective interpretation~function=explain meaning shift toward speaker viewpoint
intersubjectification~~morphology and historical linguistics~meaning shifts toward attention to addressee attitude or social face;pragmatic concern becomes encoded in expression~function=explain addressee oriented meaning development
analogical leveling~~morphology and historical linguistics~differences among forms within a paradigm become reduced;irregular alternation replaced by more uniform pattern~function=explain paradigm simplification
analogical extension~~morphology and historical linguistics~existing morphological or phonological pattern spreads to additional forms;new forms conform with established model~function=explain expanded domain of linguistic pattern
back formation~~morphology and historical linguistics~new simpler lexical form created by removal of perceived affix;source word interpreted as morphologically complex~function=derive word through reanalysis
rebracketing~~morphology and historical linguistics~boundaries between linguistic units are interpreted differently over time;material may shift between neighboring morphemes~function=explain historical boundary reassignment
folk etymology~~morphology and historical linguistics~unfamiliar word reshaped through association with familiar expressions;form change reflects speaker reinterpretation~function=explain analogical lexical remodeling
hypercorrection~~morphology and historical linguistics~speaker extends perceived prestigious pattern beyond accepted environments;effort to avoid stigmatized usage produces novel form~function=explain sociolinguistically motivated overextension
lexical diffusion~~morphology and historical linguistics~sound change spreads through vocabulary item by item;affected words need not shift simultaneously~function=model gradual lexical spread of innovation
chain shift~~morphology and historical linguistics~coordinated sound changes rearrange phonological contrasts;movement of one category relates to movement of others~function=explain systemic sound change
phonologization~~morphology and historical linguistics~formerly context determined phonetic difference becomes phonological contrast;loss of conditioning environment can contribute~function=explain emergence of phonemic distinction
morphologization~~morphology and historical linguistics~previous phonological alternation becomes tied to grammatical category or morpheme;original phonetic conditioning no longer predicts all instances~function=explain grammatical reinterpretation of alternation
"""),entity_rows("""

"""))
infer=G.infer
