# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: sociological network power."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_sociological_network_power",concept_rows("""
structural equivalence network~~sociological power and network concepts~actors exhibit similar tie patterns to same other actors;direct connection to one another is unnecessary~function=identify comparable network positions
regular equivalence network~~sociological power and network concepts~actors occupy analogous role relations to structurally similar others;identical specific neighbors are unnecessary~function=classify relational roles
multiplex tie network~~sociological power and network concepts~same two actors are connected through multiple relation types;friendship work or kinship may overlap in one relation pair~function=analyze overlapping social connections
bridge tie network~~sociological power and network concepts~edge connects otherwise separate network regions;removing bridge can fragment or reduce connectivity~function=identify connector between social clusters
brokerage role network~~sociological power and network concepts~actor mediates exchange or information between others;position across gaps creates coordination or gatekeeping opportunities~function=analyze intermediary network advantage
closure network mechanism~~sociological power and network concepts~dense interconnected neighborhood supports monitoring and shared norms;partners can coordinate sanctions through mutual contacts~function=explain trust and enforcement through embedded ties
network constraint measure~~sociological power and network concepts~ego contacts are redundant and concentrated;high interconnection reduces opportunities to bridge independent information~function=evaluate limitation of brokerage
homophily network pattern~~sociological power and network concepts~similar actors are more likely to form ties;observed similarity can arise from selection or shared contexts~function=describe assortative social association
preferential attachment mechanism~~sociological power and network concepts~new network links are more likely attached to already well connected nodes;cumulative advantage changes degree distribution~function=model self reinforcing network growth
degree assortativity network~~sociological power and network concepts~edges preferentially join nodes of similar degree;positive association differs from community homophily by attributes~function=characterize degree mixing pattern
strong tie redundancy~~sociological power and network concepts~frequent close contacts share overlapping information sources;additional contacts may provide less novel information~function=explain information redundancy among dense relationships
complex contagion network~~sociological power and network concepts~adoption requires reinforcement from multiple connected sources;single exposure is less likely to trigger action~function=model socially reinforced diffusion
critical mass collective action~~sociological power and network concepts~initial sufficient participation creates conditions for self sustaining collective activity;below required level activity may fail to persist~function=identify coordination threshold
social capital bonding~~sociological power and network concepts~close homogeneous ties provide internal solidarity and support;benefits are concentrated within group~function=describe cohesive network resources
social capital bridging~~sociological power and network concepts~connections span distinct social groups;access expands to heterogeneous information or opportunity~function=describe cross group network resources
"""),entity_rows("""

"""))
infer=G.infer
