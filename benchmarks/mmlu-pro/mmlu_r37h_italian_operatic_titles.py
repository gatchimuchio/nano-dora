# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: italian operatic titles."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_italian_operatic_titles",concept_rows("""

"""),entity_rows("""
I due Foscari~~creator=Giuseppe Verdi;genre=opera
Attila (Verdi opera)~~creator=Giuseppe Verdi;genre=opera
I vespri siciliani~~creator=Giuseppe Verdi;genre=opera
Il pirata~~creator=Vincenzo Bellini;genre=opera
La favorite (Donizetti opera)~~creator=Gaetano Donizetti;genre=opera
Linda di Chamounix~~creator=Gaetano Donizetti;genre=opera
Lucrezia Borgia (Donizetti opera)~~creator=Gaetano Donizetti;genre=opera
"""))
infer=G.infer
