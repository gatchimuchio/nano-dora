# SPDX-License-Identifier: Apache-2.0
"""Periodic element identities and explicit group/period relations."""
from mmlu_r30s_common import make_graph
G=make_graph("elements_through_period_5_r32","""
rubidium^^chemical element|alkali metal^atomic number 37;chemical symbol Rb^characteristic=atomic number 37;characteristic=chemical symbol Rb;characteristic=period 5;characteristic=group 1
strontium^^chemical element|alkaline earth metal^atomic number 38;chemical symbol Sr^characteristic=atomic number 38;characteristic=chemical symbol Sr;characteristic=period 5;characteristic=group 2
yttrium^^chemical element^atomic number 39;chemical symbol Y^characteristic=atomic number 39;characteristic=chemical symbol Y;characteristic=period 5;characteristic=group 3
zirconium^^chemical element^atomic number 40;chemical symbol Zr^characteristic=atomic number 40;characteristic=chemical symbol Zr;characteristic=period 5;characteristic=group 4
niobium^^chemical element^atomic number 41;chemical symbol Nb^characteristic=atomic number 41;characteristic=chemical symbol Nb;characteristic=period 5;characteristic=group 5
molybdenum^^chemical element^atomic number 42;chemical symbol Mo^characteristic=atomic number 42;characteristic=chemical symbol Mo;characteristic=period 5;characteristic=group 6
technetium^^chemical element^atomic number 43;chemical symbol Tc^characteristic=atomic number 43;characteristic=chemical symbol Tc;characteristic=period 5;characteristic=group 7
ruthenium^^chemical element^atomic number 44;chemical symbol Ru^characteristic=atomic number 44;characteristic=chemical symbol Ru;characteristic=period 5;characteristic=group 8
rhodium^^chemical element^atomic number 45;chemical symbol Rh^characteristic=atomic number 45;characteristic=chemical symbol Rh;characteristic=period 5;characteristic=group 9
palladium^^chemical element^atomic number 46;chemical symbol Pd^characteristic=atomic number 46;characteristic=chemical symbol Pd;characteristic=period 5;characteristic=group 10
silver^^chemical element^atomic number 47;chemical symbol Ag^characteristic=atomic number 47;characteristic=chemical symbol Ag;characteristic=period 5;characteristic=group 11
cadmium^^chemical element^atomic number 48;chemical symbol Cd^characteristic=atomic number 48;characteristic=chemical symbol Cd;characteristic=period 5;characteristic=group 12
indium^^chemical element^atomic number 49;chemical symbol In^characteristic=atomic number 49;characteristic=chemical symbol In;characteristic=period 5;characteristic=group 13
tin^^chemical element^atomic number 50;chemical symbol Sn^characteristic=atomic number 50;characteristic=chemical symbol Sn;characteristic=period 5;characteristic=group 14
antimony^^chemical element^atomic number 51;chemical symbol Sb^characteristic=atomic number 51;characteristic=chemical symbol Sb;characteristic=period 5;characteristic=group 15
tellurium^^chemical element^atomic number 52;chemical symbol Te^characteristic=atomic number 52;characteristic=chemical symbol Te;characteristic=period 5;characteristic=group 16
iodine^^chemical element|halogen^atomic number 53;chemical symbol I^characteristic=atomic number 53;characteristic=chemical symbol I;characteristic=period 5;characteristic=group 17
xenon^^chemical element|group 18 element^atomic number 54;chemical symbol Xe^characteristic=atomic number 54;characteristic=chemical symbol Xe;characteristic=period 5;characteristic=group 18
""")
infer=G.infer
