# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: trade environment conventions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_trade_environment_conventions",concept_rows("""

"""),entity_rows("""
Marrakesh Agreement Establishing the World Trade Organization~~year=1994;domain=international trade law
General Agreement on Tariffs and Trade 1947~~year=1947;domain=international trade law
Treaty of Chaguaramas~~year=1973;domain=regional economic integration
Bangkok Declaration~~year=1967;domain=regional integration
Treaty of Rome Establishing the European Economic Community~~year=1957;domain=regional economic integration
Single European Act~~year=1986;domain=European integration
Convention on Migratory Species~~year=1979;domain=wildlife conservation
Vienna Convention for the Protection of the Ozone Layer~~year=1985;domain=ozone layer protection
Cartagena Protocol on Biosafety~~year=2000;domain=biosafety
Nagoya Protocol~~year=2010;domain=genetic resources
Stockholm Convention on Persistent Organic Pollutants~~year=2001;domain=environmental protection
Minamata Convention~~year=2013;domain=mercury pollution management
"""))
infer=G.infer
