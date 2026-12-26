# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: international trade finance."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_international_trade_finance",concept_rows("""
tariff rate quota~~international trade and finance~low tariff applies to specified import quantity;higher tariff applies beyond quota threshold~function=administer quantity contingent import protection
gravity model of trade~~international trade and finance~bilateral flows increase with economic size;distance and trade costs reduce predicted flows~function=estimate bilateral trade patterns
strategic trade policy~~international trade and finance~government intervention targets oligopolistic export competition;policy may shift profits between foreign and domestic firms~function=analyze rent shifting under imperfect competition
covered interest parity~~international trade and finance~forward exchange rate offsets cross currency interest differential;hedged investing removes exchange risk under no arbitrage~function=price forward currency relative to interest rates
balance of payments adjustment~~international trade and finance~external transaction imbalance alters reserves financing prices or expenditure;current account and financial flows interact with policy regime~function=analyze external macroeconomic adjustment
"""),entity_rows("""

"""))
infer=G.infer
