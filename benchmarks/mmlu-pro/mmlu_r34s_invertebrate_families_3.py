# SPDX-License-Identifier: Apache-2.0
"""Typed invertebrate families 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("invertebrate_families_3_r34","""
Notonectidae^^invertebrate family^classification as hemipteran family;includes backswimmers^characteristic=classification as hemipteran family;characteristic=includes backswimmers
Reduviidae^^invertebrate family^classification as hemipteran family;includes assassin bugs^characteristic=classification as hemipteran family;characteristic=includes assassin bugs
Cimicidae^^invertebrate family^classification as hemipteran family;includes bedbugs^characteristic=classification as hemipteran family;characteristic=includes bedbugs
Aleyrodidae^^invertebrate family^classification as hemipteran family;includes whiteflies^characteristic=classification as hemipteran family;characteristic=includes whiteflies
Acrididae^^invertebrate family^classification as orthopteran family;includes short horned grasshoppers^characteristic=classification as orthopteran family;characteristic=includes short horned grasshoppers
Tettigoniidae^^invertebrate family^classification as orthopteran family;includes katydids^characteristic=classification as orthopteran family;characteristic=includes katydids
Gryllidae^^invertebrate family^classification as orthopteran family;includes true crickets^characteristic=classification as orthopteran family;characteristic=includes true crickets
Gryllotalpidae^^invertebrate family^classification as orthopteran family;includes mole crickets^characteristic=classification as orthopteran family;characteristic=includes mole crickets
Libellulidae^^invertebrate family^classification as odonate family;includes skimmer dragonflies^characteristic=classification as odonate family;characteristic=includes skimmer dragonflies
Aeshnidae^^invertebrate family^classification as odonate family;includes darners^characteristic=classification as odonate family;characteristic=includes darners
Gomphidae^^invertebrate family^classification as odonate family;includes clubtail dragonflies^characteristic=classification as odonate family;characteristic=includes clubtail dragonflies
Coenagrionidae^^invertebrate family^classification as odonate family;includes pond damselflies^characteristic=classification as odonate family;characteristic=includes pond damselflies
Calopterygidae^^invertebrate family^classification as odonate family;includes broad winged damselflies^characteristic=classification as odonate family;characteristic=includes broad winged damselflies
Chrysopidae^^invertebrate family^classification as neuropteran family;includes green lacewings^characteristic=classification as neuropteran family;characteristic=includes green lacewings
Myrmeleontidae^^invertebrate family^classification as neuropteran family;includes antlions^characteristic=classification as neuropteran family;characteristic=includes antlions
Araneidae^^invertebrate family^classification as spider family;includes orb weavers^characteristic=classification as spider family;characteristic=includes orb weavers
Theridiidae^^invertebrate family^classification as spider family;includes cobweb spiders^characteristic=classification as spider family;characteristic=includes cobweb spiders
Salticidae^^invertebrate family^classification as spider family;includes jumping spiders^characteristic=classification as spider family;characteristic=includes jumping spiders
Lycosidae^^invertebrate family^classification as spider family;includes wolf spiders^characteristic=classification as spider family;characteristic=includes wolf spiders
Thomisidae^^invertebrate family^classification as spider family;includes crab spiders^characteristic=classification as spider family;characteristic=includes crab spiders
Tetragnathidae^^invertebrate family^classification as spider family;includes long jawed orb weavers^characteristic=classification as spider family;characteristic=includes long jawed orb weavers
Agelenidae^^invertebrate family^classification as spider family;includes funnel weavers^characteristic=classification as spider family;characteristic=includes funnel weavers
Theraphosidae^^invertebrate family^classification as spider family;includes tarantulas^characteristic=classification as spider family;characteristic=includes tarantulas
Sparassidae^^invertebrate family^classification as spider family;includes huntsman spiders^characteristic=classification as spider family;characteristic=includes huntsman spiders
Pholcidae^^invertebrate family^classification as spider family;includes cellar spiders^characteristic=classification as spider family;characteristic=includes cellar spiders
""")
infer=G.infer
