# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: international conventions history."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_international_conventions_history",concept_rows("""

"""),entity_rows("""
Geneva Protocol (1925)~~year=1925;domain=international agreement
Kellogg Briand Pact~~year=1928;domain=international agreement
Montevideo Convention~~year=1933;domain=international agreement
Convention on International Civil Aviation~~year=1944;domain=international agreement
Convention on the Prevention and Punishment of the Crime of Genocide~~year=1948;domain=international agreement
Statute of the Council of Europe~~year=1949;domain=international agreement
Protocol Relating to the Status of Refugees~~year=1967;domain=international agreement
Convention on the Political Rights of Women~~year=1952;domain=international agreement
Hague Convention for the Protection of Cultural Property in the Event of Armed Conflict~~year=1954;domain=international agreement
Vienna Convention on Consular Relations~~year=1963;domain=international agreement
International Convention on the Elimination of All Forms of Racial Discrimination~~year=1965;domain=international agreement
Ramsar Convention~~year=1971;domain=international agreement
Biological Weapons Convention~~year=1972;domain=international agreement
World Heritage Convention~~year=1972;domain=international agreement
Convention on International Trade in Endangered Species~~year=1973;domain=international agreement
Convention on the Elimination of All Forms of Discrimination against Women~~year=1979;domain=international agreement
Convention against Torture~~year=1984;domain=international agreement
Basel Convention~~year=1989;domain=international agreement
Convention on Biological Diversity~~year=1992;domain=international agreement
Rome Statute of the International Criminal Court~~year=1998;domain=international agreement
"""))
infer=G.infer
