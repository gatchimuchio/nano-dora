# SPDX-License-Identifier: Apache-2.0
"""Named stars with conventional designations and constellation locations."""
from mmlu_r30s_common import make_graph
G=make_graph("named_star_identity_3_r33","""
Enif star^^named star^stellar designation Epsilon Pegasi;constellation Pegasus^characteristic=designation Epsilon Pegasi;location=Pegasus constellation
Hamal star^^named star^stellar designation Alpha Arietis;constellation Aries^characteristic=designation Alpha Arietis;location=Aries constellation
Sheratan star^^named star^stellar designation Beta Arietis;constellation Aries^characteristic=designation Beta Arietis;location=Aries constellation
Menkent star^^named star^stellar designation Theta Centauri;constellation Centaurus^characteristic=designation Theta Centauri;location=Centaurus constellation
Alphecca star^^named star^stellar designation Alpha Coronae Borealis;constellation Corona Borealis^characteristic=designation Alpha Coronae Borealis;location=Corona Borealis constellation
Sadr star^^named star^stellar designation Gamma Cygni;constellation Cygnus^characteristic=designation Gamma Cygni;location=Cygnus constellation
Albireo star^^named star^stellar designation Beta Cygni;constellation Cygnus^characteristic=designation Beta Cygni;location=Cygnus constellation
Gienah star^^named star^stellar designation Gamma Corvi;constellation Corvus^characteristic=designation Gamma Corvi;location=Corvus constellation
Algorab star^^named star^stellar designation Delta Corvi;constellation Corvus^characteristic=designation Delta Corvi;location=Corvus constellation
Zubenelgenubi star^^named star^stellar designation Alpha Librae;constellation Libra^characteristic=designation Alpha Librae;location=Libra constellation
Zubeneschamali star^^named star^stellar designation Beta Librae;constellation Libra^characteristic=designation Beta Librae;location=Libra constellation
Kaus Media star^^named star^stellar designation Delta Sagittarii;constellation Sagittarius^characteristic=designation Delta Sagittarii;location=Sagittarius constellation
Kaus Borealis star^^named star^stellar designation Lambda Sagittarii;constellation Sagittarius^characteristic=designation Lambda Sagittarii;location=Sagittarius constellation
Nunki star^^named star^stellar designation Sigma Sagittarii;constellation Sagittarius^characteristic=designation Sigma Sagittarii;location=Sagittarius constellation
Ascella star^^named star^stellar designation Zeta Sagittarii;constellation Sagittarius^characteristic=designation Zeta Sagittarii;location=Sagittarius constellation
Aludra star^^named star^stellar designation Eta Canis Majoris;constellation Canis Major^characteristic=designation Eta Canis Majoris;location=Canis Major constellation
Saiph star^^named star^stellar designation Kappa Orionis;constellation Orion^characteristic=designation Kappa Orionis;location=Orion constellation
Mintaka star^^named star^stellar designation Delta Orionis;constellation Orion^characteristic=designation Delta Orionis;location=Orion constellation
Meissa star^^named star^stellar designation Lambda Orionis;constellation Orion^characteristic=designation Lambda Orionis;location=Orion constellation
Caph star^^named star^stellar designation Beta Cassiopeiae;constellation Cassiopeia^characteristic=designation Beta Cassiopeiae;location=Cassiopeia constellation
Schedar star^^named star^stellar designation Alpha Cassiopeiae;constellation Cassiopeia^characteristic=designation Alpha Cassiopeiae;location=Cassiopeia constellation
Ruchbah star^^named star^stellar designation Delta Cassiopeiae;constellation Cassiopeia^characteristic=designation Delta Cassiopeiae;location=Cassiopeia constellation
Segin star^^named star^stellar designation Epsilon Cassiopeiae;constellation Cassiopeia^characteristic=designation Epsilon Cassiopeiae;location=Cassiopeia constellation
Errai star^^named star^stellar designation Gamma Cephei;constellation Cepheus^characteristic=designation Gamma Cephei;location=Cepheus constellation
Alderamin star^^named star^stellar designation Alpha Cephei;constellation Cepheus^characteristic=designation Alpha Cephei;location=Cepheus constellation
Alfirk star^^named star^stellar designation Beta Cephei;constellation Cepheus^characteristic=designation Beta Cephei;location=Cepheus constellation
Alcyone star^^named star^stellar designation Eta Tauri;constellation Taurus^characteristic=designation Eta Tauri;location=Taurus constellation
Maia star^^named star^stellar designation 20 Tauri;constellation Taurus^characteristic=designation 20 Tauri;location=Taurus constellation
Electra star^^named star^stellar designation 17 Tauri;constellation Taurus^characteristic=designation 17 Tauri;location=Taurus constellation
Merope star^^named star^stellar designation 23 Tauri;constellation Taurus^characteristic=designation 23 Tauri;location=Taurus constellation
Taygeta star^^named star^stellar designation 19 Tauri;constellation Taurus^characteristic=designation 19 Tauri;location=Taurus constellation
Atlas star^^named star^stellar designation 27 Tauri;constellation Taurus^characteristic=designation 27 Tauri;location=Taurus constellation
Pleione star^^named star^stellar designation 28 Tauri;constellation Taurus^characteristic=designation 28 Tauri;location=Taurus constellation
""")
infer=G.infer
