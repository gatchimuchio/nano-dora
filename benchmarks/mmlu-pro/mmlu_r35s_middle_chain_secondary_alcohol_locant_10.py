# SPDX-License-Identifier: Apache-2.0
"""Typed middle chain secondary alcohol locant 10 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("middle_chain_secondary_alcohol_locant_10_r35", """
heneicosan-10-ol^^organic molecular identity^molecular formula C21H44O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C21H44O;component=hydroxyl group;characteristic=secondary alcohol
docosan-10-ol^^organic molecular identity^molecular formula C22H46O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C22H46O;component=hydroxyl group;characteristic=secondary alcohol
tricosan-10-ol^^organic molecular identity^molecular formula C23H48O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C23H48O;component=hydroxyl group;characteristic=secondary alcohol
tetracosan-10-ol^^organic molecular identity^molecular formula C24H50O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C24H50O;component=hydroxyl group;characteristic=secondary alcohol
pentacosan-10-ol^^organic molecular identity^molecular formula C25H52O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C25H52O;component=hydroxyl group;characteristic=secondary alcohol
hexacosan-10-ol^^organic molecular identity^molecular formula C26H54O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C26H54O;component=hydroxyl group;characteristic=secondary alcohol
heptacosan-10-ol^^organic molecular identity^molecular formula C27H56O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C27H56O;component=hydroxyl group;characteristic=secondary alcohol
octacosan-10-ol^^organic molecular identity^molecular formula C28H58O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C28H58O;component=hydroxyl group;characteristic=secondary alcohol
nonacosan-10-ol^^organic molecular identity^molecular formula C29H60O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C29H60O;component=hydroxyl group;characteristic=secondary alcohol
triacontan-10-ol^^organic molecular identity^molecular formula C30H62O;saturated unbranched alcohol with hydroxyl at carbon 10^characteristic=molecular formula C30H62O;component=hydroxyl group;characteristic=secondary alcohol
""")
infer=G.infer
