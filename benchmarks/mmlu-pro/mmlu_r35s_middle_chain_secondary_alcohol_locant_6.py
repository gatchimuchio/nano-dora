# SPDX-License-Identifier: Apache-2.0
"""Typed middle chain secondary alcohol locant 6 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("middle_chain_secondary_alcohol_locant_6_r35", """
tridecan-6-ol^^organic molecular identity^molecular formula C13H28O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C13H28O;component=hydroxyl group;characteristic=secondary alcohol
tetradecan-6-ol^^organic molecular identity^molecular formula C14H30O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C14H30O;component=hydroxyl group;characteristic=secondary alcohol
pentadecan-6-ol^^organic molecular identity^molecular formula C15H32O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C15H32O;component=hydroxyl group;characteristic=secondary alcohol
hexadecan-6-ol^^organic molecular identity^molecular formula C16H34O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C16H34O;component=hydroxyl group;characteristic=secondary alcohol
heptadecan-6-ol^^organic molecular identity^molecular formula C17H36O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C17H36O;component=hydroxyl group;characteristic=secondary alcohol
octadecan-6-ol^^organic molecular identity^molecular formula C18H38O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C18H38O;component=hydroxyl group;characteristic=secondary alcohol
nonadecan-6-ol^^organic molecular identity^molecular formula C19H40O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C19H40O;component=hydroxyl group;characteristic=secondary alcohol
eicosan-6-ol^^organic molecular identity^molecular formula C20H42O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C20H42O;component=hydroxyl group;characteristic=secondary alcohol
heneicosan-6-ol^^organic molecular identity^molecular formula C21H44O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C21H44O;component=hydroxyl group;characteristic=secondary alcohol
docosan-6-ol^^organic molecular identity^molecular formula C22H46O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C22H46O;component=hydroxyl group;characteristic=secondary alcohol
tricosan-6-ol^^organic molecular identity^molecular formula C23H48O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C23H48O;component=hydroxyl group;characteristic=secondary alcohol
tetracosan-6-ol^^organic molecular identity^molecular formula C24H50O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C24H50O;component=hydroxyl group;characteristic=secondary alcohol
pentacosan-6-ol^^organic molecular identity^molecular formula C25H52O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C25H52O;component=hydroxyl group;characteristic=secondary alcohol
hexacosan-6-ol^^organic molecular identity^molecular formula C26H54O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C26H54O;component=hydroxyl group;characteristic=secondary alcohol
heptacosan-6-ol^^organic molecular identity^molecular formula C27H56O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C27H56O;component=hydroxyl group;characteristic=secondary alcohol
octacosan-6-ol^^organic molecular identity^molecular formula C28H58O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C28H58O;component=hydroxyl group;characteristic=secondary alcohol
nonacosan-6-ol^^organic molecular identity^molecular formula C29H60O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C29H60O;component=hydroxyl group;characteristic=secondary alcohol
triacontan-6-ol^^organic molecular identity^molecular formula C30H62O;saturated unbranched alcohol with hydroxyl at carbon 6^characteristic=molecular formula C30H62O;component=hydroxyl group;characteristic=secondary alcohol
""")
infer=G.infer
