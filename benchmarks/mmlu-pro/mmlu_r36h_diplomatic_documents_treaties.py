# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: diplomatic documents treaties."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_diplomatic_documents_treaties",concept_rows("""

"""),entity_rows("""
Treaty of Cateau Cambresis~~year=1559;domain=international treaty
Treaty of Nonsuch~~year=1585;domain=international treaty
Treaty of Vervins~~year=1598;domain=international treaty
Treaty of London (1604)~~year=1604;domain=international treaty
Peace of Stolbovo~~year=1617;domain=international treaty
Treaty of Deulino~~year=1618;domain=international treaty
Treaty of the Pyrenees~~year=1659;domain=international treaty
Treaty of Kardis~~year=1661;domain=international treaty
Treaty of Breda (1667)~~year=1667;domain=international treaty
Treaty of Aix la Chapelle (1668)~~year=1668;domain=international treaty
Treaty of Ryswick~~year=1697;domain=international treaty
Treaty of Rastatt~~year=1714;domain=international treaty
Treaty of Belgrade~~year=1739;domain=international treaty
Treaty of Kucuk Kaynarca~~year=1774;domain=international treaty
Treaty of Jassy~~year=1792;domain=international treaty
Treaty of Luneville~~year=1801;domain=international treaty
Treaty of Pressburg (1805)~~year=1805;domain=international treaty
Treaty of Schonbrunn (1809)~~year=1809;domain=international treaty
Treaty of Bucharest (1812)~~year=1812;domain=international treaty
Treaty of Adrianople (1829)~~year=1829;domain=international treaty
"""))
infer=G.infer
