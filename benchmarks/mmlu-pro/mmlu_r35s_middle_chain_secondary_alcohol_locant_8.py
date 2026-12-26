# SPDX-License-Identifier: Apache-2.0
"""Typed middle chain secondary alcohol locant 8 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("middle_chain_secondary_alcohol_locant_8_r35", """
heptadecan-8-ol^^organic molecular identity^molecular formula C17H36O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C17H36O;component=hydroxyl group;characteristic=secondary alcohol
octadecan-8-ol^^organic molecular identity^molecular formula C18H38O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C18H38O;component=hydroxyl group;characteristic=secondary alcohol
nonadecan-8-ol^^organic molecular identity^molecular formula C19H40O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C19H40O;component=hydroxyl group;characteristic=secondary alcohol
eicosan-8-ol^^organic molecular identity^molecular formula C20H42O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C20H42O;component=hydroxyl group;characteristic=secondary alcohol
heneicosan-8-ol^^organic molecular identity^molecular formula C21H44O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C21H44O;component=hydroxyl group;characteristic=secondary alcohol
docosan-8-ol^^organic molecular identity^molecular formula C22H46O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C22H46O;component=hydroxyl group;characteristic=secondary alcohol
tricosan-8-ol^^organic molecular identity^molecular formula C23H48O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C23H48O;component=hydroxyl group;characteristic=secondary alcohol
tetracosan-8-ol^^organic molecular identity^molecular formula C24H50O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C24H50O;component=hydroxyl group;characteristic=secondary alcohol
pentacosan-8-ol^^organic molecular identity^molecular formula C25H52O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C25H52O;component=hydroxyl group;characteristic=secondary alcohol
hexacosan-8-ol^^organic molecular identity^molecular formula C26H54O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C26H54O;component=hydroxyl group;characteristic=secondary alcohol
heptacosan-8-ol^^organic molecular identity^molecular formula C27H56O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C27H56O;component=hydroxyl group;characteristic=secondary alcohol
octacosan-8-ol^^organic molecular identity^molecular formula C28H58O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C28H58O;component=hydroxyl group;characteristic=secondary alcohol
nonacosan-8-ol^^organic molecular identity^molecular formula C29H60O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C29H60O;component=hydroxyl group;characteristic=secondary alcohol
triacontan-8-ol^^organic molecular identity^molecular formula C30H62O;saturated unbranched alcohol with hydroxyl at carbon 8^characteristic=molecular formula C30H62O;component=hydroxyl group;characteristic=secondary alcohol
""")
infer=G.infer
