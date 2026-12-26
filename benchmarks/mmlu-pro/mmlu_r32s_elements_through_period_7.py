# SPDX-License-Identifier: Apache-2.0
"""Periodic element identities and explicit group/period relations."""
from mmlu_r30s_common import make_graph
G=make_graph("elements_through_period_7_r32","""
francium^^chemical element|alkali metal^atomic number 87;chemical symbol Fr^characteristic=atomic number 87;characteristic=chemical symbol Fr;characteristic=period 7;characteristic=group 1
radium^^chemical element|alkaline earth metal^atomic number 88;chemical symbol Ra^characteristic=atomic number 88;characteristic=chemical symbol Ra;characteristic=period 7;characteristic=group 2
actinium^^chemical element|actinide^atomic number 89;chemical symbol Ac^characteristic=atomic number 89;characteristic=chemical symbol Ac;characteristic=period 7
thorium^^chemical element|actinide^atomic number 90;chemical symbol Th^characteristic=atomic number 90;characteristic=chemical symbol Th;characteristic=period 7
protactinium^^chemical element|actinide^atomic number 91;chemical symbol Pa^characteristic=atomic number 91;characteristic=chemical symbol Pa;characteristic=period 7
uranium^^chemical element|actinide^atomic number 92;chemical symbol U^characteristic=atomic number 92;characteristic=chemical symbol U;characteristic=period 7
neptunium^^chemical element|actinide^atomic number 93;chemical symbol Np^characteristic=atomic number 93;characteristic=chemical symbol Np;characteristic=period 7
plutonium^^chemical element|actinide^atomic number 94;chemical symbol Pu^characteristic=atomic number 94;characteristic=chemical symbol Pu;characteristic=period 7
americium^^chemical element|actinide^atomic number 95;chemical symbol Am^characteristic=atomic number 95;characteristic=chemical symbol Am;characteristic=period 7
curium^^chemical element|actinide^atomic number 96;chemical symbol Cm^characteristic=atomic number 96;characteristic=chemical symbol Cm;characteristic=period 7
berkelium^^chemical element|actinide^atomic number 97;chemical symbol Bk^characteristic=atomic number 97;characteristic=chemical symbol Bk;characteristic=period 7
californium^^chemical element|actinide^atomic number 98;chemical symbol Cf^characteristic=atomic number 98;characteristic=chemical symbol Cf;characteristic=period 7
einsteinium^^chemical element|actinide^atomic number 99;chemical symbol Es^characteristic=atomic number 99;characteristic=chemical symbol Es;characteristic=period 7
fermium^^chemical element|actinide^atomic number 100;chemical symbol Fm^characteristic=atomic number 100;characteristic=chemical symbol Fm;characteristic=period 7
mendelevium^^chemical element|actinide^atomic number 101;chemical symbol Md^characteristic=atomic number 101;characteristic=chemical symbol Md;characteristic=period 7
nobelium^^chemical element|actinide^atomic number 102;chemical symbol No^characteristic=atomic number 102;characteristic=chemical symbol No;characteristic=period 7
lawrencium^^chemical element|actinide^atomic number 103;chemical symbol Lr^characteristic=atomic number 103;characteristic=chemical symbol Lr;characteristic=period 7
rutherfordium^^chemical element^atomic number 104;chemical symbol Rf^characteristic=atomic number 104;characteristic=chemical symbol Rf;characteristic=period 7;characteristic=group 4
dubnium^^chemical element^atomic number 105;chemical symbol Db^characteristic=atomic number 105;characteristic=chemical symbol Db;characteristic=period 7;characteristic=group 5
seaborgium^^chemical element^atomic number 106;chemical symbol Sg^characteristic=atomic number 106;characteristic=chemical symbol Sg;characteristic=period 7;characteristic=group 6
bohrium^^chemical element^atomic number 107;chemical symbol Bh^characteristic=atomic number 107;characteristic=chemical symbol Bh;characteristic=period 7;characteristic=group 7
hassium^^chemical element^atomic number 108;chemical symbol Hs^characteristic=atomic number 108;characteristic=chemical symbol Hs;characteristic=period 7;characteristic=group 8
meitnerium^^chemical element^atomic number 109;chemical symbol Mt^characteristic=atomic number 109;characteristic=chemical symbol Mt;characteristic=period 7;characteristic=group 9
darmstadtium^^chemical element^atomic number 110;chemical symbol Ds^characteristic=atomic number 110;characteristic=chemical symbol Ds;characteristic=period 7;characteristic=group 10
roentgenium^^chemical element^atomic number 111;chemical symbol Rg^characteristic=atomic number 111;characteristic=chemical symbol Rg;characteristic=period 7;characteristic=group 11
copernicium^^chemical element^atomic number 112;chemical symbol Cn^characteristic=atomic number 112;characteristic=chemical symbol Cn;characteristic=period 7;characteristic=group 12
nihonium^^chemical element^atomic number 113;chemical symbol Nh^characteristic=atomic number 113;characteristic=chemical symbol Nh;characteristic=period 7;characteristic=group 13
flerovium^^chemical element^atomic number 114;chemical symbol Fl^characteristic=atomic number 114;characteristic=chemical symbol Fl;characteristic=period 7;characteristic=group 14
moscovium^^chemical element^atomic number 115;chemical symbol Mc^characteristic=atomic number 115;characteristic=chemical symbol Mc;characteristic=period 7;characteristic=group 15
livermorium^^chemical element^atomic number 116;chemical symbol Lv^characteristic=atomic number 116;characteristic=chemical symbol Lv;characteristic=period 7;characteristic=group 16
tennessine^^chemical element|halogen^atomic number 117;chemical symbol Ts^characteristic=atomic number 117;characteristic=chemical symbol Ts;characteristic=period 7;characteristic=group 17
oganesson^^chemical element|group 18 element^atomic number 118;chemical symbol Og^characteristic=atomic number 118;characteristic=chemical symbol Og;characteristic=period 7;characteristic=group 18
""")
infer=G.infer
