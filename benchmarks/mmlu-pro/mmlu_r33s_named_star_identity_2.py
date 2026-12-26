# SPDX-License-Identifier: Apache-2.0
"""Named stars with conventional designations and constellation locations."""
from mmlu_r30s_common import make_graph
G=make_graph("named_star_identity_2_r33","""
Sargas star^^named star^stellar designation Theta Scorpii;constellation Scorpius^characteristic=designation Theta Scorpii;location=Scorpius constellation
Kaus Australis star^^named star^stellar designation Epsilon Sagittarii;constellation Sagittarius^characteristic=designation Epsilon Sagittarii;location=Sagittarius constellation
Avior star^^named star^stellar designation Epsilon Carinae;constellation Carina^characteristic=designation Epsilon Carinae;location=Carina constellation
Alkaid star^^named star^stellar designation Eta Ursae Majoris;constellation Ursa Major^characteristic=designation Eta Ursae Majoris;location=Ursa Major constellation
Menkalinan star^^named star^stellar designation Beta Aurigae;constellation Auriga^characteristic=designation Beta Aurigae;location=Auriga constellation
Atria star^^named star^stellar designation Alpha Trianguli Australis;constellation Triangulum Australe^characteristic=designation Alpha Trianguli Australis;location=Triangulum Australe constellation
Alhena star^^named star^stellar designation Gamma Geminorum;constellation Gemini^characteristic=designation Gamma Geminorum;location=Gemini constellation
Peacock star^^named star^stellar designation Alpha Pavonis;constellation Pavo^characteristic=designation Alpha Pavonis;location=Pavo constellation
Mirzam star^^named star^stellar designation Beta Canis Majoris;constellation Canis Major^characteristic=designation Beta Canis Majoris;location=Canis Major constellation
Polaris star^^named star^stellar designation Alpha Ursae Minoris;constellation Ursa Minor^characteristic=designation Alpha Ursae Minoris;location=Ursa Minor constellation
Alphard star^^named star^stellar designation Alpha Hydrae;constellation Hydra^characteristic=designation Alpha Hydrae;location=Hydra constellation
Diphda star^^named star^stellar designation Beta Ceti;constellation Cetus^characteristic=designation Beta Ceti;location=Cetus constellation
Mimosa star^^named star^stellar designation Beta Crucis;constellation Crux^characteristic=designation Beta Crucis;location=Crux constellation
Kochab star^^named star^stellar designation Beta Ursae Minoris;constellation Ursa Minor^characteristic=designation Beta Ursae Minoris;location=Ursa Minor constellation
Mizar star^^named star^stellar designation Zeta Ursae Majoris;constellation Ursa Major^characteristic=designation Zeta Ursae Majoris;location=Ursa Major constellation
Merak star^^named star^stellar designation Beta Ursae Majoris;constellation Ursa Major^characteristic=designation Beta Ursae Majoris;location=Ursa Major constellation
Phecda star^^named star^stellar designation Gamma Ursae Majoris;constellation Ursa Major^characteristic=designation Gamma Ursae Majoris;location=Ursa Major constellation
Megrez star^^named star^stellar designation Delta Ursae Majoris;constellation Ursa Major^characteristic=designation Delta Ursae Majoris;location=Ursa Major constellation
Alcor star^^named star^stellar designation 80 Ursae Majoris;constellation Ursa Major^characteristic=designation 80 Ursae Majoris;location=Ursa Major constellation
Rasalhague star^^named star^stellar designation Alpha Ophiuchi;constellation Ophiuchus^characteristic=designation Alpha Ophiuchi;location=Ophiuchus constellation
Sabik star^^named star^stellar designation Eta Ophiuchi;constellation Ophiuchus^characteristic=designation Eta Ophiuchi;location=Ophiuchus constellation
Rastaban star^^named star^stellar designation Beta Draconis;constellation Draco^characteristic=designation Beta Draconis;location=Draco constellation
Eltanin star^^named star^stellar designation Gamma Draconis;constellation Draco^characteristic=designation Gamma Draconis;location=Draco constellation
Thuban star^^named star^stellar designation Alpha Draconis;constellation Draco^characteristic=designation Alpha Draconis;location=Draco constellation
Denebola star^^named star^stellar designation Beta Leonis;constellation Leo^characteristic=designation Beta Leonis;location=Leo constellation
Zosma star^^named star^stellar designation Delta Leonis;constellation Leo^characteristic=designation Delta Leonis;location=Leo constellation
Algol star^^named star^stellar designation Beta Persei;constellation Perseus^characteristic=designation Beta Persei;location=Perseus constellation
Almach star^^named star^stellar designation Gamma Andromedae;constellation Andromeda^characteristic=designation Gamma Andromedae;location=Andromeda constellation
Mirach star^^named star^stellar designation Beta Andromedae;constellation Andromeda^characteristic=designation Beta Andromedae;location=Andromeda constellation
Alpheratz star^^named star^stellar designation Alpha Andromedae;constellation Andromeda^characteristic=designation Alpha Andromedae;location=Andromeda constellation
Scheat star^^named star^stellar designation Beta Pegasi;constellation Pegasus^characteristic=designation Beta Pegasi;location=Pegasus constellation
Markab star^^named star^stellar designation Alpha Pegasi;constellation Pegasus^characteristic=designation Alpha Pegasi;location=Pegasus constellation
Algenib star^^named star^stellar designation Gamma Pegasi;constellation Pegasus^characteristic=designation Gamma Pegasi;location=Pegasus constellation
""")
infer=G.infer
