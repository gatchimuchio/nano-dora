# SPDX-License-Identifier: Apache-2.0
"""Typed middle chain secondary alcohol locant 9 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("middle_chain_secondary_alcohol_locant_9_r35", """
nonadecan-9-ol^^organic molecular identity^molecular formula C19H40O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C19H40O;component=hydroxyl group;characteristic=secondary alcohol
eicosan-9-ol^^organic molecular identity^molecular formula C20H42O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C20H42O;component=hydroxyl group;characteristic=secondary alcohol
heneicosan-9-ol^^organic molecular identity^molecular formula C21H44O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C21H44O;component=hydroxyl group;characteristic=secondary alcohol
docosan-9-ol^^organic molecular identity^molecular formula C22H46O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C22H46O;component=hydroxyl group;characteristic=secondary alcohol
tricosan-9-ol^^organic molecular identity^molecular formula C23H48O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C23H48O;component=hydroxyl group;characteristic=secondary alcohol
tetracosan-9-ol^^organic molecular identity^molecular formula C24H50O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C24H50O;component=hydroxyl group;characteristic=secondary alcohol
pentacosan-9-ol^^organic molecular identity^molecular formula C25H52O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C25H52O;component=hydroxyl group;characteristic=secondary alcohol
hexacosan-9-ol^^organic molecular identity^molecular formula C26H54O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C26H54O;component=hydroxyl group;characteristic=secondary alcohol
heptacosan-9-ol^^organic molecular identity^molecular formula C27H56O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C27H56O;component=hydroxyl group;characteristic=secondary alcohol
octacosan-9-ol^^organic molecular identity^molecular formula C28H58O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C28H58O;component=hydroxyl group;characteristic=secondary alcohol
nonacosan-9-ol^^organic molecular identity^molecular formula C29H60O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C29H60O;component=hydroxyl group;characteristic=secondary alcohol
triacontan-9-ol^^organic molecular identity^molecular formula C30H62O;saturated unbranched alcohol with hydroxyl at carbon 9^characteristic=molecular formula C30H62O;component=hydroxyl group;characteristic=secondary alcohol
""")
infer=G.infer
