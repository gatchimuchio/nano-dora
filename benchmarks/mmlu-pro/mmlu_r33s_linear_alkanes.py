# SPDX-License-Identifier: Apache-2.0
"""Independent homologous-series molecular identities and structural functional groups."""
from mmlu_r30s_common import make_graph
G=make_graph("linear_alkanes_r33","""
nonane^^organic homologue^molecular formula C9H20;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C9H20;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
decane^^organic homologue^molecular formula C10H22;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C10H22;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
undecane^^organic homologue^molecular formula C11H24;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C11H24;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
dodecane^^organic homologue^molecular formula C12H26;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C12H26;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
tridecane^^organic homologue^molecular formula C13H28;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C13H28;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
tetradecane^^organic homologue^molecular formula C14H30;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C14H30;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
pentadecane^^organic homologue^molecular formula C15H32;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C15H32;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
hexadecane^^organic homologue^molecular formula C16H34;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C16H34;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
heptadecane^^organic homologue^molecular formula C17H36;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C17H36;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
octadecane^^organic homologue^molecular formula C18H38;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C18H38;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
nonadecane^^organic homologue^molecular formula C19H40;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C19H40;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
eicosane^^organic homologue^molecular formula C20H42;unbranched carbon skeleton acyclic saturated hydrocarbon^characteristic=molecular formula C20H42;characteristic=unbranched carbon skeleton acyclic saturated hydrocarbon;component=acyclic saturated hydrocarbon
""")
infer=G.infer
