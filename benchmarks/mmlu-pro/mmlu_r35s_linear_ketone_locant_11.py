# SPDX-License-Identifier: Apache-2.0
"""Typed linear ketone locant 11 identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("linear_ketone_locant_11_r35", """
heneicosan-11-one^^organic molecular identity^molecular formula C21H42O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C21H42O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
docosan-11-one^^organic molecular identity^molecular formula C22H44O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C22H44O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tricosan-11-one^^organic molecular identity^molecular formula C23H46O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C23H46O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
tetracosan-11-one^^organic molecular identity^molecular formula C24H48O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C24H48O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
pentacosan-11-one^^organic molecular identity^molecular formula C25H50O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C25H50O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
hexacosan-11-one^^organic molecular identity^molecular formula C26H52O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C26H52O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
heptacosan-11-one^^organic molecular identity^molecular formula C27H54O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C27H54O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
octacosan-11-one^^organic molecular identity^molecular formula C28H56O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C28H56O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
nonacosan-11-one^^organic molecular identity^molecular formula C29H58O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C29H58O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
triacontan-11-one^^organic molecular identity^molecular formula C30H60O;linear acyclic ketone with carbonyl position 11^characteristic=molecular formula C30H60O;component=ketone carbonyl group;characteristic=unbranched saturated ketone
""")
infer=G.infer
