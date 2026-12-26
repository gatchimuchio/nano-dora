# SPDX-License-Identifier: Apache-2.0
"""Official constellation identities and traditional figures."""
from mmlu_r30s_common import make_graph
G=make_graph("constellation_identity_3_r33","""
Lacerta constellation^^IAU constellation^IAU constellation abbreviation Lac;traditional figure lizard^characteristic=IAU abbreviation Lac;characteristic=traditional figure lizard
Leo constellation^^IAU constellation^IAU constellation abbreviation Leo;traditional figure lion^characteristic=IAU abbreviation Leo;characteristic=traditional figure lion
Leo Minor constellation^^IAU constellation^IAU constellation abbreviation LMi;traditional figure lesser lion^characteristic=IAU abbreviation LMi;characteristic=traditional figure lesser lion
Lepus constellation^^IAU constellation^IAU constellation abbreviation Lep;traditional figure hare^characteristic=IAU abbreviation Lep;characteristic=traditional figure hare
Libra constellation^^IAU constellation^IAU constellation abbreviation Lib;traditional figure balance scales^characteristic=IAU abbreviation Lib;characteristic=traditional figure balance scales
Lupus constellation^^IAU constellation^IAU constellation abbreviation Lup;traditional figure wolf^characteristic=IAU abbreviation Lup;characteristic=traditional figure wolf
Lynx constellation^^IAU constellation^IAU constellation abbreviation Lyn;traditional figure lynx^characteristic=IAU abbreviation Lyn;characteristic=traditional figure lynx
Lyra constellation^^IAU constellation^IAU constellation abbreviation Lyr;traditional figure lyre^characteristic=IAU abbreviation Lyr;characteristic=traditional figure lyre
Mensa constellation^^IAU constellation^IAU constellation abbreviation Men;traditional figure Table Mountain^characteristic=IAU abbreviation Men;characteristic=traditional figure Table Mountain
Microscopium constellation^^IAU constellation^IAU constellation abbreviation Mic;traditional figure microscope^characteristic=IAU abbreviation Mic;characteristic=traditional figure microscope
Monoceros constellation^^IAU constellation^IAU constellation abbreviation Mon;traditional figure unicorn^characteristic=IAU abbreviation Mon;characteristic=traditional figure unicorn
Musca constellation^^IAU constellation^IAU constellation abbreviation Mus;traditional figure fly^characteristic=IAU abbreviation Mus;characteristic=traditional figure fly
Norma constellation^^IAU constellation^IAU constellation abbreviation Nor;traditional figure carpenter square^characteristic=IAU abbreviation Nor;characteristic=traditional figure carpenter square
Octans constellation^^IAU constellation^IAU constellation abbreviation Oct;traditional figure octant^characteristic=IAU abbreviation Oct;characteristic=traditional figure octant
Ophiuchus constellation^^IAU constellation^IAU constellation abbreviation Oph;traditional figure serpent bearer^characteristic=IAU abbreviation Oph;characteristic=traditional figure serpent bearer
Orion constellation^^IAU constellation^IAU constellation abbreviation Ori;traditional figure hunter^characteristic=IAU abbreviation Ori;characteristic=traditional figure hunter
Pavo constellation^^IAU constellation^IAU constellation abbreviation Pav;traditional figure peacock^characteristic=IAU abbreviation Pav;characteristic=traditional figure peacock
Pegasus constellation^^IAU constellation^IAU constellation abbreviation Peg;traditional figure winged horse^characteristic=IAU abbreviation Peg;characteristic=traditional figure winged horse
Perseus constellation^^IAU constellation^IAU constellation abbreviation Per;traditional figure hero Perseus^characteristic=IAU abbreviation Per;characteristic=traditional figure hero Perseus
Phoenix constellation^^IAU constellation^IAU constellation abbreviation Phe;traditional figure phoenix^characteristic=IAU abbreviation Phe;characteristic=traditional figure phoenix
Pictor constellation^^IAU constellation^IAU constellation abbreviation Pic;traditional figure painter easel^characteristic=IAU abbreviation Pic;characteristic=traditional figure painter easel
Pisces constellation^^IAU constellation^IAU constellation abbreviation Psc;traditional figure paired fish^characteristic=IAU abbreviation Psc;characteristic=traditional figure paired fish
""")
infer=G.infer
