# SPDX-License-Identifier: Apache-2.0
"""Typed fish families 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("fish_families_1_r34","""
Carcharhinidae^^fish family^classification as carcharhiniform family;includes requiem sharks^characteristic=classification as carcharhiniform family;characteristic=includes requiem sharks
Sphyrnidae^^fish family^classification as carcharhiniform family;includes hammerhead sharks^characteristic=classification as carcharhiniform family;characteristic=includes hammerhead sharks
Lamnidae^^fish family^classification as lamniform family;includes mako sharks and great white shark^characteristic=classification as lamniform family;characteristic=includes mako sharks and great white shark
Cetorhinidae^^fish family^classification as lamniform family;includes basking shark^characteristic=classification as lamniform family;characteristic=includes basking shark
Rhincodontidae^^fish family^classification as orectolobiform family;includes whale shark^characteristic=classification as orectolobiform family;characteristic=includes whale shark
Ginglymostomatidae^^fish family^classification as orectolobiform family;includes nurse sharks^characteristic=classification as orectolobiform family;characteristic=includes nurse sharks
Orectolobidae^^fish family^classification as orectolobiform family;includes wobbegongs^characteristic=classification as orectolobiform family;characteristic=includes wobbegongs
Squalidae^^fish family^classification as squaliform family;includes dogfish sharks^characteristic=classification as squaliform family;characteristic=includes dogfish sharks
Pristidae^^fish family^classification as rhinopristiform family;includes sawfishes^characteristic=classification as rhinopristiform family;characteristic=includes sawfishes
Mobulidae^^fish family^classification as myliobatiform family;includes manta and devil rays^characteristic=classification as myliobatiform family;characteristic=includes manta and devil rays
Dasyatidae^^fish family^classification as myliobatiform family;includes whiptail stingrays^characteristic=classification as myliobatiform family;characteristic=includes whiptail stingrays
Rajidae^^fish family^classification as rajiform family;includes hardnose skates^characteristic=classification as rajiform family;characteristic=includes hardnose skates
Torpedinidae^^fish family^classification as torpediniform family;includes electric rays of genus Torpedo^characteristic=classification as torpediniform family;characteristic=includes electric rays of genus Torpedo
Chimaeridae^^fish family^classification as chimaeriform family;includes shortnose chimaeras^characteristic=classification as chimaeriform family;characteristic=includes shortnose chimaeras
Acipenseridae^^fish family^classification as acipenseriform family;includes sturgeons^characteristic=classification as acipenseriform family;characteristic=includes sturgeons
Polyodontidae^^fish family^classification as acipenseriform family;includes paddlefishes^characteristic=classification as acipenseriform family;characteristic=includes paddlefishes
Lepisosteidae^^fish family^classification as lepisosteiform family;includes gars^characteristic=classification as lepisosteiform family;characteristic=includes gars
Amiidae^^fish family^classification as amiiform family;includes bowfins^characteristic=classification as amiiform family;characteristic=includes bowfins
Osteoglossidae^^fish family^classification as osteoglossiform family;includes arowanas^characteristic=classification as osteoglossiform family;characteristic=includes arowanas
Arapaimidae^^fish family^classification as osteoglossiform family;includes arapaima^characteristic=classification as osteoglossiform family;characteristic=includes arapaima
Mormyridae^^fish family^classification as osteoglossiform family;includes African elephantfishes^characteristic=classification as osteoglossiform family;characteristic=includes African elephantfishes
Anguillidae^^fish family^classification as anguilliform family;includes freshwater eels^characteristic=classification as anguilliform family;characteristic=includes freshwater eels
Muraenidae^^fish family^classification as anguilliform family;includes moray eels^characteristic=classification as anguilliform family;characteristic=includes moray eels
Congridae^^fish family^classification as anguilliform family;includes conger and garden eels^characteristic=classification as anguilliform family;characteristic=includes conger and garden eels
Clupeidae^^fish family^classification as clupeiform family;includes herrings and many sardines^characteristic=classification as clupeiform family;characteristic=includes herrings and many sardines
Engraulidae^^fish family^classification as clupeiform family;includes anchovies^characteristic=classification as clupeiform family;characteristic=includes anchovies
Salmonidae^^fish family^classification as salmoniform family;includes salmon and trout^characteristic=classification as salmoniform family;characteristic=includes salmon and trout
Esocidae^^fish family^classification as esociform family;includes pikes^characteristic=classification as esociform family;characteristic=includes pikes
Osmeridae^^fish family^classification as osmeriform family;includes smelts^characteristic=classification as osmeriform family;characteristic=includes smelts
Cyprinidae^^fish family^classification as cypriniform family;includes carps and barbels^characteristic=classification as cypriniform family;characteristic=includes carps and barbels
Cobitidae^^fish family^classification as cypriniform family;includes spined loaches^characteristic=classification as cypriniform family;characteristic=includes spined loaches
Characidae^^fish family^classification as characiform family;includes many tetras^characteristic=classification as characiform family;characteristic=includes many tetras
""")
infer=G.infer
