# SPDX-License-Identifier: Apache-2.0
"""Typed heavy nuclides z61 70 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("heavy_nuclides_z61_70_2_r34","""
ytterbium-176^^isotope^atomic number 70;mass number 176^characteristic=atomic number 70;characteristic=mass number 176;characteristic=neutron number 106;component=70 protons;component=106 neutrons
""")
infer=G.infer
