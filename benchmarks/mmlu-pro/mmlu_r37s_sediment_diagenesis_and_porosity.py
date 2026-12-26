# SPDX-License-Identifier: Apache-2.0
"""Typed sedimentary geological concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("sediment_diagenesis_and_porosity_r37", """
sediment mechanical compaction^^sedimentary geological concept^grain rearrangement and deformation reduce pore volume under burial load;decreases sediment porosity^characteristic=grain rearrangement and deformation reduce pore volume under burial load;function=decreases sediment porosity
sediment pressure solution^^sedimentary geological concept^minerals dissolve preferentially at stressed grain contacts;facilitates compaction and solute redistribution^characteristic=minerals dissolve preferentially at stressed grain contacts;function=facilitates compaction and solute redistribution
sediment early cementation^^sedimentary geological concept^mineral precipitates bind grains relatively early after deposition;can preserve or reduce original pore framework^characteristic=mineral precipitates bind grains relatively early after deposition;function=can preserve or reduce original pore framework
sediment burial cementation^^sedimentary geological concept^authigenic minerals precipitate during deeper burial history;reduces connected pore volume in many sediments^characteristic=authigenic minerals precipitate during deeper burial history;function=reduces connected pore volume in many sediments
sediment authigenic overgrowth^^sedimentary geological concept^new mineral crystal grows epitaxially on existing grain;can occlude primary intergranular pores^characteristic=new mineral crystal grows epitaxially on existing grain;function=can occlude primary intergranular pores
sediment secondary porosity^^sedimentary geological concept^new void space forms after deposition through dissolution or fracturing;can enhance fluid storage or flow^characteristic=new void space forms after deposition through dissolution or fracturing;function=can enhance fluid storage or flow
sediment primary intergranular porosity^^sedimentary geological concept^spaces between original deposited sediment grains;provides initial connected pore network^characteristic=spaces between original deposited sediment grains;function=provides initial connected pore network
sediment vuggy porosity^^sedimentary geological concept^irregular secondary cavities formed within rock;increases heterogeneous void space^characteristic=irregular secondary cavities formed within rock;function=increases heterogeneous void space
sediment moldic porosity^^sedimentary geological concept^dissolution leaves cavity resembling shape of original grain or fossil;records removal of preexisting solid component^characteristic=dissolution leaves cavity resembling shape of original grain or fossil;function=records removal of preexisting solid component
sediment stylolite seam^^sedimentary geological concept^irregular serrated dissolution surface enriched in insoluble residue;records pressure solution across contact zone^characteristic=irregular serrated dissolution surface enriched in insoluble residue;function=records pressure solution across contact zone
""")
infer=G.infer
