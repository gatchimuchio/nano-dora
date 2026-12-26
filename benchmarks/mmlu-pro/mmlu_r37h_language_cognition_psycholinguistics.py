# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: language cognition psycholinguistics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_language_cognition_psycholinguistics",concept_rows("""
lexical decision task~~psycholinguistic processing mechanisms~participant judges whether a sequence is word or nonword;speed and accuracy index lexical access~function=measure word recognition
masked priming paradigm~~psycholinguistic processing mechanisms~prime presented briefly near visual mask;limited awareness helps separate rapid activation from strategy~function=study early processing influences
word frequency effect~~psycholinguistic processing mechanisms~common words often recognized faster than rare words;access reflects language exposure~function=explain familiarity related recognition speed
word superiority effect~~psycholinguistic processing mechanisms~letter identification better in meaningful word than isolated context;lexical information supports letter recognition~function=explain word letter interaction
neighborhood density effect~~psycholinguistic processing mechanisms~word recognition depends on number of similar lexical entries;competition or facilitation changes processing~function=analyze similarity structure of lexicon
garden path reanalysis~~psycholinguistic processing mechanisms~initial syntactic interpretation conflicts with later input;reader restructures representation~function=study incremental parsing
syntactic priming~~psycholinguistic processing mechanisms~recent grammatical construction increases later similar construction use;effect persists across lexical changes~function=measure abstract syntactic representation
lexical boost~~psycholinguistic processing mechanisms~syntactic priming stronger when specific lexical item repeats;word specific construction links contribute~function=distinguish lexical and structural priming
cohort model of spoken word recognition~~psycholinguistic processing mechanisms~early acoustic input activates candidates sharing onset;later input eliminates incompatible candidates~function=model incremental auditory access
uniqueness point~~psycholinguistic processing mechanisms~spoken word position differentiates lexical candidates;identification can precede physical offset~function=locate lexical disambiguation
gating paradigm~~psycholinguistic processing mechanisms~listeners hear progressively longer speech segments;recognition responses reveal information demand~function=track emergence of spoken word identity
visual world paradigm~~psycholinguistic processing mechanisms~eye movements to objects measured during language processing;gaze reveals interpretation timing~function=study real time reference resolution
articulatory suppression~~psycholinguistic processing mechanisms~irrelevant repeating speech disrupts subvocal rehearsal;verbal memory can decline~function=isolate role of rehearsal
"""),entity_rows("""

"""))
infer=G.infer
