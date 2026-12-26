# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: public domain stage music titles."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_public_domain_stage_music_titles",concept_rows("""

"""),entity_rows("""
Lucio Silla~~creator=Wolfgang Amadeus Mozart;genre=opera
Mitridate re di Ponto~~creator=Wolfgang Amadeus Mozart;genre=opera
La finta giardiniera~~creator=Wolfgang Amadeus Mozart;genre=opera
The Impresario (Mozart opera)~~creator=Wolfgang Amadeus Mozart;genre=opera
Bastien und Bastienne~~creator=Wolfgang Amadeus Mozart;genre=opera
Rinaldo (Handel opera)~~creator=George Frideric Handel;genre=opera
Tamerlano (Handel opera)~~creator=George Frideric Handel;genre=opera
Partenope (Handel opera)~~creator=George Frideric Handel;genre=opera
Orlando (Handel opera)~~creator=George Frideric Handel;genre=opera
Acis and Galatea~~creator=George Frideric Handel;genre=pastoral work
Agrippina (Handel opera)~~creator=George Frideric Handel;genre=opera
Semele (Handel)~~creator=George Frideric Handel;genre=musical drama
Belshazzar (Handel oratorio)~~creator=George Frideric Handel;genre=oratorio
Saul (Handel oratorio)~~creator=George Frideric Handel;genre=oratorio
Samson (Handel oratorio)~~creator=George Frideric Handel;genre=oratorio
Judas Maccabaeus (Handel oratorio)~~creator=George Frideric Handel;genre=oratorio
"""))
infer=G.infer
