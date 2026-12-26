# SPDX-License-Identifier: Apache-2.0
"""Typed arthropod orders 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("arthropod_orders_2_r34","""
Opiliones^^arthropod taxonomic order^classification as arachnid order;includes harvestmen^characteristic=classification as arachnid order;characteristic=includes harvestmen
Pseudoscorpiones^^arthropod taxonomic order^classification as arachnid order;includes pseudoscorpions without a tail^characteristic=classification as arachnid order;characteristic=includes pseudoscorpions without a tail
Amblypygi^^arthropod taxonomic order^classification as arachnid order;includes tailless whip scorpions^characteristic=classification as arachnid order;characteristic=includes tailless whip scorpions
Thelyphonida^^arthropod taxonomic order^classification as arachnid order;includes vinegaroons^characteristic=classification as arachnid order;characteristic=includes vinegaroons
Schizomida^^arthropod taxonomic order^classification as arachnid order;includes short tailed whip scorpions^characteristic=classification as arachnid order;characteristic=includes short tailed whip scorpions
Solifugae^^arthropod taxonomic order^classification as arachnid order;includes camel spiders with large chelicerae^characteristic=classification as arachnid order;characteristic=includes camel spiders with large chelicerae
Ricinulei^^arthropod taxonomic order^classification as arachnid order;includes hooded tickspiders^characteristic=classification as arachnid order;characteristic=includes hooded tickspiders
Palpigradi^^arthropod taxonomic order^classification as arachnid order;includes microwhip scorpions^characteristic=classification as arachnid order;characteristic=includes microwhip scorpions
Ixodida^^arthropod taxonomic order^classification as arachnid order;includes ticks^characteristic=classification as arachnid order;characteristic=includes ticks
Decapoda^^arthropod taxonomic order^classification as malacostracan order;includes crabs lobsters and shrimps^characteristic=classification as malacostracan order;characteristic=includes crabs lobsters and shrimps
Isopoda^^arthropod taxonomic order^classification as malacostracan order;includes woodlice and marine isopods^characteristic=classification as malacostracan order;characteristic=includes woodlice and marine isopods
Amphipoda^^arthropod taxonomic order^classification as malacostracan order;includes side swimming scuds^characteristic=classification as malacostracan order;characteristic=includes side swimming scuds
Euphausiacea^^arthropod taxonomic order^classification as malacostracan order;includes krill^characteristic=classification as malacostracan order;characteristic=includes krill
Stomatopoda^^arthropod taxonomic order^classification as malacostracan order;includes mantis shrimps^characteristic=classification as malacostracan order;characteristic=includes mantis shrimps
Mysida^^arthropod taxonomic order^classification as malacostracan order;includes mysid shrimps^characteristic=classification as malacostracan order;characteristic=includes mysid shrimps
Anaspidacea^^arthropod taxonomic order^classification as malacostracan order;includes Tasmanian mountain shrimps^characteristic=classification as malacostracan order;characteristic=includes Tasmanian mountain shrimps
""")
infer=G.infer
