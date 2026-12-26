# SPDX-License-Identifier: Apache-2.0
"""Typed invertebrate families 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("invertebrate_families_2_r34","""
Curculionidae^^invertebrate family^classification as coleopteran family;includes true weevils^characteristic=classification as coleopteran family;characteristic=includes true weevils
Chrysomelidae^^invertebrate family^classification as coleopteran family;includes leaf beetles^characteristic=classification as coleopteran family;characteristic=includes leaf beetles
Cerambycidae^^invertebrate family^classification as coleopteran family;includes longhorn beetles^characteristic=classification as coleopteran family;characteristic=includes longhorn beetles
Scarabaeidae^^invertebrate family^classification as coleopteran family;includes dung beetles and chafers^characteristic=classification as coleopteran family;characteristic=includes dung beetles and chafers
Lucanidae^^invertebrate family^classification as coleopteran family;includes stag beetles^characteristic=classification as coleopteran family;characteristic=includes stag beetles
Buprestidae^^invertebrate family^classification as coleopteran family;includes jewel beetles^characteristic=classification as coleopteran family;characteristic=includes jewel beetles
Elateridae^^invertebrate family^classification as coleopteran family;includes click beetles^characteristic=classification as coleopteran family;characteristic=includes click beetles
Lampyridae^^invertebrate family^classification as coleopteran family;includes fireflies^characteristic=classification as coleopteran family;characteristic=includes fireflies
Dytiscidae^^invertebrate family^classification as coleopteran family;includes predaceous diving beetles^characteristic=classification as coleopteran family;characteristic=includes predaceous diving beetles
Gyrinidae^^invertebrate family^classification as coleopteran family;includes whirligig beetles^characteristic=classification as coleopteran family;characteristic=includes whirligig beetles
Staphylinidae^^invertebrate family^classification as coleopteran family;includes rove beetles^characteristic=classification as coleopteran family;characteristic=includes rove beetles
Tenebrionidae^^invertebrate family^classification as coleopteran family;includes darkling beetles^characteristic=classification as coleopteran family;characteristic=includes darkling beetles
Culicidae^^invertebrate family^classification as dipteran family;includes mosquitoes^characteristic=classification as dipteran family;characteristic=includes mosquitoes
Syrphidae^^invertebrate family^classification as dipteran family;includes hoverflies^characteristic=classification as dipteran family;characteristic=includes hoverflies
Tipulidae^^invertebrate family^classification as dipteran family;includes crane flies^characteristic=classification as dipteran family;characteristic=includes crane flies
Drosophilidae^^invertebrate family^classification as dipteran family;includes vinegar flies^characteristic=classification as dipteran family;characteristic=includes vinegar flies
Muscidae^^invertebrate family^classification as dipteran family;includes houseflies^characteristic=classification as dipteran family;characteristic=includes houseflies
Calliphoridae^^invertebrate family^classification as dipteran family;includes blowflies^characteristic=classification as dipteran family;characteristic=includes blowflies
Tabanidae^^invertebrate family^classification as dipteran family;includes horseflies and deerflies^characteristic=classification as dipteran family;characteristic=includes horseflies and deerflies
Simuliidae^^invertebrate family^classification as dipteran family;includes blackflies^characteristic=classification as dipteran family;characteristic=includes blackflies
Chironomidae^^invertebrate family^classification as dipteran family;includes nonbiting midges^characteristic=classification as dipteran family;characteristic=includes nonbiting midges
Tephritidae^^invertebrate family^classification as dipteran family;includes picture winged true fruit flies^characteristic=classification as dipteran family;characteristic=includes picture winged true fruit flies
Asilidae^^invertebrate family^classification as dipteran family;includes robber flies^characteristic=classification as dipteran family;characteristic=includes robber flies
Cicadidae^^invertebrate family^classification as hemipteran family;includes singing cicadas^characteristic=classification as hemipteran family;characteristic=includes singing cicadas
Aphididae^^invertebrate family^classification as hemipteran family;includes aphids^characteristic=classification as hemipteran family;characteristic=includes aphids
Pentatomidae^^invertebrate family^classification as hemipteran family;includes stink bugs^characteristic=classification as hemipteran family;characteristic=includes stink bugs
Coreidae^^invertebrate family^classification as hemipteran family;includes leaf footed bugs^characteristic=classification as hemipteran family;characteristic=includes leaf footed bugs
Gerridae^^invertebrate family^classification as hemipteran family;includes water striders^characteristic=classification as hemipteran family;characteristic=includes water striders
""")
infer=G.infer
