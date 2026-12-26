# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: african arabic literature."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_african_arabic_literature",concept_rows("""

"""),entity_rows("""
Wizard of the Crow~~creator=Ngugi wa Thiongo;genre=novel
Nervous Conditions~~creator=Tsitsi Dangarembga;genre=novel
This Mournable Body~~creator=Tsitsi Dangarembga;genre=novel
Two Thousand Seasons~~creator=Ayi Kwei Armah;genre=novel
The Joys of Motherhood~~creator=Buchi Emecheta;genre=novel
Second Class Citizen~~creator=Buchi Emecheta;genre=novel
The Bride Price~~creator=Buchi Emecheta;genre=novel
The Palm Wine Drinkard~~creator=Amos Tutuola;genre=novel
My Life in the Bush of Ghosts~~creator=Amos Tutuola;genre=novel
Maps (Nuruddin Farah novel)~~creator=Nuruddin Farah;genre=novel
Gifts (Nuruddin Farah novel)~~creator=Nuruddin Farah;genre=novel
Secrets (Nuruddin Farah novel)~~creator=Nuruddin Farah;genre=novel
Woman at Point Zero~~creator=Nawal El Saadawi;genre=novel
The Day the Leader Was Killed~~creator=Naguib Mahfouz;genre=novel
Miramar (Mahfouz novel)~~creator=Naguib Mahfouz;genre=novel
Men in the Sun~~creator=Ghassan Kanafani;genre=novella
Returning to Haifa~~creator=Ghassan Kanafani;genre=novella
The Yacoubian Building~~creator=Alaa Al Aswany;genre=novel
The Bamboo Stalk~~creator=Saud Alsanousi;genre=novel
The Museum of Innocence~~creator=Orhan Pamuk;genre=novel
Snow (Pamuk novel)~~creator=Orhan Pamuk;genre=novel
The Black Book (Pamuk novel)~~creator=Orhan Pamuk;genre=novel
"""))
infer=G.infer
