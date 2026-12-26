# SPDX-License-Identifier: Apache-2.0
"""Typed interior ketones 5 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("interior_ketones_5_r34","""
nonan-5-one^^organic molecular identity^molecular formula C9H18O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C9H18O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
decan-5-one^^organic molecular identity^molecular formula C10H20O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C10H20O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
undecan-5-one^^organic molecular identity^molecular formula C11H22O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C11H22O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
dodecan-5-one^^organic molecular identity^molecular formula C12H24O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C12H24O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
tridecan-5-one^^organic molecular identity^molecular formula C13H26O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C13H26O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
tetradecan-5-one^^organic molecular identity^molecular formula C14H28O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C14H28O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
pentadecan-5-one^^organic molecular identity^molecular formula C15H30O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C15H30O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
hexadecan-5-one^^organic molecular identity^molecular formula C16H32O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C16H32O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
heptadecan-5-one^^organic molecular identity^molecular formula C17H34O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C17H34O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
octadecan-5-one^^organic molecular identity^molecular formula C18H36O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C18H36O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
nonadecan-5-one^^organic molecular identity^molecular formula C19H38O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C19H38O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
eicosan-5-one^^organic molecular identity^molecular formula C20H40O;straight carbon skeleton with ketone carbonyl on carbon 5^characteristic=molecular formula C20H40O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 5;component=ketone carbonyl
""")
infer=G.infer
