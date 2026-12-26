# SPDX-License-Identifier: Apache-2.0
"""Typed linear ketone locant 6 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("linear_ketone_locant_6_r35", """
undecan-6-one^^organic molecular identity^molecular formula C11H22O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C11H22O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
dodecan-6-one^^organic molecular identity^molecular formula C12H24O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C12H24O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tridecan-6-one^^organic molecular identity^molecular formula C13H26O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C13H26O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tetradecan-6-one^^organic molecular identity^molecular formula C14H28O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C14H28O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
pentadecan-6-one^^organic molecular identity^molecular formula C15H30O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C15H30O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
hexadecan-6-one^^organic molecular identity^molecular formula C16H32O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C16H32O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
heptadecan-6-one^^organic molecular identity^molecular formula C17H34O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C17H34O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
octadecan-6-one^^organic molecular identity^molecular formula C18H36O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C18H36O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
nonadecan-6-one^^organic molecular identity^molecular formula C19H38O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C19H38O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
eicosan-6-one^^organic molecular identity^molecular formula C20H40O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C20H40O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
heneicosan-6-one^^organic molecular identity^molecular formula C21H42O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C21H42O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
docosan-6-one^^organic molecular identity^molecular formula C22H44O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C22H44O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tricosan-6-one^^organic molecular identity^molecular formula C23H46O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C23H46O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tetracosan-6-one^^organic molecular identity^molecular formula C24H48O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C24H48O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
pentacosan-6-one^^organic molecular identity^molecular formula C25H50O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C25H50O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
hexacosan-6-one^^organic molecular identity^molecular formula C26H52O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C26H52O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
heptacosan-6-one^^organic molecular identity^molecular formula C27H54O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C27H54O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
octacosan-6-one^^organic molecular identity^molecular formula C28H56O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C28H56O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
nonacosan-6-one^^organic molecular identity^molecular formula C29H58O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C29H58O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
triacontan-6-one^^organic molecular identity^molecular formula C30H60O;linear acyclic ketone with carbonyl position 6^characteristic=molecular formula C30H60O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
""")
infer=G.infer
