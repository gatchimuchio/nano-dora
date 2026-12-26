# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: british constitutional statutes."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_british_constitutional_statutes",concept_rows("""

"""),entity_rows("""
Parliament Act 1949~~year=1949;location=United Kingdom
Representation of the People Act 1918~~year=1918;location=United Kingdom
Representation of the People Equal Franchise Act 1928~~year=1928;location=United Kingdom
Representation of the People Act 1969~~year=1969;location=United Kingdom
Life Peerages Act 1958~~year=1958;location=United Kingdom
Peerage Act 1963~~year=1963;location=United Kingdom
House of Lords Act 1999~~year=1999;location=United Kingdom
Fixed-term Parliaments Act 2011~~year=2011;location=United Kingdom
Dissolution and Calling of Parliament Act 2022~~year=2022;location=United Kingdom
Constitutional Reform Act 2005~~year=2005;location=United Kingdom
Freedom of Information Act 2000~~year=2000;location=United Kingdom
Scotland Act 1998~~year=1998;location=United Kingdom
Government of Wales Act 1998~~year=1998;location=United Kingdom
Northern Ireland Act 1998~~year=1998;location=United Kingdom
Statute of Westminster 1931~~year=1931;location=United Kingdom
Statute of Anne~~year=1710;location=Great Britain
Reform Act 1832~~year=1832;location=United Kingdom
Second Reform Act 1867~~year=1867;location=United Kingdom
Third Reform Act 1884~~year=1884;location=United Kingdom
Redistribution of Seats Act 1885~~year=1885;location=United Kingdom
"""))
infer=G.infer
