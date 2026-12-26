# SPDX-License-Identifier: Apache-2.0
"""Typed secondary alcohols 4 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("secondary_alcohols_4_r34","""
heptan-4-ol^^organic molecular identity^molecular formula C7H16O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C7H16O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
octan-4-ol^^organic molecular identity^molecular formula C8H18O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C8H18O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
nonan-4-ol^^organic molecular identity^molecular formula C9H20O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C9H20O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
decan-4-ol^^organic molecular identity^molecular formula C10H22O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C10H22O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
undecan-4-ol^^organic molecular identity^molecular formula C11H24O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C11H24O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
dodecan-4-ol^^organic molecular identity^molecular formula C12H26O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C12H26O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
tridecan-4-ol^^organic molecular identity^molecular formula C13H28O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C13H28O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
tetradecan-4-ol^^organic molecular identity^molecular formula C14H30O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C14H30O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
pentadecan-4-ol^^organic molecular identity^molecular formula C15H32O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C15H32O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
hexadecan-4-ol^^organic molecular identity^molecular formula C16H34O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C16H34O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
heptadecan-4-ol^^organic molecular identity^molecular formula C17H36O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C17H36O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
octadecan-4-ol^^organic molecular identity^molecular formula C18H38O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C18H38O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
nonadecan-4-ol^^organic molecular identity^molecular formula C19H40O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C19H40O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
eicosan-4-ol^^organic molecular identity^molecular formula C20H42O;straight carbon skeleton with hydroxyl group on carbon 4^characteristic=molecular formula C20H42O;characteristic=straight carbon skeleton with hydroxyl group on carbon 4;component=hydroxyl group
""")
infer=G.infer
