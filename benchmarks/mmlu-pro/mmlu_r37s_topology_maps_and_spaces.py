# SPDX-License-Identifier: Apache-2.0
"""Typed mathematical topology concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("topology_maps_and_spaces_r37", """
topological open map^^mathematical topology concept^function sends every open subset of domain to open subset of codomain;preserves openness under direct images^characteristic=function sends every open subset of domain to open subset of codomain;function=preserves openness under direct images
topological closed map^^mathematical topology concept^function sends every closed subset of domain to closed subset of codomain;preserves closedness under direct images^characteristic=function sends every closed subset of domain to closed subset of codomain;function=preserves closedness under direct images
topological homeomorphism^^mathematical topology concept^bijective continuous map with continuous inverse;preserves all topological structure^characteristic=bijective continuous map with continuous inverse;function=preserves all topological structure
topological embedding^^mathematical topology concept^continuous injective map establishing homeomorphism onto its image with subspace topology;identifies domain with subspace^characteristic=continuous injective map establishing homeomorphism onto its image with subspace topology;function=identifies domain with subspace
topological quotient map^^mathematical topology concept^surjective continuous map inducing final topology on codomain;defines open subsets by open inverse images^characteristic=surjective continuous map inducing final topology on codomain;function=defines open subsets by open inverse images
topological retraction^^mathematical topology concept^continuous map onto subspace restricting to identity on that subspace;exhibits subspace as retract^characteristic=continuous map onto subspace restricting to identity on that subspace;function=exhibits subspace as retract
topological connected component^^mathematical topology concept^maximal connected subset of space;partitions space into connected pieces^characteristic=maximal connected subset of space;function=partitions space into connected pieces
""")
infer=G.infer
