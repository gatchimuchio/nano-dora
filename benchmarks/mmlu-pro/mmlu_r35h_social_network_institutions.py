# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: social network institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_social_network_institutions",concept_rows("""
weak tie hypothesis~~social network and organizational sociology~acquaintances bridge distant social circles;nonredundant information travels through loose connections~function=explain opportunity access through broad networks
network closure~~social network and organizational sociology~contacts are mutually interconnected;dense ties reinforce trust and norm enforcement~function=describe cohesive relational structure
triadic closure~~social network and organizational sociology~two actors share common neighbor;new tie between them becomes more likely~function=explain tendency toward closed triangles
heterophily~~social network and organizational sociology~ties bridge differing social characteristics;contacts connect dissimilar groups~function=describe cross-category relationships
social contagion~~social network and organizational sociology~behavior or information spreads along interpersonal ties;adoption depends on connected others~function=describe network-mediated diffusion
complex contagion~~social network and organizational sociology~adoption requires reinforcement through multiple contacts;single exposure may be insufficient~function=explain behavior diffusion requiring social confirmation
simple contagion~~social network and organizational sociology~single exposure can transmit state;additional exposure is not prerequisite~function=describe one-contact diffusion mechanism
threshold model collective behavior~~social network and organizational sociology~individual acts after participation reaches personal threshold;different thresholds produce cascade dynamics~function=explain nonlinear collective participation
network centralization~~social network and organizational sociology~ties concentrate around a small number of actors;graph structure indicates unequal relational prominence~function=measure concentration of position
betweenness centrality~~social network and organizational sociology~node lies on shortest paths between others;path mediation frequency quantifies brokerage position~function=measure intermediary prominence
eigenvector centrality~~social network and organizational sociology~connections to prominent actors carry greater weight;recursive importance determines score~function=measure relational prestige
closeness centrality~~social network and organizational sociology~distance from focal node to reachable others is measured;short aggregate distance indicates accessibility~function=measure network reach efficiency
degree centrality~~social network and organizational sociology~direct incident relationships are counted;more immediate ties indicate local connectedness~function=measure direct relational activity
network modularity~~social network and organizational sociology~graph contains internally dense communities;between-community ties are relatively sparse~function=evaluate community partition structure
"""),entity_rows("""

"""))
infer=G.infer
