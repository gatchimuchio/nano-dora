# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: economic networks exchange."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_economic_networks_exchange",concept_rows("""
input output linkage~~economic networks and exchange mechanisms~one sectors output is an input to another sector;production disturbances propagate through supply use relations~function=analyze intersectoral dependence
domar aggregation weight~~economic networks and exchange mechanisms~sector gross output is scaled by aggregate value added;input intermediate sales can produce weights summing above one~function=aggregate sector productivity changes
gross versus net production~~economic networks and exchange mechanisms~total sector production includes sales to intermediate users;aggregate final value excludes intermediate double counting~function=distinguish output measures
vertical specialization~~economic networks and exchange mechanisms~export production uses imported intermediate inputs;production stages cross national borders~function=measure international fragmentation of production
forward value chain participation~~economic networks and exchange mechanisms~domestic value added enters another economy exports;upstream contribution is sold through foreign production~function=describe upstream global production participation
backward value chain participation~~economic networks and exchange mechanisms~foreign value added is embodied in domestic exports;imported inputs support domestic export production~function=describe downstream global production participation
trade in tasks~~economic networks and exchange mechanisms~production activities can be relocated independently of final product;communication and coordination costs affect task location~function=analyze cross border fragmentation of activities
home market effect~~economic networks and exchange mechanisms~firms locate production disproportionately near larger demand;scale economies and transport costs interact~function=explain market size advantage in industry location
gravity trade equation~~economic networks and exchange mechanisms~bilateral trade increases with economic size;trade costs reduce flow between partners~function=model cross border trade volume
multilateral resistance~~economic networks and exchange mechanisms~trade between two countries depends on relative barriers to all partners;bilateral costs alone cannot explain relative flows~function=correct gravity trade comparison for alternative markets
trade diversion preferential agreement~~economic networks and exchange mechanisms~preferential partner replaces lower cost external supplier;tariff discrimination changes sourcing against true cost ranking~function=analyze inefficient redirection of imports
trade creation preferential agreement~~economic networks and exchange mechanisms~higher cost domestic production is displaced by lower cost partner supply;preferential liberalization reduces real resource cost~function=analyze efficiency gains from new imports
rules of origin~~economic networks and exchange mechanisms~product eligibility for preferential treatment depends on specified origin criteria;processing or value content conditions restrict simple transshipment~function=determine eligibility in preferential trade
tariff escalation~~economic networks and exchange mechanisms~processed products face higher tariffs than primary inputs;effective protection rises with degree of processing~function=describe barrier structure discouraging foreign processing
border adjustment tax~~economic networks and exchange mechanisms~tax treatment depends on destination of consumption;exports are relieved while imports are taxed consistently under destination principle~function=analyze destination based consumption taxation
"""),entity_rows("""

"""))
infer=G.infer
