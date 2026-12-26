# SPDX-License-Identifier: Apache-2.0
"""Typed heavy nuclides z71 80 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("heavy_nuclides_z71_80_r34","""
lutetium-175^^isotope^atomic number 71;mass number 175^characteristic=atomic number 71;characteristic=mass number 175;characteristic=neutron number 104;component=71 protons;component=104 neutrons
lutetium-176^^isotope^atomic number 71;mass number 176^characteristic=atomic number 71;characteristic=mass number 176;characteristic=neutron number 105;component=71 protons;component=105 neutrons
hafnium-174^^isotope^atomic number 72;mass number 174^characteristic=atomic number 72;characteristic=mass number 174;characteristic=neutron number 102;component=72 protons;component=102 neutrons
hafnium-176^^isotope^atomic number 72;mass number 176^characteristic=atomic number 72;characteristic=mass number 176;characteristic=neutron number 104;component=72 protons;component=104 neutrons
hafnium-177^^isotope^atomic number 72;mass number 177^characteristic=atomic number 72;characteristic=mass number 177;characteristic=neutron number 105;component=72 protons;component=105 neutrons
hafnium-178^^isotope^atomic number 72;mass number 178^characteristic=atomic number 72;characteristic=mass number 178;characteristic=neutron number 106;component=72 protons;component=106 neutrons
hafnium-179^^isotope^atomic number 72;mass number 179^characteristic=atomic number 72;characteristic=mass number 179;characteristic=neutron number 107;component=72 protons;component=107 neutrons
hafnium-180^^isotope^atomic number 72;mass number 180^characteristic=atomic number 72;characteristic=mass number 180;characteristic=neutron number 108;component=72 protons;component=108 neutrons
tantalum-180^^isotope^atomic number 73;mass number 180^characteristic=atomic number 73;characteristic=mass number 180;characteristic=neutron number 107;component=73 protons;component=107 neutrons
tantalum-181^^isotope^atomic number 73;mass number 181^characteristic=atomic number 73;characteristic=mass number 181;characteristic=neutron number 108;component=73 protons;component=108 neutrons
tungsten-180^^isotope^atomic number 74;mass number 180^characteristic=atomic number 74;characteristic=mass number 180;characteristic=neutron number 106;component=74 protons;component=106 neutrons
tungsten-182^^isotope^atomic number 74;mass number 182^characteristic=atomic number 74;characteristic=mass number 182;characteristic=neutron number 108;component=74 protons;component=108 neutrons
tungsten-183^^isotope^atomic number 74;mass number 183^characteristic=atomic number 74;characteristic=mass number 183;characteristic=neutron number 109;component=74 protons;component=109 neutrons
tungsten-184^^isotope^atomic number 74;mass number 184^characteristic=atomic number 74;characteristic=mass number 184;characteristic=neutron number 110;component=74 protons;component=110 neutrons
tungsten-186^^isotope^atomic number 74;mass number 186^characteristic=atomic number 74;characteristic=mass number 186;characteristic=neutron number 112;component=74 protons;component=112 neutrons
rhenium-185^^isotope^atomic number 75;mass number 185^characteristic=atomic number 75;characteristic=mass number 185;characteristic=neutron number 110;component=75 protons;component=110 neutrons
rhenium-187^^isotope^atomic number 75;mass number 187^characteristic=atomic number 75;characteristic=mass number 187;characteristic=neutron number 112;component=75 protons;component=112 neutrons
osmium-184^^isotope^atomic number 76;mass number 184^characteristic=atomic number 76;characteristic=mass number 184;characteristic=neutron number 108;component=76 protons;component=108 neutrons
osmium-186^^isotope^atomic number 76;mass number 186^characteristic=atomic number 76;characteristic=mass number 186;characteristic=neutron number 110;component=76 protons;component=110 neutrons
osmium-187^^isotope^atomic number 76;mass number 187^characteristic=atomic number 76;characteristic=mass number 187;characteristic=neutron number 111;component=76 protons;component=111 neutrons
osmium-188^^isotope^atomic number 76;mass number 188^characteristic=atomic number 76;characteristic=mass number 188;characteristic=neutron number 112;component=76 protons;component=112 neutrons
osmium-189^^isotope^atomic number 76;mass number 189^characteristic=atomic number 76;characteristic=mass number 189;characteristic=neutron number 113;component=76 protons;component=113 neutrons
osmium-190^^isotope^atomic number 76;mass number 190^characteristic=atomic number 76;characteristic=mass number 190;characteristic=neutron number 114;component=76 protons;component=114 neutrons
osmium-192^^isotope^atomic number 76;mass number 192^characteristic=atomic number 76;characteristic=mass number 192;characteristic=neutron number 116;component=76 protons;component=116 neutrons
iridium-191^^isotope^atomic number 77;mass number 191^characteristic=atomic number 77;characteristic=mass number 191;characteristic=neutron number 114;component=77 protons;component=114 neutrons
iridium-193^^isotope^atomic number 77;mass number 193^characteristic=atomic number 77;characteristic=mass number 193;characteristic=neutron number 116;component=77 protons;component=116 neutrons
platinum-190^^isotope^atomic number 78;mass number 190^characteristic=atomic number 78;characteristic=mass number 190;characteristic=neutron number 112;component=78 protons;component=112 neutrons
platinum-192^^isotope^atomic number 78;mass number 192^characteristic=atomic number 78;characteristic=mass number 192;characteristic=neutron number 114;component=78 protons;component=114 neutrons
platinum-194^^isotope^atomic number 78;mass number 194^characteristic=atomic number 78;characteristic=mass number 194;characteristic=neutron number 116;component=78 protons;component=116 neutrons
platinum-195^^isotope^atomic number 78;mass number 195^characteristic=atomic number 78;characteristic=mass number 195;characteristic=neutron number 117;component=78 protons;component=117 neutrons
platinum-196^^isotope^atomic number 78;mass number 196^characteristic=atomic number 78;characteristic=mass number 196;characteristic=neutron number 118;component=78 protons;component=118 neutrons
platinum-198^^isotope^atomic number 78;mass number 198^characteristic=atomic number 78;characteristic=mass number 198;characteristic=neutron number 120;component=78 protons;component=120 neutrons
gold-197^^isotope^atomic number 79;mass number 197^characteristic=atomic number 79;characteristic=mass number 197;characteristic=neutron number 118;component=79 protons;component=118 neutrons
mercury-196^^isotope^atomic number 80;mass number 196^characteristic=atomic number 80;characteristic=mass number 196;characteristic=neutron number 116;component=80 protons;component=116 neutrons
mercury-198^^isotope^atomic number 80;mass number 198^characteristic=atomic number 80;characteristic=mass number 198;characteristic=neutron number 118;component=80 protons;component=118 neutrons
mercury-199^^isotope^atomic number 80;mass number 199^characteristic=atomic number 80;characteristic=mass number 199;characteristic=neutron number 119;component=80 protons;component=119 neutrons
mercury-200^^isotope^atomic number 80;mass number 200^characteristic=atomic number 80;characteristic=mass number 200;characteristic=neutron number 120;component=80 protons;component=120 neutrons
mercury-201^^isotope^atomic number 80;mass number 201^characteristic=atomic number 80;characteristic=mass number 201;characteristic=neutron number 121;component=80 protons;component=121 neutrons
mercury-202^^isotope^atomic number 80;mass number 202^characteristic=atomic number 80;characteristic=mass number 202;characteristic=neutron number 122;component=80 protons;component=122 neutrons
mercury-204^^isotope^atomic number 80;mass number 204^characteristic=atomic number 80;characteristic=mass number 204;characteristic=neutron number 124;component=80 protons;component=124 neutrons
""")
infer=G.infer
