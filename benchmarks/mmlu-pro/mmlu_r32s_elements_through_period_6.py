# SPDX-License-Identifier: Apache-2.0
"""Periodic element identities and explicit group/period relations."""
from mmlu_r30s_common import make_graph
G=make_graph("elements_through_period_6_r32","""
caesium^cesium^chemical element|alkali metal^atomic number 55;chemical symbol Cs^characteristic=atomic number 55;characteristic=chemical symbol Cs;characteristic=period 6;characteristic=group 1
barium^^chemical element|alkaline earth metal^atomic number 56;chemical symbol Ba^characteristic=atomic number 56;characteristic=chemical symbol Ba;characteristic=period 6;characteristic=group 2
lanthanum^^chemical element|lanthanide^atomic number 57;chemical symbol La^characteristic=atomic number 57;characteristic=chemical symbol La;characteristic=period 6
cerium^^chemical element|lanthanide^atomic number 58;chemical symbol Ce^characteristic=atomic number 58;characteristic=chemical symbol Ce;characteristic=period 6
praseodymium^^chemical element|lanthanide^atomic number 59;chemical symbol Pr^characteristic=atomic number 59;characteristic=chemical symbol Pr;characteristic=period 6
neodymium^^chemical element|lanthanide^atomic number 60;chemical symbol Nd^characteristic=atomic number 60;characteristic=chemical symbol Nd;characteristic=period 6
promethium^^chemical element|lanthanide^atomic number 61;chemical symbol Pm^characteristic=atomic number 61;characteristic=chemical symbol Pm;characteristic=period 6
samarium^^chemical element|lanthanide^atomic number 62;chemical symbol Sm^characteristic=atomic number 62;characteristic=chemical symbol Sm;characteristic=period 6
europium^^chemical element|lanthanide^atomic number 63;chemical symbol Eu^characteristic=atomic number 63;characteristic=chemical symbol Eu;characteristic=period 6
gadolinium^^chemical element|lanthanide^atomic number 64;chemical symbol Gd^characteristic=atomic number 64;characteristic=chemical symbol Gd;characteristic=period 6
terbium^^chemical element|lanthanide^atomic number 65;chemical symbol Tb^characteristic=atomic number 65;characteristic=chemical symbol Tb;characteristic=period 6
dysprosium^^chemical element|lanthanide^atomic number 66;chemical symbol Dy^characteristic=atomic number 66;characteristic=chemical symbol Dy;characteristic=period 6
holmium^^chemical element|lanthanide^atomic number 67;chemical symbol Ho^characteristic=atomic number 67;characteristic=chemical symbol Ho;characteristic=period 6
erbium^^chemical element|lanthanide^atomic number 68;chemical symbol Er^characteristic=atomic number 68;characteristic=chemical symbol Er;characteristic=period 6
thulium^^chemical element|lanthanide^atomic number 69;chemical symbol Tm^characteristic=atomic number 69;characteristic=chemical symbol Tm;characteristic=period 6
ytterbium^^chemical element|lanthanide^atomic number 70;chemical symbol Yb^characteristic=atomic number 70;characteristic=chemical symbol Yb;characteristic=period 6
lutetium^^chemical element|lanthanide^atomic number 71;chemical symbol Lu^characteristic=atomic number 71;characteristic=chemical symbol Lu;characteristic=period 6
hafnium^^chemical element^atomic number 72;chemical symbol Hf^characteristic=atomic number 72;characteristic=chemical symbol Hf;characteristic=period 6;characteristic=group 4
tantalum^^chemical element^atomic number 73;chemical symbol Ta^characteristic=atomic number 73;characteristic=chemical symbol Ta;characteristic=period 6;characteristic=group 5
tungsten^^chemical element^atomic number 74;chemical symbol W^characteristic=atomic number 74;characteristic=chemical symbol W;characteristic=period 6;characteristic=group 6
rhenium^^chemical element^atomic number 75;chemical symbol Re^characteristic=atomic number 75;characteristic=chemical symbol Re;characteristic=period 6;characteristic=group 7
osmium^^chemical element^atomic number 76;chemical symbol Os^characteristic=atomic number 76;characteristic=chemical symbol Os;characteristic=period 6;characteristic=group 8
iridium^^chemical element^atomic number 77;chemical symbol Ir^characteristic=atomic number 77;characteristic=chemical symbol Ir;characteristic=period 6;characteristic=group 9
platinum^^chemical element^atomic number 78;chemical symbol Pt^characteristic=atomic number 78;characteristic=chemical symbol Pt;characteristic=period 6;characteristic=group 10
gold^^chemical element^atomic number 79;chemical symbol Au^characteristic=atomic number 79;characteristic=chemical symbol Au;characteristic=period 6;characteristic=group 11
mercury^^chemical element^atomic number 80;chemical symbol Hg^characteristic=atomic number 80;characteristic=chemical symbol Hg;characteristic=period 6;characteristic=group 12
thallium^^chemical element^atomic number 81;chemical symbol Tl^characteristic=atomic number 81;characteristic=chemical symbol Tl;characteristic=period 6;characteristic=group 13
lead^^chemical element^atomic number 82;chemical symbol Pb^characteristic=atomic number 82;characteristic=chemical symbol Pb;characteristic=period 6;characteristic=group 14
bismuth^^chemical element^atomic number 83;chemical symbol Bi^characteristic=atomic number 83;characteristic=chemical symbol Bi;characteristic=period 6;characteristic=group 15
polonium^^chemical element^atomic number 84;chemical symbol Po^characteristic=atomic number 84;characteristic=chemical symbol Po;characteristic=period 6;characteristic=group 16
astatine^^chemical element|halogen^atomic number 85;chemical symbol At^characteristic=atomic number 85;characteristic=chemical symbol At;characteristic=period 6;characteristic=group 17
radon^^chemical element|group 18 element^atomic number 86;chemical symbol Rn^characteristic=atomic number 86;characteristic=chemical symbol Rn;characteristic=period 6;characteristic=group 18
""")
infer=G.infer
