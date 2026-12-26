# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: music techniques."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_music_techniques",concept_rows("""
ostinato~~Musical forms and concepts~persistently repeated musical figure;continuing surrounding variation~function=provide repetitive structural foundation
ground bass~~Musical forms and concepts~recurring bass pattern;variations above it~function=organize melodic or harmonic variation
chaconne~~Musical forms and concepts~recurrent harmonic framework;variation over repetitions~function=organize expressive elaboration of repeating harmony
sequence musical~~Musical forms and concepts~repeated motive at different pitch levels;pattern retained across transpositions~function=extend melodic or harmonic development
canon musical~~Musical forms and concepts~strict imitation between voices;specified temporal interval~function=generate contrapuntal texture through derived entries
fugue~~Musical forms and concepts~imitative subject entries;contrapuntal development~function=organize polyphony around a returning subject
augmentation musical~~Musical forms and concepts~lengthened note values;preserved relative melodic identity~function=transform a theme by proportional rhythmic expansion
diminution musical~~Musical forms and concepts~shortened note values;preserved thematic relation~function=transform material by rhythmic compression
countermelody~~Musical forms and concepts~independent secondary melody;simultaneous principal melody~function=provide complementary melodic interest
pedal point~~Musical forms and concepts~sustained or repeated pitch;changing upper harmonies~function=anchor tonal motion against stable pitch
Neapolitan chord~~Musical forms and concepts~major triad on lowered second degree;predominant function in common-practice harmony~function=prepare dominant harmony by chromatic predominant
secondary dominant~~Musical forms and concepts~temporary dominant harmony;diatonic target other than tonic~function=tonicize another chord briefly
deceptive cadence~~Musical forms and concepts~dominant followed by unexpected chord;anticipated tonic resolution diverted~function=delay expected cadential closure
picardy third~~Musical forms and concepts~major tonic final chord;preceding minor-key context~function=close minor-key piece with major tonic
"""),entity_rows("""

"""))
infer=G.infer
