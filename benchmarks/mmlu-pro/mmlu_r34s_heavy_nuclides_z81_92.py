# SPDX-License-Identifier: Apache-2.0
"""Typed heavy nuclides z81 92 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("heavy_nuclides_z81_92_r34","""
thallium-203^^isotope^atomic number 81;mass number 203^characteristic=atomic number 81;characteristic=mass number 203;characteristic=neutron number 122;component=81 protons;component=122 neutrons
thallium-205^^isotope^atomic number 81;mass number 205^characteristic=atomic number 81;characteristic=mass number 205;characteristic=neutron number 124;component=81 protons;component=124 neutrons
lead-204^^isotope^atomic number 82;mass number 204^characteristic=atomic number 82;characteristic=mass number 204;characteristic=neutron number 122;component=82 protons;component=122 neutrons
lead-206^^isotope^atomic number 82;mass number 206^characteristic=atomic number 82;characteristic=mass number 206;characteristic=neutron number 124;component=82 protons;component=124 neutrons
lead-207^^isotope^atomic number 82;mass number 207^characteristic=atomic number 82;characteristic=mass number 207;characteristic=neutron number 125;component=82 protons;component=125 neutrons
lead-208^^isotope^atomic number 82;mass number 208^characteristic=atomic number 82;characteristic=mass number 208;characteristic=neutron number 126;component=82 protons;component=126 neutrons
lead-210^^isotope^atomic number 82;mass number 210^characteristic=atomic number 82;characteristic=mass number 210;characteristic=neutron number 128;component=82 protons;component=128 neutrons
bismuth-209^^isotope^atomic number 83;mass number 209^characteristic=atomic number 83;characteristic=mass number 209;characteristic=neutron number 126;component=83 protons;component=126 neutrons
polonium-210^^isotope^atomic number 84;mass number 210^characteristic=atomic number 84;characteristic=mass number 210;characteristic=neutron number 126;component=84 protons;component=126 neutrons
astatine-211^^isotope^atomic number 85;mass number 211^characteristic=atomic number 85;characteristic=mass number 211;characteristic=neutron number 126;component=85 protons;component=126 neutrons
radon-222^^isotope^atomic number 86;mass number 222^characteristic=atomic number 86;characteristic=mass number 222;characteristic=neutron number 136;component=86 protons;component=136 neutrons
francium-223^^isotope^atomic number 87;mass number 223^characteristic=atomic number 87;characteristic=mass number 223;characteristic=neutron number 136;component=87 protons;component=136 neutrons
radium-226^^isotope^atomic number 88;mass number 226^characteristic=atomic number 88;characteristic=mass number 226;characteristic=neutron number 138;component=88 protons;component=138 neutrons
radium-228^^isotope^atomic number 88;mass number 228^characteristic=atomic number 88;characteristic=mass number 228;characteristic=neutron number 140;component=88 protons;component=140 neutrons
actinium-227^^isotope^atomic number 89;mass number 227^characteristic=atomic number 89;characteristic=mass number 227;characteristic=neutron number 138;component=89 protons;component=138 neutrons
thorium-230^^isotope^atomic number 90;mass number 230^characteristic=atomic number 90;characteristic=mass number 230;characteristic=neutron number 140;component=90 protons;component=140 neutrons
thorium-232^^isotope^atomic number 90;mass number 232^characteristic=atomic number 90;characteristic=mass number 232;characteristic=neutron number 142;component=90 protons;component=142 neutrons
protactinium-231^^isotope^atomic number 91;mass number 231^characteristic=atomic number 91;characteristic=mass number 231;characteristic=neutron number 140;component=91 protons;component=140 neutrons
uranium-234^^isotope^atomic number 92;mass number 234^characteristic=atomic number 92;characteristic=mass number 234;characteristic=neutron number 142;component=92 protons;component=142 neutrons
uranium-235^^isotope^atomic number 92;mass number 235^characteristic=atomic number 92;characteristic=mass number 235;characteristic=neutron number 143;component=92 protons;component=143 neutrons
uranium-238^^isotope^atomic number 92;mass number 238^characteristic=atomic number 92;characteristic=mass number 238;characteristic=neutron number 146;component=92 protons;component=146 neutrons
""")
infer=G.infer
