# SPDX-License-Identifier: Apache-2.0
"""Typed avian families 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("avian_families_2_r34","""
Threskiornithidae^^bird family^classification as pelecaniform family;includes ibises and spoonbills^characteristic=classification as pelecaniform family;characteristic=includes ibises and spoonbills
Balaenicipitidae^^bird family^classification as pelecaniform family;includes shoebill^characteristic=classification as pelecaniform family;characteristic=includes shoebill
Scopidae^^bird family^classification as pelecaniform family;includes hamerkop^characteristic=classification as pelecaniform family;characteristic=includes hamerkop
Ciconiidae^^bird family^classification as ciconiiform family;includes storks^characteristic=classification as ciconiiform family;characteristic=includes storks
Sulidae^^bird family^classification as suliform family;includes boobies and gannets^characteristic=classification as suliform family;characteristic=includes boobies and gannets
Phalacrocoracidae^^bird family^classification as suliform family;includes cormorants and shags^characteristic=classification as suliform family;characteristic=includes cormorants and shags
Anhingidae^^bird family^classification as suliform family;includes darters^characteristic=classification as suliform family;characteristic=includes darters
Fregatidae^^bird family^classification as suliform family;includes frigatebirds^characteristic=classification as suliform family;characteristic=includes frigatebirds
Charadriidae^^bird family^classification as charadriiform family;includes plovers and lapwings^characteristic=classification as charadriiform family;characteristic=includes plovers and lapwings
Scolopacidae^^bird family^classification as charadriiform family;includes sandpipers and snipes^characteristic=classification as charadriiform family;characteristic=includes sandpipers and snipes
Haematopodidae^^bird family^classification as charadriiform family;includes oystercatchers^characteristic=classification as charadriiform family;characteristic=includes oystercatchers
Recurvirostridae^^bird family^classification as charadriiform family;includes avocets and stilts^characteristic=classification as charadriiform family;characteristic=includes avocets and stilts
Jacanidae^^bird family^classification as charadriiform family;includes jacanas^characteristic=classification as charadriiform family;characteristic=includes jacanas
Alcidae^^bird family^classification as charadriiform family;includes puffins and auks^characteristic=classification as charadriiform family;characteristic=includes puffins and auks
Laridae^^bird family^classification as charadriiform family;includes gulls and terns^characteristic=classification as charadriiform family;characteristic=includes gulls and terns
Stercorariidae^^bird family^classification as charadriiform family;includes skuas and jaegers^characteristic=classification as charadriiform family;characteristic=includes skuas and jaegers
Caprimulgidae^^bird family^classification as caprimulgiform family;includes nightjars^characteristic=classification as caprimulgiform family;characteristic=includes nightjars
Apodidae^^bird family^classification as apodiform family;includes swifts^characteristic=classification as apodiform family;characteristic=includes swifts
Trochilidae^^bird family^classification as apodiform family;includes hummingbirds^characteristic=classification as apodiform family;characteristic=includes hummingbirds
Trogonidae^^bird family^classification as trogoniform family;includes trogons and quetzals^characteristic=classification as trogoniform family;characteristic=includes trogons and quetzals
Alcedinidae^^bird family^classification as coraciiform family;includes kingfishers^characteristic=classification as coraciiform family;characteristic=includes kingfishers
Meropidae^^bird family^classification as coraciiform family;includes bee eaters^characteristic=classification as coraciiform family;characteristic=includes bee eaters
Coraciidae^^bird family^classification as coraciiform family;includes rollers^characteristic=classification as coraciiform family;characteristic=includes rollers
Momotidae^^bird family^classification as coraciiform family;includes motmots^characteristic=classification as coraciiform family;characteristic=includes motmots
Upupidae^^bird family^classification as bucerotiform family;includes hoopoes^characteristic=classification as bucerotiform family;characteristic=includes hoopoes
Bucerotidae^^bird family^classification as bucerotiform family;includes hornbills^characteristic=classification as bucerotiform family;characteristic=includes hornbills
Picidae^^bird family^classification as piciform family;includes woodpeckers and wrynecks^characteristic=classification as piciform family;characteristic=includes woodpeckers and wrynecks
Ramphastidae^^bird family^classification as piciform family;includes toucans^characteristic=classification as piciform family;characteristic=includes toucans
Indicatoridae^^bird family^classification as piciform family;includes honeyguides^characteristic=classification as piciform family;characteristic=includes honeyguides
Cacatuidae^^bird family^classification as psittaciform family;includes cockatoos^characteristic=classification as psittaciform family;characteristic=includes cockatoos
Psittacidae^^bird family^classification as psittaciform family;includes African and New World parrots^characteristic=classification as psittaciform family;characteristic=includes African and New World parrots
Strigopidae^^bird family^classification as psittaciform family;includes New Zealand parrots^characteristic=classification as psittaciform family;characteristic=includes New Zealand parrots
Corvidae^^bird family^classification as passerine family;includes crows ravens and jays^characteristic=classification as passerine family;characteristic=includes crows ravens and jays
""")
infer=G.infer
