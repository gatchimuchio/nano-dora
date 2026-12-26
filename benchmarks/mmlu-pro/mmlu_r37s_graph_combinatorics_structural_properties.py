# SPDX-License-Identifier: Apache-2.0
"""Typed graph theory concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("graph_combinatorics_structural_properties_r37", """
graph articulation vertex^^graph theory concept^vertex whose removal increases connected component count;identifies single point separation in undirected graph^characteristic=vertex whose removal increases connected component count;function=identifies single point separation in undirected graph
graph bridge edge^^graph theory concept^edge whose removal increases connected component count;identifies indispensable edge in undirected connectivity^characteristic=edge whose removal increases connected component count;function=identifies indispensable edge in undirected connectivity
graph block decomposition^^graph theory concept^representation by maximal biconnected blocks and cut vertices;supports analysis of connected graph separations^characteristic=representation by maximal biconnected blocks and cut vertices;function=supports analysis of connected graph separations
graph vertex connectivity^^graph theory concept^minimum number of vertices whose removal disconnects or reduces graph to trivial under convention;measures resilience to vertex deletion^characteristic=minimum number of vertices whose removal disconnects or reduces graph to trivial under convention;function=measures resilience to vertex deletion
graph edge connectivity^^graph theory concept^minimum number of edges whose removal disconnects graph;measures resilience to edge deletion^characteristic=minimum number of edges whose removal disconnects graph;function=measures resilience to edge deletion
graph vertex cut^^graph theory concept^set of removed vertices separating graph regions;witnesses vertex connectivity bound^characteristic=set of removed vertices separating graph regions;function=witnesses vertex connectivity bound
graph edge cut^^graph theory concept^set of edges crossing chosen vertex subset and complement;witnesses edge based graph separation^characteristic=set of edges crossing chosen vertex subset and complement;function=witnesses edge based graph separation
graph chordal structure^^graph theory concept^every cycle of length at least four has chord;permits perfect elimination ordering^characteristic=every cycle of length at least four has chord;function=permits perfect elimination ordering
graph simplicial vertex^^graph theory concept^vertex whose neighbors form clique;supports elimination characterization of chordal graphs^characteristic=vertex whose neighbors form clique;function=supports elimination characterization of chordal graphs
graph perfect elimination ordering^^graph theory concept^each vertex later neighbors form clique in chosen order;characterizes chordality^characteristic=each vertex later neighbors form clique in chosen order;function=characterizes chordality
""")
infer=G.infer
