# SPDX-License-Identifier: Apache-2.0
"""Typed branched methyl alkane locant 5 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("branched_methyl_alkane_locant_5_r35", """
5-methylundecane^^organic molecular identity^molecular formula C12H26;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C12H26;component=methyl branch;characteristic=branched alkane
5-methyldodecane^^organic molecular identity^molecular formula C13H28;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C13H28;component=methyl branch;characteristic=branched alkane
5-methyltridecane^^organic molecular identity^molecular formula C14H30;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C14H30;component=methyl branch;characteristic=branched alkane
5-methyltetradecane^^organic molecular identity^molecular formula C15H32;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C15H32;component=methyl branch;characteristic=branched alkane
5-methylpentadecane^^organic molecular identity^molecular formula C16H34;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C16H34;component=methyl branch;characteristic=branched alkane
5-methylhexadecane^^organic molecular identity^molecular formula C17H36;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C17H36;component=methyl branch;characteristic=branched alkane
5-methylheptadecane^^organic molecular identity^molecular formula C18H38;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C18H38;component=methyl branch;characteristic=branched alkane
5-methyloctadecane^^organic molecular identity^molecular formula C19H40;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C19H40;component=methyl branch;characteristic=branched alkane
5-methylnonadecane^^organic molecular identity^molecular formula C20H42;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C20H42;component=methyl branch;characteristic=branched alkane
5-methyleicosane^^organic molecular identity^molecular formula C21H44;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C21H44;component=methyl branch;characteristic=branched alkane
5-methylheneicosane^^organic molecular identity^molecular formula C22H46;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C22H46;component=methyl branch;characteristic=branched alkane
5-methyldocosane^^organic molecular identity^molecular formula C23H48;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C23H48;component=methyl branch;characteristic=branched alkane
5-methyltricosane^^organic molecular identity^molecular formula C24H50;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C24H50;component=methyl branch;characteristic=branched alkane
5-methyltetracosane^^organic molecular identity^molecular formula C25H52;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C25H52;component=methyl branch;characteristic=branched alkane
5-methylpentacosane^^organic molecular identity^molecular formula C26H54;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C26H54;component=methyl branch;characteristic=branched alkane
5-methylhexacosane^^organic molecular identity^molecular formula C27H56;acyclic saturated chain with single methyl substituent located at backbone carbon 5^characteristic=molecular formula C27H56;component=methyl branch;characteristic=branched alkane
""")
infer=G.infer
