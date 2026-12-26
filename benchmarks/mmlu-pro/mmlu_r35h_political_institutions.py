# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: political institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_political_institutions",concept_rows("""
constructive vote of no confidence~~Comparative politics~legislative withdrawal of support;simultaneous selection of successor~function=replace a government while preserving executive continuity
caretaker government~~Comparative politics~temporary executive;limited decision-making convention~function=maintain continuity until a new government takes office
coalition agreement~~Comparative politics~negotiated program;multiple governing parties~function=coordinate policy priorities among governing partners
asymmetric federalism~~Comparative politics~different regional autonomy arrangements;shared federal structure~function=accommodate unequal constitutional powers among units
bicameral incongruence~~Comparative politics~different selection bases;distinct legislative chamber compositions~function=represent diverse constituencies across chambers
pocket veto~~Comparative politics~executive inaction;legislature adjourns before return~function=prevent enactment in constitutional systems permitting such veto
mixed-member proportional system~~Comparative politics~district representatives;compensatory party-list seats~function=combine local representation with overall proportionality
"""),entity_rows("""

"""))
infer=G.infer
