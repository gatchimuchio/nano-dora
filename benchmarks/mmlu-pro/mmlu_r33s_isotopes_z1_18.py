# SPDX-License-Identifier: Apache-2.0
"""Nuclear identities from atomic number, mass number, and derived neutron count."""
from mmlu_r30s_common import make_graph
G=make_graph("isotopes_z1_18_r33","""
hydrogen-1^^isotope^atomic number 1;mass number 1^characteristic=atomic number 1;characteristic=mass number 1;characteristic=neutron number 0;component=1 protons
hydrogen-2^^isotope^atomic number 1;mass number 2^characteristic=atomic number 1;characteristic=mass number 2;characteristic=neutron number 1;component=1 protons;component=1 neutrons
hydrogen-3^^isotope^atomic number 1;mass number 3^characteristic=atomic number 1;characteristic=mass number 3;characteristic=neutron number 2;component=1 protons;component=2 neutrons
helium-3^^isotope^atomic number 2;mass number 3^characteristic=atomic number 2;characteristic=mass number 3;characteristic=neutron number 1;component=2 protons;component=1 neutrons
helium-4^^isotope^atomic number 2;mass number 4^characteristic=atomic number 2;characteristic=mass number 4;characteristic=neutron number 2;component=2 protons;component=2 neutrons
lithium-6^^isotope^atomic number 3;mass number 6^characteristic=atomic number 3;characteristic=mass number 6;characteristic=neutron number 3;component=3 protons;component=3 neutrons
lithium-7^^isotope^atomic number 3;mass number 7^characteristic=atomic number 3;characteristic=mass number 7;characteristic=neutron number 4;component=3 protons;component=4 neutrons
beryllium-9^^isotope^atomic number 4;mass number 9^characteristic=atomic number 4;characteristic=mass number 9;characteristic=neutron number 5;component=4 protons;component=5 neutrons
boron-10^^isotope^atomic number 5;mass number 10^characteristic=atomic number 5;characteristic=mass number 10;characteristic=neutron number 5;component=5 protons;component=5 neutrons
boron-11^^isotope^atomic number 5;mass number 11^characteristic=atomic number 5;characteristic=mass number 11;characteristic=neutron number 6;component=5 protons;component=6 neutrons
carbon-12^^isotope^atomic number 6;mass number 12^characteristic=atomic number 6;characteristic=mass number 12;characteristic=neutron number 6;component=6 protons;component=6 neutrons
carbon-13^^isotope^atomic number 6;mass number 13^characteristic=atomic number 6;characteristic=mass number 13;characteristic=neutron number 7;component=6 protons;component=7 neutrons
carbon-14^^isotope^atomic number 6;mass number 14^characteristic=atomic number 6;characteristic=mass number 14;characteristic=neutron number 8;component=6 protons;component=8 neutrons
nitrogen-14^^isotope^atomic number 7;mass number 14^characteristic=atomic number 7;characteristic=mass number 14;characteristic=neutron number 7;component=7 protons;component=7 neutrons
nitrogen-15^^isotope^atomic number 7;mass number 15^characteristic=atomic number 7;characteristic=mass number 15;characteristic=neutron number 8;component=7 protons;component=8 neutrons
oxygen-16^^isotope^atomic number 8;mass number 16^characteristic=atomic number 8;characteristic=mass number 16;characteristic=neutron number 8;component=8 protons;component=8 neutrons
oxygen-17^^isotope^atomic number 8;mass number 17^characteristic=atomic number 8;characteristic=mass number 17;characteristic=neutron number 9;component=8 protons;component=9 neutrons
oxygen-18^^isotope^atomic number 8;mass number 18^characteristic=atomic number 8;characteristic=mass number 18;characteristic=neutron number 10;component=8 protons;component=10 neutrons
fluorine-19^^isotope^atomic number 9;mass number 19^characteristic=atomic number 9;characteristic=mass number 19;characteristic=neutron number 10;component=9 protons;component=10 neutrons
neon-20^^isotope^atomic number 10;mass number 20^characteristic=atomic number 10;characteristic=mass number 20;characteristic=neutron number 10;component=10 protons;component=10 neutrons
neon-21^^isotope^atomic number 10;mass number 21^characteristic=atomic number 10;characteristic=mass number 21;characteristic=neutron number 11;component=10 protons;component=11 neutrons
neon-22^^isotope^atomic number 10;mass number 22^characteristic=atomic number 10;characteristic=mass number 22;characteristic=neutron number 12;component=10 protons;component=12 neutrons
sodium-23^^isotope^atomic number 11;mass number 23^characteristic=atomic number 11;characteristic=mass number 23;characteristic=neutron number 12;component=11 protons;component=12 neutrons
magnesium-24^^isotope^atomic number 12;mass number 24^characteristic=atomic number 12;characteristic=mass number 24;characteristic=neutron number 12;component=12 protons;component=12 neutrons
magnesium-25^^isotope^atomic number 12;mass number 25^characteristic=atomic number 12;characteristic=mass number 25;characteristic=neutron number 13;component=12 protons;component=13 neutrons
magnesium-26^^isotope^atomic number 12;mass number 26^characteristic=atomic number 12;characteristic=mass number 26;characteristic=neutron number 14;component=12 protons;component=14 neutrons
aluminium-27^^isotope^atomic number 13;mass number 27^characteristic=atomic number 13;characteristic=mass number 27;characteristic=neutron number 14;component=13 protons;component=14 neutrons
silicon-28^^isotope^atomic number 14;mass number 28^characteristic=atomic number 14;characteristic=mass number 28;characteristic=neutron number 14;component=14 protons;component=14 neutrons
silicon-29^^isotope^atomic number 14;mass number 29^characteristic=atomic number 14;characteristic=mass number 29;characteristic=neutron number 15;component=14 protons;component=15 neutrons
silicon-30^^isotope^atomic number 14;mass number 30^characteristic=atomic number 14;characteristic=mass number 30;characteristic=neutron number 16;component=14 protons;component=16 neutrons
phosphorus-31^^isotope^atomic number 15;mass number 31^characteristic=atomic number 15;characteristic=mass number 31;characteristic=neutron number 16;component=15 protons;component=16 neutrons
sulfur-32^^isotope^atomic number 16;mass number 32^characteristic=atomic number 16;characteristic=mass number 32;characteristic=neutron number 16;component=16 protons;component=16 neutrons
sulfur-33^^isotope^atomic number 16;mass number 33^characteristic=atomic number 16;characteristic=mass number 33;characteristic=neutron number 17;component=16 protons;component=17 neutrons
sulfur-34^^isotope^atomic number 16;mass number 34^characteristic=atomic number 16;characteristic=mass number 34;characteristic=neutron number 18;component=16 protons;component=18 neutrons
sulfur-36^^isotope^atomic number 16;mass number 36^characteristic=atomic number 16;characteristic=mass number 36;characteristic=neutron number 20;component=16 protons;component=20 neutrons
chlorine-35^^isotope^atomic number 17;mass number 35^characteristic=atomic number 17;characteristic=mass number 35;characteristic=neutron number 18;component=17 protons;component=18 neutrons
chlorine-37^^isotope^atomic number 17;mass number 37^characteristic=atomic number 17;characteristic=mass number 37;characteristic=neutron number 20;component=17 protons;component=20 neutrons
argon-36^^isotope^atomic number 18;mass number 36^characteristic=atomic number 18;characteristic=mass number 36;characteristic=neutron number 18;component=18 protons;component=18 neutrons
argon-38^^isotope^atomic number 18;mass number 38^characteristic=atomic number 18;characteristic=mass number 38;characteristic=neutron number 20;component=18 protons;component=20 neutrons
argon-40^^isotope^atomic number 18;mass number 40^characteristic=atomic number 18;characteristic=mass number 40;characteristic=neutron number 22;component=18 protons;component=22 neutrons
""")
infer=G.infer
