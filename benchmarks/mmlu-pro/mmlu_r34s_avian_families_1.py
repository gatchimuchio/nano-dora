# SPDX-License-Identifier: Apache-2.0
"""Typed avian families 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("avian_families_1_r34","""
Accipitridae^^bird family^classification as accipitriform family;includes eagles and hawks^characteristic=classification as accipitriform family;characteristic=includes eagles and hawks
Pandionidae^^bird family^classification as accipitriform family;includes osprey^characteristic=classification as accipitriform family;characteristic=includes osprey
Sagittariidae^^bird family^classification as accipitriform family;includes secretarybird^characteristic=classification as accipitriform family;characteristic=includes secretarybird
Falconidae^^bird family^classification as falconiform family;includes falcons and caracaras^characteristic=classification as falconiform family;characteristic=includes falcons and caracaras
Cathartidae^^bird family^classification as cathartiform family;includes condors and turkey vultures^characteristic=classification as cathartiform family;characteristic=includes condors and turkey vultures
Strigidae^^bird family^classification as strigiform family;includes true owls^characteristic=classification as strigiform family;characteristic=includes true owls
Tytonidae^^bird family^classification as strigiform family;includes barn owls^characteristic=classification as strigiform family;characteristic=includes barn owls
Anatidae^^bird family^classification as anseriform family;includes ducks geese and swans^characteristic=classification as anseriform family;characteristic=includes ducks geese and swans
Anhimidae^^bird family^classification as anseriform family;includes screamers^characteristic=classification as anseriform family;characteristic=includes screamers
Anseranatidae^^bird family^classification as anseriform family;includes magpie goose^characteristic=classification as anseriform family;characteristic=includes magpie goose
Phasianidae^^bird family^classification as galliform family;includes pheasants quails and peafowl^characteristic=classification as galliform family;characteristic=includes pheasants quails and peafowl
Numididae^^bird family^classification as galliform family;includes guineafowl^characteristic=classification as galliform family;characteristic=includes guineafowl
Cracidae^^bird family^classification as galliform family;includes curassows and guans^characteristic=classification as galliform family;characteristic=includes curassows and guans
Megapodiidae^^bird family^classification as galliform family;includes mound builders^characteristic=classification as galliform family;characteristic=includes mound builders
Columbidae^^bird family^classification as columbiform family;includes pigeons and doves^characteristic=classification as columbiform family;characteristic=includes pigeons and doves
Pteroclidae^^bird family^classification as pterocliform family;includes sandgrouse^characteristic=classification as pterocliform family;characteristic=includes sandgrouse
Cuculidae^^bird family^classification as cuculiform family;includes cuckoos and roadrunners^characteristic=classification as cuculiform family;characteristic=includes cuckoos and roadrunners
Musophagidae^^bird family^classification as musophagiform family;includes turacos^characteristic=classification as musophagiform family;characteristic=includes turacos
Otididae^^bird family^classification as otidiform family;includes bustards^characteristic=classification as otidiform family;characteristic=includes bustards
Gruidae^^bird family^classification as gruiform family;includes cranes^characteristic=classification as gruiform family;characteristic=includes cranes
Rallidae^^bird family^classification as gruiform family;includes rails coots and moorhens^characteristic=classification as gruiform family;characteristic=includes rails coots and moorhens
Aramidae^^bird family^classification as gruiform family;includes limpkin^characteristic=classification as gruiform family;characteristic=includes limpkin
Heliornithidae^^bird family^classification as gruiform family;includes finfoots^characteristic=classification as gruiform family;characteristic=includes finfoots
Phoenicopteridae^^bird family^classification as phoenicopteriform family;includes flamingos^characteristic=classification as phoenicopteriform family;characteristic=includes flamingos
Podicipedidae^^bird family^classification as podicipediform family;includes grebes^characteristic=classification as podicipediform family;characteristic=includes grebes
Gaviidae^^bird family^classification as gaviiform family;includes loons^characteristic=classification as gaviiform family;characteristic=includes loons
Spheniscidae^^bird family^classification as sphenisciform family;includes penguins^characteristic=classification as sphenisciform family;characteristic=includes penguins
Diomedeidae^^bird family^classification as procellariiform family;includes albatrosses^characteristic=classification as procellariiform family;characteristic=includes albatrosses
Procellariidae^^bird family^classification as procellariiform family;includes fulmars and shearwaters^characteristic=classification as procellariiform family;characteristic=includes fulmars and shearwaters
Oceanitidae^^bird family^classification as procellariiform family;includes southern storm petrels^characteristic=classification as procellariiform family;characteristic=includes southern storm petrels
Hydrobatidae^^bird family^classification as procellariiform family;includes northern storm petrels^characteristic=classification as procellariiform family;characteristic=includes northern storm petrels
Pelecanidae^^bird family^classification as pelecaniform family;includes pelicans^characteristic=classification as pelecaniform family;characteristic=includes pelicans
Ardeidae^^bird family^classification as pelecaniform family;includes herons egrets and bitterns^characteristic=classification as pelecaniform family;characteristic=includes herons egrets and bitterns
""")
infer=G.infer
