# SPDX-License-Identifier: Apache-2.0
"""Official constellation identities and traditional figures."""
from mmlu_r30s_common import make_graph
G=make_graph("constellation_identity_4_r33","""
Piscis Austrinus constellation^^IAU constellation^IAU constellation abbreviation PsA;traditional figure southern fish^characteristic=IAU abbreviation PsA;characteristic=traditional figure southern fish
Puppis constellation^^IAU constellation^IAU constellation abbreviation Pup;traditional figure ship stern^characteristic=IAU abbreviation Pup;characteristic=traditional figure ship stern
Pyxis constellation^^IAU constellation^IAU constellation abbreviation Pyx;traditional figure mariner compass^characteristic=IAU abbreviation Pyx;characteristic=traditional figure mariner compass
Reticulum constellation^^IAU constellation^IAU constellation abbreviation Ret;traditional figure reticle^characteristic=IAU abbreviation Ret;characteristic=traditional figure reticle
Sagitta constellation^^IAU constellation^IAU constellation abbreviation Sge;traditional figure arrow^characteristic=IAU abbreviation Sge;characteristic=traditional figure arrow
Sagittarius constellation^^IAU constellation^IAU constellation abbreviation Sgr;traditional figure archer^characteristic=IAU abbreviation Sgr;characteristic=traditional figure archer
Scorpius constellation^^IAU constellation^IAU constellation abbreviation Sco;traditional figure scorpion^characteristic=IAU abbreviation Sco;characteristic=traditional figure scorpion
Sculptor constellation^^IAU constellation^IAU constellation abbreviation Scl;traditional figure sculptor studio^characteristic=IAU abbreviation Scl;characteristic=traditional figure sculptor studio
Scutum constellation^^IAU constellation^IAU constellation abbreviation Sct;traditional figure shield^characteristic=IAU abbreviation Sct;characteristic=traditional figure shield
Serpens constellation^^IAU constellation^IAU constellation abbreviation Ser;traditional figure serpent^characteristic=IAU abbreviation Ser;characteristic=traditional figure serpent
Sextans constellation^^IAU constellation^IAU constellation abbreviation Sex;traditional figure sextant^characteristic=IAU abbreviation Sex;characteristic=traditional figure sextant
Taurus constellation^^IAU constellation^IAU constellation abbreviation Tau;traditional figure bull^characteristic=IAU abbreviation Tau;characteristic=traditional figure bull
Telescopium constellation^^IAU constellation^IAU constellation abbreviation Tel;traditional figure telescope^characteristic=IAU abbreviation Tel;characteristic=traditional figure telescope
Triangulum constellation^^IAU constellation^IAU constellation abbreviation Tri;traditional figure triangle^characteristic=IAU abbreviation Tri;characteristic=traditional figure triangle
Triangulum Australe constellation^^IAU constellation^IAU constellation abbreviation TrA;traditional figure southern triangle^characteristic=IAU abbreviation TrA;characteristic=traditional figure southern triangle
Tucana constellation^^IAU constellation^IAU constellation abbreviation Tuc;traditional figure toucan^characteristic=IAU abbreviation Tuc;characteristic=traditional figure toucan
Ursa Major constellation^^IAU constellation^IAU constellation abbreviation UMa;traditional figure great bear^characteristic=IAU abbreviation UMa;characteristic=traditional figure great bear
Ursa Minor constellation^^IAU constellation^IAU constellation abbreviation UMi;traditional figure little bear^characteristic=IAU abbreviation UMi;characteristic=traditional figure little bear
Vela constellation^^IAU constellation^IAU constellation abbreviation Vel;traditional figure ship sails^characteristic=IAU abbreviation Vel;characteristic=traditional figure ship sails
Virgo constellation^^IAU constellation^IAU constellation abbreviation Vir;traditional figure maiden^characteristic=IAU abbreviation Vir;characteristic=traditional figure maiden
Volans constellation^^IAU constellation^IAU constellation abbreviation Vol;traditional figure flying fish^characteristic=IAU abbreviation Vol;characteristic=traditional figure flying fish
Vulpecula constellation^^IAU constellation^IAU constellation abbreviation Vul;traditional figure little fox^characteristic=IAU abbreviation Vul;characteristic=traditional figure little fox
""")
infer=G.infer
