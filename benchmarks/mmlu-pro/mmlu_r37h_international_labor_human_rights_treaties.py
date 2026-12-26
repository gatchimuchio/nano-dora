# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: international labor human rights treaties."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_international_labor_human_rights_treaties",concept_rows("""

"""),entity_rows("""
Convention on the Rights of Persons with Disabilities~~year=2006;domain=human rights law
International Convention on Protection of Rights of All Migrant Workers and Members of Their Families~~year=1990;domain=human rights law
ILO Forced Labour Convention 1930~~year=1930;domain=international labor law
ILO Freedom of Association and Protection of the Right to Organise Convention 1948~~year=1948;domain=international labor law
ILO Right to Organise and Collective Bargaining Convention 1949~~year=1949;domain=international labor law
ILO Equal Remuneration Convention 1951~~year=1951;domain=international labor law
ILO Abolition of Forced Labour Convention 1957~~year=1957;domain=international labor law
ILO Discrimination Employment and Occupation Convention 1958~~year=1958;domain=international labor law
ILO Minimum Age Convention 1973~~year=1973;domain=international labor law
ILO Worst Forms of Child Labour Convention 1999~~year=1999;domain=international labor law
ILO Domestic Workers Convention 2011~~year=2011;domain=international labor law
"""))
infer=G.infer
