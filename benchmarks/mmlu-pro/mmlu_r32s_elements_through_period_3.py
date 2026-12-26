# SPDX-License-Identifier: Apache-2.0
"""Periodic element identities and explicit group/period relations."""
from mmlu_r30s_common import make_graph
G=make_graph("elements_through_period_3_r32","""
hydrogen^^chemical element^atomic number 1;chemical symbol H^characteristic=atomic number 1;characteristic=chemical symbol H;characteristic=period 1;characteristic=group 1
helium^^chemical element|group 18 element^atomic number 2;chemical symbol He^characteristic=atomic number 2;characteristic=chemical symbol He;characteristic=period 1;characteristic=group 18
lithium^^chemical element|alkali metal^atomic number 3;chemical symbol Li^characteristic=atomic number 3;characteristic=chemical symbol Li;characteristic=period 2;characteristic=group 1
beryllium^^chemical element|alkaline earth metal^atomic number 4;chemical symbol Be^characteristic=atomic number 4;characteristic=chemical symbol Be;characteristic=period 2;characteristic=group 2
boron^^chemical element^atomic number 5;chemical symbol B^characteristic=atomic number 5;characteristic=chemical symbol B;characteristic=period 2;characteristic=group 13
carbon^^chemical element^atomic number 6;chemical symbol C^characteristic=atomic number 6;characteristic=chemical symbol C;characteristic=period 2;characteristic=group 14
nitrogen^^chemical element^atomic number 7;chemical symbol N^characteristic=atomic number 7;characteristic=chemical symbol N;characteristic=period 2;characteristic=group 15
oxygen^^chemical element^atomic number 8;chemical symbol O^characteristic=atomic number 8;characteristic=chemical symbol O;characteristic=period 2;characteristic=group 16
fluorine^^chemical element|halogen^atomic number 9;chemical symbol F^characteristic=atomic number 9;characteristic=chemical symbol F;characteristic=period 2;characteristic=group 17
neon^^chemical element|group 18 element^atomic number 10;chemical symbol Ne^characteristic=atomic number 10;characteristic=chemical symbol Ne;characteristic=period 2;characteristic=group 18
sodium^^chemical element|alkali metal^atomic number 11;chemical symbol Na^characteristic=atomic number 11;characteristic=chemical symbol Na;characteristic=period 3;characteristic=group 1
magnesium^^chemical element|alkaline earth metal^atomic number 12;chemical symbol Mg^characteristic=atomic number 12;characteristic=chemical symbol Mg;characteristic=period 3;characteristic=group 2
aluminium^aluminum^chemical element^atomic number 13;chemical symbol Al^characteristic=atomic number 13;characteristic=chemical symbol Al;characteristic=period 3;characteristic=group 13
silicon^^chemical element^atomic number 14;chemical symbol Si^characteristic=atomic number 14;characteristic=chemical symbol Si;characteristic=period 3;characteristic=group 14
phosphorus^^chemical element^atomic number 15;chemical symbol P^characteristic=atomic number 15;characteristic=chemical symbol P;characteristic=period 3;characteristic=group 15
sulfur^sulphur^chemical element^atomic number 16;chemical symbol S^characteristic=atomic number 16;characteristic=chemical symbol S;characteristic=period 3;characteristic=group 16
chlorine^^chemical element|halogen^atomic number 17;chemical symbol Cl^characteristic=atomic number 17;characteristic=chemical symbol Cl;characteristic=period 3;characteristic=group 17
argon^^chemical element|group 18 element^atomic number 18;chemical symbol Ar^characteristic=atomic number 18;characteristic=chemical symbol Ar;characteristic=period 3;characteristic=group 18
""")
infer=G.infer
