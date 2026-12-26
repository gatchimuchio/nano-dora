# SPDX-License-Identifier: Apache-2.0
"""Typed fish families 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("fish_families_2_r34","""
Serrasalmidae^^fish family^classification as characiform family;includes piranhas and pacus^characteristic=classification as characiform family;characteristic=includes piranhas and pacus
Ictaluridae^^fish family^classification as siluriform family;includes North American freshwater catfish^characteristic=classification as siluriform family;characteristic=includes North American freshwater catfish
Siluridae^^fish family^classification as siluriform family;includes wels catfish^characteristic=classification as siluriform family;characteristic=includes wels catfish
Loricariidae^^fish family^classification as siluriform family;includes armored suckermouth catfishes^characteristic=classification as siluriform family;characteristic=includes armored suckermouth catfishes
Pangasiidae^^fish family^classification as siluriform family;includes shark catfishes^characteristic=classification as siluriform family;characteristic=includes shark catfishes
Gadidae^^fish family^classification as gadiform family;includes cod haddock and pollock^characteristic=classification as gadiform family;characteristic=includes cod haddock and pollock
Merlucciidae^^fish family^classification as gadiform family;includes hakes^characteristic=classification as gadiform family;characteristic=includes hakes
Lophiidae^^fish family^classification as lophiiform family;includes goosefishes and monkfishes^characteristic=classification as lophiiform family;characteristic=includes goosefishes and monkfishes
Syngnathidae^^fish family^classification as syngnathiform family;includes seahorses and pipefishes^characteristic=classification as syngnathiform family;characteristic=includes seahorses and pipefishes
Gasterosteidae^^fish family^classification as gasterosteiform family;includes sticklebacks^characteristic=classification as gasterosteiform family;characteristic=includes sticklebacks
Scombridae^^fish family^classification as pelagic marine teleost family;includes mackerels and tunas^characteristic=classification as pelagic marine teleost family;characteristic=includes mackerels and tunas
Xiphiidae^^fish family^classification as pelagic marine teleost family;includes swordfish^characteristic=classification as pelagic marine teleost family;characteristic=includes swordfish
Istiophoridae^^fish family^classification as pelagic marine teleost family;includes marlins and sailfish^characteristic=classification as pelagic marine teleost family;characteristic=includes marlins and sailfish
Carangidae^^fish family^classification as carangiform family;includes jacks and trevallies^characteristic=classification as carangiform family;characteristic=includes jacks and trevallies
Coryphaenidae^^fish family^classification as carangiform family;includes mahi mahi^characteristic=classification as carangiform family;characteristic=includes mahi mahi
Centrarchidae^^fish family^classification as freshwater teleost family;includes black bass and sunfishes^characteristic=classification as freshwater teleost family;characteristic=includes black bass and sunfishes
Percidae^^fish family^classification as freshwater teleost family;includes perch and darters^characteristic=classification as freshwater teleost family;characteristic=includes perch and darters
Cichlidae^^fish family^classification as freshwater and brackish teleost family;includes tilapias and angelfishes^characteristic=classification as freshwater and brackish teleost family;characteristic=includes tilapias and angelfishes
Labridae^^fish family^classification as marine teleost family;includes wrasses^characteristic=classification as marine teleost family;characteristic=includes wrasses
Scaridae^^fish family^classification as marine teleost family;includes parrotfishes in traditional classification^characteristic=classification as marine teleost family;characteristic=includes parrotfishes in traditional classification
Pomacentridae^^fish family^classification as marine teleost family;includes damselfishes and clownfishes^characteristic=classification as marine teleost family;characteristic=includes damselfishes and clownfishes
Chaetodontidae^^fish family^classification as marine teleost family;includes butterflyfishes^characteristic=classification as marine teleost family;characteristic=includes butterflyfishes
Acanthuridae^^fish family^classification as marine teleost family;includes surgeonfishes and tangs^characteristic=classification as marine teleost family;characteristic=includes surgeonfishes and tangs
Siganidae^^fish family^classification as marine teleost family;includes rabbitfishes^characteristic=classification as marine teleost family;characteristic=includes rabbitfishes
Lutjanidae^^fish family^classification as marine teleost family;includes snappers^characteristic=classification as marine teleost family;characteristic=includes snappers
Serranidae^^fish family^classification as marine teleost family;includes sea basses^characteristic=classification as marine teleost family;characteristic=includes sea basses
Sciaenidae^^fish family^classification as marine teleost family;includes drums and croakers^characteristic=classification as marine teleost family;characteristic=includes drums and croakers
Mugilidae^^fish family^classification as marine and euryhaline teleost family;includes mullets^characteristic=classification as marine and euryhaline teleost family;characteristic=includes mullets
Pleuronectidae^^fish family^classification as flatfish family;includes right eye flounders^characteristic=classification as flatfish family;characteristic=includes right eye flounders
Bothidae^^fish family^classification as flatfish family;includes left eye flounders^characteristic=classification as flatfish family;characteristic=includes left eye flounders
Soleidae^^fish family^classification as flatfish family;includes true soles^characteristic=classification as flatfish family;characteristic=includes true soles
""")
infer=G.infer
