# SPDX-License-Identifier: Apache-2.0
"""Typed linear ketone locant 12 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("linear_ketone_locant_12_r35", """
tricosan-12-one^^organic molecular identity^molecular formula C23H46O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C23H46O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tetracosan-12-one^^organic molecular identity^molecular formula C24H48O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C24H48O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
pentacosan-12-one^^organic molecular identity^molecular formula C25H50O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C25H50O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
hexacosan-12-one^^organic molecular identity^molecular formula C26H52O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C26H52O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
heptacosan-12-one^^organic molecular identity^molecular formula C27H54O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C27H54O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
octacosan-12-one^^organic molecular identity^molecular formula C28H56O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C28H56O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
nonacosan-12-one^^organic molecular identity^molecular formula C29H58O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C29H58O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
triacontan-12-one^^organic molecular identity^molecular formula C30H60O;linear acyclic ketone with carbonyl position 12^characteristic=molecular formula C30H60O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
""")
infer=G.infer
