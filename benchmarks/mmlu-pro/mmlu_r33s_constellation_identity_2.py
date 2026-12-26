# SPDX-License-Identifier: Apache-2.0
"""Official constellation identities and traditional figures."""
from mmlu_r30s_common import make_graph
G=make_graph("constellation_identity_2_r33","""
Circinus constellation^^IAU constellation^IAU constellation abbreviation Cir;traditional figure drawing compass^characteristic=IAU abbreviation Cir;characteristic=traditional figure drawing compass
Columba constellation^^IAU constellation^IAU constellation abbreviation Col;traditional figure dove^characteristic=IAU abbreviation Col;characteristic=traditional figure dove
Coma Berenices constellation^^IAU constellation^IAU constellation abbreviation Com;traditional figure Berenice hair^characteristic=IAU abbreviation Com;characteristic=traditional figure Berenice hair
Corona Australis constellation^^IAU constellation^IAU constellation abbreviation CrA;traditional figure southern crown^characteristic=IAU abbreviation CrA;characteristic=traditional figure southern crown
Corona Borealis constellation^^IAU constellation^IAU constellation abbreviation CrB;traditional figure northern crown^characteristic=IAU abbreviation CrB;characteristic=traditional figure northern crown
Corvus constellation^^IAU constellation^IAU constellation abbreviation Crv;traditional figure crow^characteristic=IAU abbreviation Crv;characteristic=traditional figure crow
Crater constellation^^IAU constellation^IAU constellation abbreviation Crt;traditional figure cup^characteristic=IAU abbreviation Crt;characteristic=traditional figure cup
Crux constellation^^IAU constellation^IAU constellation abbreviation Cru;traditional figure southern cross^characteristic=IAU abbreviation Cru;characteristic=traditional figure southern cross
Cygnus constellation^^IAU constellation^IAU constellation abbreviation Cyg;traditional figure swan^characteristic=IAU abbreviation Cyg;characteristic=traditional figure swan
Delphinus constellation^^IAU constellation^IAU constellation abbreviation Del;traditional figure dolphin^characteristic=IAU abbreviation Del;characteristic=traditional figure dolphin
Dorado constellation^^IAU constellation^IAU constellation abbreviation Dor;traditional figure dolphinfish^characteristic=IAU abbreviation Dor;characteristic=traditional figure dolphinfish
Draco constellation^^IAU constellation^IAU constellation abbreviation Dra;traditional figure dragon^characteristic=IAU abbreviation Dra;characteristic=traditional figure dragon
Equuleus constellation^^IAU constellation^IAU constellation abbreviation Equ;traditional figure small horse^characteristic=IAU abbreviation Equ;characteristic=traditional figure small horse
Eridanus constellation^^IAU constellation^IAU constellation abbreviation Eri;traditional figure river^characteristic=IAU abbreviation Eri;characteristic=traditional figure river
Fornax constellation^^IAU constellation^IAU constellation abbreviation For;traditional figure furnace^characteristic=IAU abbreviation For;characteristic=traditional figure furnace
Gemini constellation^^IAU constellation^IAU constellation abbreviation Gem;traditional figure twins^characteristic=IAU abbreviation Gem;characteristic=traditional figure twins
Grus constellation^^IAU constellation^IAU constellation abbreviation Gru;traditional figure crane^characteristic=IAU abbreviation Gru;characteristic=traditional figure crane
Hercules constellation^^IAU constellation^IAU constellation abbreviation Her;traditional figure hero Hercules^characteristic=IAU abbreviation Her;characteristic=traditional figure hero Hercules
Horologium constellation^^IAU constellation^IAU constellation abbreviation Hor;traditional figure pendulum clock^characteristic=IAU abbreviation Hor;characteristic=traditional figure pendulum clock
Hydra constellation^^IAU constellation^IAU constellation abbreviation Hya;traditional figure water serpent^characteristic=IAU abbreviation Hya;characteristic=traditional figure water serpent
Hydrus constellation^^IAU constellation^IAU constellation abbreviation Hyi;traditional figure small water snake^characteristic=IAU abbreviation Hyi;characteristic=traditional figure small water snake
Indus constellation^^IAU constellation^IAU constellation abbreviation Ind;traditional figure Indian figure^characteristic=IAU abbreviation Ind;characteristic=traditional figure Indian figure
""")
infer=G.infer
