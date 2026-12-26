# SPDX-License-Identifier: Apache-2.0
"""Nuclear identities from atomic number, mass number, and derived neutron count."""
from mmlu_r30s_common import make_graph
G=make_graph("isotopes_z19_36_r33","""
potassium-39^^isotope^atomic number 19;mass number 39^characteristic=atomic number 19;characteristic=mass number 39;characteristic=neutron number 20;component=19 protons;component=20 neutrons
potassium-40^^isotope^atomic number 19;mass number 40^characteristic=atomic number 19;characteristic=mass number 40;characteristic=neutron number 21;component=19 protons;component=21 neutrons
potassium-41^^isotope^atomic number 19;mass number 41^characteristic=atomic number 19;characteristic=mass number 41;characteristic=neutron number 22;component=19 protons;component=22 neutrons
calcium-40^^isotope^atomic number 20;mass number 40^characteristic=atomic number 20;characteristic=mass number 40;characteristic=neutron number 20;component=20 protons;component=20 neutrons
calcium-42^^isotope^atomic number 20;mass number 42^characteristic=atomic number 20;characteristic=mass number 42;characteristic=neutron number 22;component=20 protons;component=22 neutrons
calcium-43^^isotope^atomic number 20;mass number 43^characteristic=atomic number 20;characteristic=mass number 43;characteristic=neutron number 23;component=20 protons;component=23 neutrons
calcium-44^^isotope^atomic number 20;mass number 44^characteristic=atomic number 20;characteristic=mass number 44;characteristic=neutron number 24;component=20 protons;component=24 neutrons
calcium-46^^isotope^atomic number 20;mass number 46^characteristic=atomic number 20;characteristic=mass number 46;characteristic=neutron number 26;component=20 protons;component=26 neutrons
calcium-48^^isotope^atomic number 20;mass number 48^characteristic=atomic number 20;characteristic=mass number 48;characteristic=neutron number 28;component=20 protons;component=28 neutrons
scandium-45^^isotope^atomic number 21;mass number 45^characteristic=atomic number 21;characteristic=mass number 45;characteristic=neutron number 24;component=21 protons;component=24 neutrons
titanium-46^^isotope^atomic number 22;mass number 46^characteristic=atomic number 22;characteristic=mass number 46;characteristic=neutron number 24;component=22 protons;component=24 neutrons
titanium-47^^isotope^atomic number 22;mass number 47^characteristic=atomic number 22;characteristic=mass number 47;characteristic=neutron number 25;component=22 protons;component=25 neutrons
titanium-48^^isotope^atomic number 22;mass number 48^characteristic=atomic number 22;characteristic=mass number 48;characteristic=neutron number 26;component=22 protons;component=26 neutrons
titanium-49^^isotope^atomic number 22;mass number 49^characteristic=atomic number 22;characteristic=mass number 49;characteristic=neutron number 27;component=22 protons;component=27 neutrons
titanium-50^^isotope^atomic number 22;mass number 50^characteristic=atomic number 22;characteristic=mass number 50;characteristic=neutron number 28;component=22 protons;component=28 neutrons
vanadium-51^^isotope^atomic number 23;mass number 51^characteristic=atomic number 23;characteristic=mass number 51;characteristic=neutron number 28;component=23 protons;component=28 neutrons
chromium-50^^isotope^atomic number 24;mass number 50^characteristic=atomic number 24;characteristic=mass number 50;characteristic=neutron number 26;component=24 protons;component=26 neutrons
chromium-52^^isotope^atomic number 24;mass number 52^characteristic=atomic number 24;characteristic=mass number 52;characteristic=neutron number 28;component=24 protons;component=28 neutrons
chromium-53^^isotope^atomic number 24;mass number 53^characteristic=atomic number 24;characteristic=mass number 53;characteristic=neutron number 29;component=24 protons;component=29 neutrons
chromium-54^^isotope^atomic number 24;mass number 54^characteristic=atomic number 24;characteristic=mass number 54;characteristic=neutron number 30;component=24 protons;component=30 neutrons
manganese-55^^isotope^atomic number 25;mass number 55^characteristic=atomic number 25;characteristic=mass number 55;characteristic=neutron number 30;component=25 protons;component=30 neutrons
iron-54^^isotope^atomic number 26;mass number 54^characteristic=atomic number 26;characteristic=mass number 54;characteristic=neutron number 28;component=26 protons;component=28 neutrons
iron-56^^isotope^atomic number 26;mass number 56^characteristic=atomic number 26;characteristic=mass number 56;characteristic=neutron number 30;component=26 protons;component=30 neutrons
iron-57^^isotope^atomic number 26;mass number 57^characteristic=atomic number 26;characteristic=mass number 57;characteristic=neutron number 31;component=26 protons;component=31 neutrons
iron-58^^isotope^atomic number 26;mass number 58^characteristic=atomic number 26;characteristic=mass number 58;characteristic=neutron number 32;component=26 protons;component=32 neutrons
cobalt-59^^isotope^atomic number 27;mass number 59^characteristic=atomic number 27;characteristic=mass number 59;characteristic=neutron number 32;component=27 protons;component=32 neutrons
nickel-58^^isotope^atomic number 28;mass number 58^characteristic=atomic number 28;characteristic=mass number 58;characteristic=neutron number 30;component=28 protons;component=30 neutrons
nickel-60^^isotope^atomic number 28;mass number 60^characteristic=atomic number 28;characteristic=mass number 60;characteristic=neutron number 32;component=28 protons;component=32 neutrons
nickel-61^^isotope^atomic number 28;mass number 61^characteristic=atomic number 28;characteristic=mass number 61;characteristic=neutron number 33;component=28 protons;component=33 neutrons
nickel-62^^isotope^atomic number 28;mass number 62^characteristic=atomic number 28;characteristic=mass number 62;characteristic=neutron number 34;component=28 protons;component=34 neutrons
nickel-64^^isotope^atomic number 28;mass number 64^characteristic=atomic number 28;characteristic=mass number 64;characteristic=neutron number 36;component=28 protons;component=36 neutrons
copper-63^^isotope^atomic number 29;mass number 63^characteristic=atomic number 29;characteristic=mass number 63;characteristic=neutron number 34;component=29 protons;component=34 neutrons
copper-65^^isotope^atomic number 29;mass number 65^characteristic=atomic number 29;characteristic=mass number 65;characteristic=neutron number 36;component=29 protons;component=36 neutrons
zinc-64^^isotope^atomic number 30;mass number 64^characteristic=atomic number 30;characteristic=mass number 64;characteristic=neutron number 34;component=30 protons;component=34 neutrons
zinc-66^^isotope^atomic number 30;mass number 66^characteristic=atomic number 30;characteristic=mass number 66;characteristic=neutron number 36;component=30 protons;component=36 neutrons
zinc-67^^isotope^atomic number 30;mass number 67^characteristic=atomic number 30;characteristic=mass number 67;characteristic=neutron number 37;component=30 protons;component=37 neutrons
zinc-68^^isotope^atomic number 30;mass number 68^characteristic=atomic number 30;characteristic=mass number 68;characteristic=neutron number 38;component=30 protons;component=38 neutrons
zinc-70^^isotope^atomic number 30;mass number 70^characteristic=atomic number 30;characteristic=mass number 70;characteristic=neutron number 40;component=30 protons;component=40 neutrons
gallium-69^^isotope^atomic number 31;mass number 69^characteristic=atomic number 31;characteristic=mass number 69;characteristic=neutron number 38;component=31 protons;component=38 neutrons
gallium-71^^isotope^atomic number 31;mass number 71^characteristic=atomic number 31;characteristic=mass number 71;characteristic=neutron number 40;component=31 protons;component=40 neutrons
germanium-70^^isotope^atomic number 32;mass number 70^characteristic=atomic number 32;characteristic=mass number 70;characteristic=neutron number 38;component=32 protons;component=38 neutrons
germanium-72^^isotope^atomic number 32;mass number 72^characteristic=atomic number 32;characteristic=mass number 72;characteristic=neutron number 40;component=32 protons;component=40 neutrons
germanium-73^^isotope^atomic number 32;mass number 73^characteristic=atomic number 32;characteristic=mass number 73;characteristic=neutron number 41;component=32 protons;component=41 neutrons
germanium-74^^isotope^atomic number 32;mass number 74^characteristic=atomic number 32;characteristic=mass number 74;characteristic=neutron number 42;component=32 protons;component=42 neutrons
germanium-76^^isotope^atomic number 32;mass number 76^characteristic=atomic number 32;characteristic=mass number 76;characteristic=neutron number 44;component=32 protons;component=44 neutrons
arsenic-75^^isotope^atomic number 33;mass number 75^characteristic=atomic number 33;characteristic=mass number 75;characteristic=neutron number 42;component=33 protons;component=42 neutrons
selenium-74^^isotope^atomic number 34;mass number 74^characteristic=atomic number 34;characteristic=mass number 74;characteristic=neutron number 40;component=34 protons;component=40 neutrons
selenium-76^^isotope^atomic number 34;mass number 76^characteristic=atomic number 34;characteristic=mass number 76;characteristic=neutron number 42;component=34 protons;component=42 neutrons
selenium-77^^isotope^atomic number 34;mass number 77^characteristic=atomic number 34;characteristic=mass number 77;characteristic=neutron number 43;component=34 protons;component=43 neutrons
selenium-78^^isotope^atomic number 34;mass number 78^characteristic=atomic number 34;characteristic=mass number 78;characteristic=neutron number 44;component=34 protons;component=44 neutrons
selenium-80^^isotope^atomic number 34;mass number 80^characteristic=atomic number 34;characteristic=mass number 80;characteristic=neutron number 46;component=34 protons;component=46 neutrons
selenium-82^^isotope^atomic number 34;mass number 82^characteristic=atomic number 34;characteristic=mass number 82;characteristic=neutron number 48;component=34 protons;component=48 neutrons
bromine-79^^isotope^atomic number 35;mass number 79^characteristic=atomic number 35;characteristic=mass number 79;characteristic=neutron number 44;component=35 protons;component=44 neutrons
bromine-81^^isotope^atomic number 35;mass number 81^characteristic=atomic number 35;characteristic=mass number 81;characteristic=neutron number 46;component=35 protons;component=46 neutrons
krypton-78^^isotope^atomic number 36;mass number 78^characteristic=atomic number 36;characteristic=mass number 78;characteristic=neutron number 42;component=36 protons;component=42 neutrons
krypton-80^^isotope^atomic number 36;mass number 80^characteristic=atomic number 36;characteristic=mass number 80;characteristic=neutron number 44;component=36 protons;component=44 neutrons
krypton-82^^isotope^atomic number 36;mass number 82^characteristic=atomic number 36;characteristic=mass number 82;characteristic=neutron number 46;component=36 protons;component=46 neutrons
krypton-83^^isotope^atomic number 36;mass number 83^characteristic=atomic number 36;characteristic=mass number 83;characteristic=neutron number 47;component=36 protons;component=47 neutrons
krypton-84^^isotope^atomic number 36;mass number 84^characteristic=atomic number 36;characteristic=mass number 84;characteristic=neutron number 48;component=36 protons;component=48 neutrons
krypton-86^^isotope^atomic number 36;mass number 86^characteristic=atomic number 36;characteristic=mass number 86;characteristic=neutron number 50;component=36 protons;component=50 neutrons
""")
infer=G.infer
