# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: founding charters declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_founding_charters_declarations",concept_rows("""

"""),entity_rows("""
Declaration of Rights of Man and of the Citizen 1789~~year=1789;location=France
Constitution of 1791 (France)~~year=1791;location=France
Constitution of Year III France~~year=1795;location=France
Charter of 1814 France~~year=1814;location=France
Constitution of 1848 France~~year=1848;location=France
Constitution of the Fourth French Republic~~year=1946;location=France
Constitution of Cadiz~~year=1812;location=Spain
Spanish Constitution of 1978~~year=1978;location=Spain
Portuguese Constitution of 1976~~year=1976;location=Portugal
Belgian Constitution of 1831~~year=1831;location=Belgium
Paulskirche Constitution~~year=1849;location=Germany
Constitution of Japan 1946~~year=1946;location=Japan
Constitution of India 1949~~year=1949;location=India
Constitution of the Republic of South Africa 1996~~year=1996;location=South Africa
Constitution of Kenya 2010~~year=2010;location=Kenya
Constitution of Brazil 1988~~year=1988;location=Brazil
Constitution of Mexico 1917~~year=1917;location=Mexico
Constitution of Argentina 1853~~year=1853;location=Argentina
"""))
infer=G.infer
