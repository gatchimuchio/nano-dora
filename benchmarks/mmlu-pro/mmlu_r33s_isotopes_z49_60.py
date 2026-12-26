# SPDX-License-Identifier: Apache-2.0
"""Nuclear identities from atomic number, mass number, and derived neutron count."""
from mmlu_r30s_common import make_graph
G=make_graph("isotopes_z49_60_r33","""
indium-113^^isotope^atomic number 49;mass number 113^characteristic=atomic number 49;characteristic=mass number 113;characteristic=neutron number 64;component=49 protons;component=64 neutrons
indium-115^^isotope^atomic number 49;mass number 115^characteristic=atomic number 49;characteristic=mass number 115;characteristic=neutron number 66;component=49 protons;component=66 neutrons
tin-112^^isotope^atomic number 50;mass number 112^characteristic=atomic number 50;characteristic=mass number 112;characteristic=neutron number 62;component=50 protons;component=62 neutrons
tin-114^^isotope^atomic number 50;mass number 114^characteristic=atomic number 50;characteristic=mass number 114;characteristic=neutron number 64;component=50 protons;component=64 neutrons
tin-115^^isotope^atomic number 50;mass number 115^characteristic=atomic number 50;characteristic=mass number 115;characteristic=neutron number 65;component=50 protons;component=65 neutrons
tin-116^^isotope^atomic number 50;mass number 116^characteristic=atomic number 50;characteristic=mass number 116;characteristic=neutron number 66;component=50 protons;component=66 neutrons
tin-117^^isotope^atomic number 50;mass number 117^characteristic=atomic number 50;characteristic=mass number 117;characteristic=neutron number 67;component=50 protons;component=67 neutrons
tin-118^^isotope^atomic number 50;mass number 118^characteristic=atomic number 50;characteristic=mass number 118;characteristic=neutron number 68;component=50 protons;component=68 neutrons
tin-119^^isotope^atomic number 50;mass number 119^characteristic=atomic number 50;characteristic=mass number 119;characteristic=neutron number 69;component=50 protons;component=69 neutrons
tin-120^^isotope^atomic number 50;mass number 120^characteristic=atomic number 50;characteristic=mass number 120;characteristic=neutron number 70;component=50 protons;component=70 neutrons
tin-122^^isotope^atomic number 50;mass number 122^characteristic=atomic number 50;characteristic=mass number 122;characteristic=neutron number 72;component=50 protons;component=72 neutrons
tin-124^^isotope^atomic number 50;mass number 124^characteristic=atomic number 50;characteristic=mass number 124;characteristic=neutron number 74;component=50 protons;component=74 neutrons
antimony-121^^isotope^atomic number 51;mass number 121^characteristic=atomic number 51;characteristic=mass number 121;characteristic=neutron number 70;component=51 protons;component=70 neutrons
antimony-123^^isotope^atomic number 51;mass number 123^characteristic=atomic number 51;characteristic=mass number 123;characteristic=neutron number 72;component=51 protons;component=72 neutrons
tellurium-120^^isotope^atomic number 52;mass number 120^characteristic=atomic number 52;characteristic=mass number 120;characteristic=neutron number 68;component=52 protons;component=68 neutrons
tellurium-122^^isotope^atomic number 52;mass number 122^characteristic=atomic number 52;characteristic=mass number 122;characteristic=neutron number 70;component=52 protons;component=70 neutrons
tellurium-123^^isotope^atomic number 52;mass number 123^characteristic=atomic number 52;characteristic=mass number 123;characteristic=neutron number 71;component=52 protons;component=71 neutrons
tellurium-124^^isotope^atomic number 52;mass number 124^characteristic=atomic number 52;characteristic=mass number 124;characteristic=neutron number 72;component=52 protons;component=72 neutrons
tellurium-125^^isotope^atomic number 52;mass number 125^characteristic=atomic number 52;characteristic=mass number 125;characteristic=neutron number 73;component=52 protons;component=73 neutrons
tellurium-126^^isotope^atomic number 52;mass number 126^characteristic=atomic number 52;characteristic=mass number 126;characteristic=neutron number 74;component=52 protons;component=74 neutrons
tellurium-128^^isotope^atomic number 52;mass number 128^characteristic=atomic number 52;characteristic=mass number 128;characteristic=neutron number 76;component=52 protons;component=76 neutrons
tellurium-130^^isotope^atomic number 52;mass number 130^characteristic=atomic number 52;characteristic=mass number 130;characteristic=neutron number 78;component=52 protons;component=78 neutrons
iodine-127^^isotope^atomic number 53;mass number 127^characteristic=atomic number 53;characteristic=mass number 127;characteristic=neutron number 74;component=53 protons;component=74 neutrons
xenon-124^^isotope^atomic number 54;mass number 124^characteristic=atomic number 54;characteristic=mass number 124;characteristic=neutron number 70;component=54 protons;component=70 neutrons
xenon-126^^isotope^atomic number 54;mass number 126^characteristic=atomic number 54;characteristic=mass number 126;characteristic=neutron number 72;component=54 protons;component=72 neutrons
xenon-128^^isotope^atomic number 54;mass number 128^characteristic=atomic number 54;characteristic=mass number 128;characteristic=neutron number 74;component=54 protons;component=74 neutrons
xenon-129^^isotope^atomic number 54;mass number 129^characteristic=atomic number 54;characteristic=mass number 129;characteristic=neutron number 75;component=54 protons;component=75 neutrons
xenon-130^^isotope^atomic number 54;mass number 130^characteristic=atomic number 54;characteristic=mass number 130;characteristic=neutron number 76;component=54 protons;component=76 neutrons
xenon-131^^isotope^atomic number 54;mass number 131^characteristic=atomic number 54;characteristic=mass number 131;characteristic=neutron number 77;component=54 protons;component=77 neutrons
xenon-132^^isotope^atomic number 54;mass number 132^characteristic=atomic number 54;characteristic=mass number 132;characteristic=neutron number 78;component=54 protons;component=78 neutrons
xenon-134^^isotope^atomic number 54;mass number 134^characteristic=atomic number 54;characteristic=mass number 134;characteristic=neutron number 80;component=54 protons;component=80 neutrons
xenon-136^^isotope^atomic number 54;mass number 136^characteristic=atomic number 54;characteristic=mass number 136;characteristic=neutron number 82;component=54 protons;component=82 neutrons
caesium-133^^isotope^atomic number 55;mass number 133^characteristic=atomic number 55;characteristic=mass number 133;characteristic=neutron number 78;component=55 protons;component=78 neutrons
barium-130^^isotope^atomic number 56;mass number 130^characteristic=atomic number 56;characteristic=mass number 130;characteristic=neutron number 74;component=56 protons;component=74 neutrons
barium-132^^isotope^atomic number 56;mass number 132^characteristic=atomic number 56;characteristic=mass number 132;characteristic=neutron number 76;component=56 protons;component=76 neutrons
barium-134^^isotope^atomic number 56;mass number 134^characteristic=atomic number 56;characteristic=mass number 134;characteristic=neutron number 78;component=56 protons;component=78 neutrons
barium-135^^isotope^atomic number 56;mass number 135^characteristic=atomic number 56;characteristic=mass number 135;characteristic=neutron number 79;component=56 protons;component=79 neutrons
barium-136^^isotope^atomic number 56;mass number 136^characteristic=atomic number 56;characteristic=mass number 136;characteristic=neutron number 80;component=56 protons;component=80 neutrons
barium-137^^isotope^atomic number 56;mass number 137^characteristic=atomic number 56;characteristic=mass number 137;characteristic=neutron number 81;component=56 protons;component=81 neutrons
barium-138^^isotope^atomic number 56;mass number 138^characteristic=atomic number 56;characteristic=mass number 138;characteristic=neutron number 82;component=56 protons;component=82 neutrons
lanthanum-138^^isotope^atomic number 57;mass number 138^characteristic=atomic number 57;characteristic=mass number 138;characteristic=neutron number 81;component=57 protons;component=81 neutrons
lanthanum-139^^isotope^atomic number 57;mass number 139^characteristic=atomic number 57;characteristic=mass number 139;characteristic=neutron number 82;component=57 protons;component=82 neutrons
cerium-136^^isotope^atomic number 58;mass number 136^characteristic=atomic number 58;characteristic=mass number 136;characteristic=neutron number 78;component=58 protons;component=78 neutrons
cerium-138^^isotope^atomic number 58;mass number 138^characteristic=atomic number 58;characteristic=mass number 138;characteristic=neutron number 80;component=58 protons;component=80 neutrons
cerium-140^^isotope^atomic number 58;mass number 140^characteristic=atomic number 58;characteristic=mass number 140;characteristic=neutron number 82;component=58 protons;component=82 neutrons
cerium-142^^isotope^atomic number 58;mass number 142^characteristic=atomic number 58;characteristic=mass number 142;characteristic=neutron number 84;component=58 protons;component=84 neutrons
praseodymium-141^^isotope^atomic number 59;mass number 141^characteristic=atomic number 59;characteristic=mass number 141;characteristic=neutron number 82;component=59 protons;component=82 neutrons
neodymium-142^^isotope^atomic number 60;mass number 142^characteristic=atomic number 60;characteristic=mass number 142;characteristic=neutron number 82;component=60 protons;component=82 neutrons
neodymium-143^^isotope^atomic number 60;mass number 143^characteristic=atomic number 60;characteristic=mass number 143;characteristic=neutron number 83;component=60 protons;component=83 neutrons
neodymium-144^^isotope^atomic number 60;mass number 144^characteristic=atomic number 60;characteristic=mass number 144;characteristic=neutron number 84;component=60 protons;component=84 neutrons
neodymium-145^^isotope^atomic number 60;mass number 145^characteristic=atomic number 60;characteristic=mass number 145;characteristic=neutron number 85;component=60 protons;component=85 neutrons
neodymium-146^^isotope^atomic number 60;mass number 146^characteristic=atomic number 60;characteristic=mass number 146;characteristic=neutron number 86;component=60 protons;component=86 neutrons
neodymium-148^^isotope^atomic number 60;mass number 148^characteristic=atomic number 60;characteristic=mass number 148;characteristic=neutron number 88;component=60 protons;component=88 neutrons
neodymium-150^^isotope^atomic number 60;mass number 150^characteristic=atomic number 60;characteristic=mass number 150;characteristic=neutron number 90;component=60 protons;component=90 neutrons
""")
infer=G.infer
