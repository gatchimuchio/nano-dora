# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: accounting disclosure consolidation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_accounting_disclosure_consolidation",concept_rows("""
noncontrolling interest~~financial accounting and presentation concepts~portion of subsidiary equity is not attributable to parent;consolidated statements show outside ownership separately~function=represent external ownership within controlled group
elimination of intercompany balances~~financial accounting and presentation concepts~reciprocal receivable and payable within consolidation group are removed;group presentation includes only claims against external parties~function=avoid double counting internal financial positions
unrealized intercompany inventory profit~~financial accounting and presentation concepts~group entity transfers goods at markup still held inside group;consolidation eliminates markup until external realization~function=report inventory and profit from consolidated perspective
equity method investment~~financial accounting and presentation concepts~investor recognizes share of investee profit or loss;distributions generally reduce carrying investment amount~function=account for significant influence without full consolidation
associate accounting~~financial accounting and presentation concepts~investment gives significant influence without control;equity method generally applies under relevant reporting framework~function=distinguish influence from subsidiary control
joint venture accounting~~financial accounting and presentation concepts~parties with joint control have rights to net assets arrangement;equity method generally applies under international framework~function=represent shared control over net investment
joint operation accounting~~financial accounting and presentation concepts~parties have rights to assets and obligations for liabilities;each recognizes its share of relevant items~function=account for shared activities directly
purchase price allocation~~financial accounting and presentation concepts~acquisition consideration is assigned to identifiable assets and liabilities at relevant measurement basis;residual can form goodwill~function=account for acquired business resources
bargain purchase gain~~financial accounting and presentation concepts~acquisition consideration is below fair value of identifiable net assets after reassessment;difference may be recognized as gain under acquisition method~function=represent purchase below assessed net asset value
measurement period adjustment~~financial accounting and presentation concepts~provisional acquisition amounts are revised using qualifying information about acquisition date conditions;adjustment is limited to prescribed measurement period~function=complete initial acquisition accounting
foreign currency translation adjustment~~financial accounting and presentation concepts~foreign operation statements are converted from functional to presentation currency;translation differences can accumulate in other comprehensive income~function=present foreign operation in group reporting currency
functional currency determination~~financial accounting and presentation concepts~currency of primary economic environment is identified;sales price cost and financing influences aid judgment~function=determine accounting currency basis
monetary item foreign exchange~~financial accounting and presentation concepts~asset or liability involves fixed or determinable currency units;exchange rate changes alter domestic carrying amount~function=identify items subject to remeasurement
cash flow hedge reserve~~financial accounting and presentation concepts~effective change in qualifying hedge instrument is accumulated in other comprehensive income;amount is later reclassified or basis adjusted as prescribed~function=match timing of hedged variable cash flow effects
fair value hedge accounting~~financial accounting and presentation concepts~qualifying derivative and hedged item value changes attributable to designated risk are recognized;offsetting changes are generally presented in profit or loss~function=represent offsetting fair value risk
segment reporting management approach~~financial accounting and presentation concepts~reportable units reflect information reviewed by chief operating decision maker;internal performance measures inform segment disclosures~function=describe operating segments as managed
"""),entity_rows("""

"""))
infer=G.infer
