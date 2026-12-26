# SPDX-License-Identifier: Apache-2.0
"""Named stars with conventional designations and constellation locations."""
from mmlu_r30s_common import make_graph
G=make_graph("named_star_identity_1_r33","""
Sirius star^^named star^stellar designation Alpha Canis Majoris;constellation Canis Major^characteristic=designation Alpha Canis Majoris;location=Canis Major constellation
Canopus star^^named star^stellar designation Alpha Carinae;constellation Carina^characteristic=designation Alpha Carinae;location=Carina constellation
Arcturus star^^named star^stellar designation Alpha Bootis;constellation Bootes^characteristic=designation Alpha Bootis;location=Bootes constellation
Vega star^^named star^stellar designation Alpha Lyrae;constellation Lyra^characteristic=designation Alpha Lyrae;location=Lyra constellation
Capella star^^named star^stellar designation Alpha Aurigae;constellation Auriga^characteristic=designation Alpha Aurigae;location=Auriga constellation
Rigel star^^named star^stellar designation Beta Orionis;constellation Orion^characteristic=designation Beta Orionis;location=Orion constellation
Procyon star^^named star^stellar designation Alpha Canis Minoris;constellation Canis Minor^characteristic=designation Alpha Canis Minoris;location=Canis Minor constellation
Betelgeuse star^^named star^stellar designation Alpha Orionis;constellation Orion^characteristic=designation Alpha Orionis;location=Orion constellation
Achernar star^^named star^stellar designation Alpha Eridani;constellation Eridanus^characteristic=designation Alpha Eridani;location=Eridanus constellation
Hadar star^^named star^stellar designation Beta Centauri;constellation Centaurus^characteristic=designation Beta Centauri;location=Centaurus constellation
Altair star^^named star^stellar designation Alpha Aquilae;constellation Aquila^characteristic=designation Alpha Aquilae;location=Aquila constellation
Acrux star^^named star^stellar designation Alpha Crucis;constellation Crux^characteristic=designation Alpha Crucis;location=Crux constellation
Aldebaran star^^named star^stellar designation Alpha Tauri;constellation Taurus^characteristic=designation Alpha Tauri;location=Taurus constellation
Spica star^^named star^stellar designation Alpha Virginis;constellation Virgo^characteristic=designation Alpha Virginis;location=Virgo constellation
Antares star^^named star^stellar designation Alpha Scorpii;constellation Scorpius^characteristic=designation Alpha Scorpii;location=Scorpius constellation
Pollux star^^named star^stellar designation Beta Geminorum;constellation Gemini^characteristic=designation Beta Geminorum;location=Gemini constellation
Fomalhaut star^^named star^stellar designation Alpha Piscis Austrini;constellation Piscis Austrinus^characteristic=designation Alpha Piscis Austrini;location=Piscis Austrinus constellation
Deneb star^^named star^stellar designation Alpha Cygni;constellation Cygnus^characteristic=designation Alpha Cygni;location=Cygnus constellation
Regulus star^^named star^stellar designation Alpha Leonis;constellation Leo^characteristic=designation Alpha Leonis;location=Leo constellation
Adhara star^^named star^stellar designation Epsilon Canis Majoris;constellation Canis Major^characteristic=designation Epsilon Canis Majoris;location=Canis Major constellation
Castor star^^named star^stellar designation Alpha Geminorum;constellation Gemini^characteristic=designation Alpha Geminorum;location=Gemini constellation
Gacrux star^^named star^stellar designation Gamma Crucis;constellation Crux^characteristic=designation Gamma Crucis;location=Crux constellation
Shaula star^^named star^stellar designation Lambda Scorpii;constellation Scorpius^characteristic=designation Lambda Scorpii;location=Scorpius constellation
Bellatrix star^^named star^stellar designation Gamma Orionis;constellation Orion^characteristic=designation Gamma Orionis;location=Orion constellation
Elnath star^^named star^stellar designation Beta Tauri;constellation Taurus^characteristic=designation Beta Tauri;location=Taurus constellation
Miaplacidus star^^named star^stellar designation Beta Carinae;constellation Carina^characteristic=designation Beta Carinae;location=Carina constellation
Alnilam star^^named star^stellar designation Epsilon Orionis;constellation Orion^characteristic=designation Epsilon Orionis;location=Orion constellation
Alnair star^^named star^stellar designation Alpha Gruis;constellation Grus^characteristic=designation Alpha Gruis;location=Grus constellation
Alioth star^^named star^stellar designation Epsilon Ursae Majoris;constellation Ursa Major^characteristic=designation Epsilon Ursae Majoris;location=Ursa Major constellation
Alnitak star^^named star^stellar designation Zeta Orionis;constellation Orion^characteristic=designation Zeta Orionis;location=Orion constellation
Dubhe star^^named star^stellar designation Alpha Ursae Majoris;constellation Ursa Major^characteristic=designation Alpha Ursae Majoris;location=Ursa Major constellation
Mirfak star^^named star^stellar designation Alpha Persei;constellation Perseus^characteristic=designation Alpha Persei;location=Perseus constellation
Wezen star^^named star^stellar designation Delta Canis Majoris;constellation Canis Major^characteristic=designation Delta Canis Majoris;location=Canis Major constellation
""")
infer=G.infer
