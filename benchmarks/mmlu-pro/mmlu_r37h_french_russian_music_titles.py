# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: french russian music titles."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_french_russian_music_titles",concept_rows("""

"""),entity_rows("""
Le prophete (Meyerbeer opera)~~creator=Giacomo Meyerbeer;genre=opera
Dinorah~~creator=Giacomo Meyerbeer;genre=opera
Benvenuto Cellini (Berlioz opera)~~creator=Hector Berlioz;genre=opera
Beatrice et Benedict~~creator=Hector Berlioz;genre=opera
Romeo et Juliette (Berlioz)~~creator=Hector Berlioz;genre=dramatic symphony
L'enfance du Christ~~creator=Hector Berlioz;genre=oratorio
The Queen of Spades (Tchaikovsky opera)~~creator=Pyotr Ilyich Tchaikovsky;genre=opera
Mazeppa (Tchaikovsky opera)~~creator=Pyotr Ilyich Tchaikovsky;genre=opera
Oprichnik (Tchaikovsky opera)~~creator=Pyotr Ilyich Tchaikovsky;genre=opera
The Maid of Orleans (Tchaikovsky opera)~~creator=Pyotr Ilyich Tchaikovsky;genre=opera
Sadko (Rimsky-Korsakov opera)~~creator=Nikolai Rimsky-Korsakov;genre=opera
The Snow Maiden (Rimsky-Korsakov opera)~~creator=Nikolai Rimsky-Korsakov;genre=opera
The Tsar's Bride~~creator=Nikolai Rimsky-Korsakov;genre=opera
"""))
infer=G.infer
