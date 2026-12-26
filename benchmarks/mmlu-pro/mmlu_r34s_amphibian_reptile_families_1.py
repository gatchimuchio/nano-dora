# SPDX-License-Identifier: Apache-2.0
"""Typed amphibian reptile families 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("amphibian_reptile_families_1_r34","""
Alligatoridae^^herpetological family^classification as crocodilian family;includes alligators and caimans^characteristic=classification as crocodilian family;characteristic=includes alligators and caimans
Crocodylidae^^herpetological family^classification as crocodilian family;includes true crocodiles^characteristic=classification as crocodilian family;characteristic=includes true crocodiles
Gavialidae^^herpetological family^classification as crocodilian family;includes gharial^characteristic=classification as crocodilian family;characteristic=includes gharial
Cheloniidae^^herpetological family^classification as testudine family;includes hard shelled sea turtles^characteristic=classification as testudine family;characteristic=includes hard shelled sea turtles
Dermochelyidae^^herpetological family^classification as testudine family;includes leatherback turtle^characteristic=classification as testudine family;characteristic=includes leatherback turtle
Testudinidae^^herpetological family^classification as testudine family;includes true tortoises^characteristic=classification as testudine family;characteristic=includes true tortoises
Emydidae^^herpetological family^classification as testudine family;includes box turtles and sliders^characteristic=classification as testudine family;characteristic=includes box turtles and sliders
Geoemydidae^^herpetological family^classification as testudine family;includes Asian pond turtles^characteristic=classification as testudine family;characteristic=includes Asian pond turtles
Chelydridae^^herpetological family^classification as testudine family;includes snapping turtles^characteristic=classification as testudine family;characteristic=includes snapping turtles
Trionychidae^^herpetological family^classification as testudine family;includes softshell turtles^characteristic=classification as testudine family;characteristic=includes softshell turtles
Kinosternidae^^herpetological family^classification as testudine family;includes mud and musk turtles^characteristic=classification as testudine family;characteristic=includes mud and musk turtles
Carettochelyidae^^herpetological family^classification as testudine family;includes pig nosed turtle^characteristic=classification as testudine family;characteristic=includes pig nosed turtle
Chelidae^^herpetological family^classification as testudine family;includes Australasian and South American side necked turtles^characteristic=classification as testudine family;characteristic=includes Australasian and South American side necked turtles
Pelomedusidae^^herpetological family^classification as testudine family;includes African side necked turtles^characteristic=classification as testudine family;characteristic=includes African side necked turtles
Podocnemididae^^herpetological family^classification as testudine family;includes South American river turtles^characteristic=classification as testudine family;characteristic=includes South American river turtles
Sphenodontidae^^herpetological family^classification as rhynchocephalian family;includes tuatara^characteristic=classification as rhynchocephalian family;characteristic=includes tuatara
Iguanidae^^herpetological family^classification as squamate family;includes iguanas^characteristic=classification as squamate family;characteristic=includes iguanas
Agamidae^^herpetological family^classification as squamate family;includes bearded dragons^characteristic=classification as squamate family;characteristic=includes bearded dragons
Chamaeleonidae^^herpetological family^classification as squamate family;includes chameleons^characteristic=classification as squamate family;characteristic=includes chameleons
Gekkonidae^^herpetological family^classification as squamate family;includes many wall geckos^characteristic=classification as squamate family;characteristic=includes many wall geckos
Eublepharidae^^herpetological family^classification as squamate family;includes leopard geckos with movable eyelids^characteristic=classification as squamate family;characteristic=includes leopard geckos with movable eyelids
Scincidae^^herpetological family^classification as squamate family;includes skinks^characteristic=classification as squamate family;characteristic=includes skinks
Lacertidae^^herpetological family^classification as squamate family;includes wall lizards^characteristic=classification as squamate family;characteristic=includes wall lizards
Teiidae^^herpetological family^classification as squamate family;includes tegus and whiptails^characteristic=classification as squamate family;characteristic=includes tegus and whiptails
Varanidae^^herpetological family^classification as squamate family;includes monitor lizards^characteristic=classification as squamate family;characteristic=includes monitor lizards
Helodermatidae^^herpetological family^classification as squamate family;includes Gila monster^characteristic=classification as squamate family;characteristic=includes Gila monster
Anguidae^^herpetological family^classification as squamate family;includes glass lizards and slowworms^characteristic=classification as squamate family;characteristic=includes glass lizards and slowworms
Pygopodidae^^herpetological family^classification as squamate family;includes Australasian flap footed lizards^characteristic=classification as squamate family;characteristic=includes Australasian flap footed lizards
Amphisbaenidae^^herpetological family^classification as squamate family;includes many worm lizards^characteristic=classification as squamate family;characteristic=includes many worm lizards
Boidae^^herpetological family^classification as serpentine family;includes boas and anacondas^characteristic=classification as serpentine family;characteristic=includes boas and anacondas
""")
infer=G.infer
