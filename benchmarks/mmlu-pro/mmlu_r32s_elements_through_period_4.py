# SPDX-License-Identifier: Apache-2.0
"""Periodic element identities and explicit group/period relations."""
from mmlu_r30s_common import make_graph
G=make_graph("elements_through_period_4_r32","""
potassium^^chemical element|alkali metal^atomic number 19;chemical symbol K^characteristic=atomic number 19;characteristic=chemical symbol K;characteristic=period 4;characteristic=group 1
calcium^^chemical element|alkaline earth metal^atomic number 20;chemical symbol Ca^characteristic=atomic number 20;characteristic=chemical symbol Ca;characteristic=period 4;characteristic=group 2
scandium^^chemical element^atomic number 21;chemical symbol Sc^characteristic=atomic number 21;characteristic=chemical symbol Sc;characteristic=period 4;characteristic=group 3
titanium^^chemical element^atomic number 22;chemical symbol Ti^characteristic=atomic number 22;characteristic=chemical symbol Ti;characteristic=period 4;characteristic=group 4
vanadium^^chemical element^atomic number 23;chemical symbol V^characteristic=atomic number 23;characteristic=chemical symbol V;characteristic=period 4;characteristic=group 5
chromium^^chemical element^atomic number 24;chemical symbol Cr^characteristic=atomic number 24;characteristic=chemical symbol Cr;characteristic=period 4;characteristic=group 6
manganese^^chemical element^atomic number 25;chemical symbol Mn^characteristic=atomic number 25;characteristic=chemical symbol Mn;characteristic=period 4;characteristic=group 7
iron^^chemical element^atomic number 26;chemical symbol Fe^characteristic=atomic number 26;characteristic=chemical symbol Fe;characteristic=period 4;characteristic=group 8
cobalt^^chemical element^atomic number 27;chemical symbol Co^characteristic=atomic number 27;characteristic=chemical symbol Co;characteristic=period 4;characteristic=group 9
nickel^^chemical element^atomic number 28;chemical symbol Ni^characteristic=atomic number 28;characteristic=chemical symbol Ni;characteristic=period 4;characteristic=group 10
copper^^chemical element^atomic number 29;chemical symbol Cu^characteristic=atomic number 29;characteristic=chemical symbol Cu;characteristic=period 4;characteristic=group 11
zinc^^chemical element^atomic number 30;chemical symbol Zn^characteristic=atomic number 30;characteristic=chemical symbol Zn;characteristic=period 4;characteristic=group 12
gallium^^chemical element^atomic number 31;chemical symbol Ga^characteristic=atomic number 31;characteristic=chemical symbol Ga;characteristic=period 4;characteristic=group 13
germanium^^chemical element^atomic number 32;chemical symbol Ge^characteristic=atomic number 32;characteristic=chemical symbol Ge;characteristic=period 4;characteristic=group 14
arsenic^^chemical element^atomic number 33;chemical symbol As^characteristic=atomic number 33;characteristic=chemical symbol As;characteristic=period 4;characteristic=group 15
selenium^^chemical element^atomic number 34;chemical symbol Se^characteristic=atomic number 34;characteristic=chemical symbol Se;characteristic=period 4;characteristic=group 16
bromine^^chemical element|halogen^atomic number 35;chemical symbol Br^characteristic=atomic number 35;characteristic=chemical symbol Br;characteristic=period 4;characteristic=group 17
krypton^^chemical element|group 18 element^atomic number 36;chemical symbol Kr^characteristic=atomic number 36;characteristic=chemical symbol Kr;characteristic=period 4;characteristic=group 18
""")
infer=G.infer
