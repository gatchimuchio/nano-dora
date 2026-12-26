# SPDX-License-Identifier: Apache-2.0
"""Typed arthropod orders 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("arthropod_orders_1_r34","""
Archaeognatha^^arthropod taxonomic order^classification as insect order;includes jumping bristletails^characteristic=classification as insect order;characteristic=includes jumping bristletails
Zygentoma^^arthropod taxonomic order^classification as insect order;includes silverfish and firebrats^characteristic=classification as insect order;characteristic=includes silverfish and firebrats
Ephemeroptera^^arthropod taxonomic order^classification as insect order;includes mayflies^characteristic=classification as insect order;characteristic=includes mayflies
Odonata^^arthropod taxonomic order^classification as insect order;includes dragonflies and damselflies^characteristic=classification as insect order;characteristic=includes dragonflies and damselflies
Plecoptera^^arthropod taxonomic order^classification as insect order;includes stoneflies^characteristic=classification as insect order;characteristic=includes stoneflies
Orthoptera^^arthropod taxonomic order^classification as insect order;includes grasshoppers and crickets^characteristic=classification as insect order;characteristic=includes grasshoppers and crickets
Phasmatodea^^arthropod taxonomic order^classification as insect order;includes stick and leaf insects^characteristic=classification as insect order;characteristic=includes stick and leaf insects
Dermaptera^^arthropod taxonomic order^classification as insect order;includes earwigs^characteristic=classification as insect order;characteristic=includes earwigs
Embioptera^^arthropod taxonomic order^classification as insect order;includes webspinners^characteristic=classification as insect order;characteristic=includes webspinners
Zoraptera^^arthropod taxonomic order^classification as insect order;includes angel insects^characteristic=classification as insect order;characteristic=includes angel insects
Mantodea^^arthropod taxonomic order^classification as insect order;includes mantises^characteristic=classification as insect order;characteristic=includes mantises
Blattodea^^arthropod taxonomic order^classification as insect order;includes cockroaches and termites^characteristic=classification as insect order;characteristic=includes cockroaches and termites
Psocodea^^arthropod taxonomic order^classification as insect order;includes barklice booklice and parasitic lice^characteristic=classification as insect order;characteristic=includes barklice booklice and parasitic lice
Thysanoptera^^arthropod taxonomic order^classification as insect order;includes thrips with fringed wings^characteristic=classification as insect order;characteristic=includes thrips with fringed wings
Hemiptera^^arthropod taxonomic order^classification as insect order;includes true bugs and cicadas^characteristic=classification as insect order;characteristic=includes true bugs and cicadas
Neuroptera^^arthropod taxonomic order^classification as insect order;includes lacewings and antlions^characteristic=classification as insect order;characteristic=includes lacewings and antlions
Megaloptera^^arthropod taxonomic order^classification as insect order;includes alderflies and dobsonflies^characteristic=classification as insect order;characteristic=includes alderflies and dobsonflies
Raphidioptera^^arthropod taxonomic order^classification as insect order;includes snakeflies^characteristic=classification as insect order;characteristic=includes snakeflies
Coleoptera^^arthropod taxonomic order^classification as insect order;includes beetles with elytra^characteristic=classification as insect order;characteristic=includes beetles with elytra
Strepsiptera^^arthropod taxonomic order^classification as insect order;includes twisted wing parasites^characteristic=classification as insect order;characteristic=includes twisted wing parasites
Hymenoptera^^arthropod taxonomic order^classification as insect order;includes bees ants and wasps^characteristic=classification as insect order;characteristic=includes bees ants and wasps
Mecoptera^^arthropod taxonomic order^classification as insect order;includes scorpionflies^characteristic=classification as insect order;characteristic=includes scorpionflies
Siphonaptera^^arthropod taxonomic order^classification as insect order;includes fleas^characteristic=classification as insect order;characteristic=includes fleas
Diptera^^arthropod taxonomic order^classification as insect order;includes true flies with halteres^characteristic=classification as insect order;characteristic=includes true flies with halteres
Trichoptera^^arthropod taxonomic order^classification as insect order;includes caddisflies^characteristic=classification as insect order;characteristic=includes caddisflies
Lepidoptera^^arthropod taxonomic order^classification as insect order;includes butterflies and moths^characteristic=classification as insect order;characteristic=includes butterflies and moths
Grylloblattodea^^arthropod taxonomic order^classification as insect order;includes ice crawlers^characteristic=classification as insect order;characteristic=includes ice crawlers
Mantophasmatodea^^arthropod taxonomic order^classification as insect order;includes heelwalkers^characteristic=classification as insect order;characteristic=includes heelwalkers
Araneae^^arthropod taxonomic order^classification as arachnid order;includes spiders with silk producing spinnerets^characteristic=classification as arachnid order;characteristic=includes spiders with silk producing spinnerets
Scorpiones^^arthropod taxonomic order^classification as arachnid order;includes scorpions with pedipalpal pincers^characteristic=classification as arachnid order;characteristic=includes scorpions with pedipalpal pincers
""")
infer=G.infer
