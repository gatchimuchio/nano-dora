# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: language historical variation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_language_historical_variation",concept_rows("""
regular sound correspondence~~historical and sociolinguistic concepts~related languages show systematically matching speech sounds across cognates;pattern extends beyond isolated similar words~function=support comparative reconstruction of ancestry
comparative reconstruction~~historical and sociolinguistic concepts~ancestral linguistic forms are inferred from systematic descendant correspondences;multiple related languages provide evidence~function=reconstruct unattested protolanguage features
analogy leveling~~historical and sociolinguistic concepts~irregular variation within paradigm is reduced toward shared form;sound changes need not be reversed by phonetic rule~function=explain morphological regularization
analogy extension~~historical and sociolinguistic concepts~existing morphological pattern spreads to new lexical item or context;productive structure generalizes beyond earlier domain~function=explain morphological innovation
grammaticalization pathway~~historical and sociolinguistic concepts~lexical expression develops grammatical function over time;semantic bleaching and phonological reduction may accompany change~function=trace emergence of grammatical markers
degrammaticalization~~historical and sociolinguistic concepts~grammatical element gains increased lexical independence in specified historical development;change departs from common grammaticalization cline~function=analyze reverse direction historical development
reanalysis syntactic boundary~~historical and sociolinguistic concepts~speakers assign novel grammatical internal structure to unchanged surface sequence;new interpretation can license later outward change~function=describe structural reinterpretation
lexical diffusion sound change~~historical and sociolinguistic concepts~sound change spreads gradually across individual lexical items;not all eligible words change at same time~function=explain heterogeneous propagation of pronunciation innovation
chain shift phonology~~historical and sociolinguistic concepts~multiple sound changes are organized in linked sequence;contrast relationships may be preserved through displacement~function=describe coordinated phonological restructuring
push chain shift~~historical and sociolinguistic concepts~one phoneme moves toward another phoneme space;second phoneme shifts to maintain distinction under model~function=explain displacement initiated by encroachment
drag chain shift~~historical and sociolinguistic concepts~phoneme departure leaves structural space available;another phoneme moves into vacated region under model~function=explain shift initiated by prior movement
isogloss bundle~~historical and sociolinguistic concepts~multiple linguistic feature boundaries occur near same geographic line;coincidence may mark dialect transition~function=describe spatial clustering of linguistic differences
dialect continuum~~historical and sociolinguistic concepts~neighboring varieties are mutually intelligible across gradual transitions;distant endpoints may be difficult to understand~function=analyze gradual geographic language differentiation
koineization~~historical and sociolinguistic concepts~contact among related varieties produces leveled or mixed common variety;dialect differences may reduce across generations~function=explain development of shared contact variety
hypercorrection sociolinguistics~~historical and sociolinguistic concepts~speaker overapplies perceived prestige rule outside standard context;attempt to avoid stigmatized form creates nonstandard result~function=explain prestige motivated overgeneralization
"""),entity_rows("""

"""))
infer=G.infer
