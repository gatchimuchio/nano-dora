# SPDX-License-Identifier: Apache-2.0
"""Typed interior ketones 4 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("interior_ketones_4_r34","""
heptan-4-one^^organic molecular identity^molecular formula C7H14O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C7H14O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
octan-4-one^^organic molecular identity^molecular formula C8H16O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C8H16O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
nonan-4-one^^organic molecular identity^molecular formula C9H18O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C9H18O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
decan-4-one^^organic molecular identity^molecular formula C10H20O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C10H20O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
undecan-4-one^^organic molecular identity^molecular formula C11H22O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C11H22O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
dodecan-4-one^^organic molecular identity^molecular formula C12H24O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C12H24O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
tridecan-4-one^^organic molecular identity^molecular formula C13H26O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C13H26O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
tetradecan-4-one^^organic molecular identity^molecular formula C14H28O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C14H28O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
pentadecan-4-one^^organic molecular identity^molecular formula C15H30O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C15H30O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
hexadecan-4-one^^organic molecular identity^molecular formula C16H32O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C16H32O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
heptadecan-4-one^^organic molecular identity^molecular formula C17H34O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C17H34O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
octadecan-4-one^^organic molecular identity^molecular formula C18H36O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C18H36O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
nonadecan-4-one^^organic molecular identity^molecular formula C19H38O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C19H38O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
eicosan-4-one^^organic molecular identity^molecular formula C20H40O;straight carbon skeleton with ketone carbonyl on carbon 4^characteristic=molecular formula C20H40O;characteristic=straight carbon skeleton with ketone carbonyl on carbon 4;component=ketone carbonyl
""")
infer=G.infer
