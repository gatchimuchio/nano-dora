# SPDX-License-Identifier: Apache-2.0
"""Typed coastal geomorphology concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("marine_coastal_sediment_transport_r37", """
coastal swash uprush^^coastal geomorphology concept^water runs landward across beach face after wave breaking;transports sediment up beach slope^characteristic=water runs landward across beach face after wave breaking;function=transports sediment up beach slope
coastal backwash^^coastal geomorphology concept^gravity driven water returns seaward down beach face;can move sediment toward lower beach profile^characteristic=gravity driven water returns seaward down beach face;function=can move sediment toward lower beach profile
coastal longshore current^^coastal geomorphology concept^wave breaking drives current approximately parallel to shoreline;moves suspended and bedload sediment along coast^characteristic=wave breaking drives current approximately parallel to shoreline;function=moves suspended and bedload sediment along coast
coastal rip current^^coastal geomorphology concept^narrow concentrated seaward flow through surf zone;redistributes water and sediment offshore locally^characteristic=narrow concentrated seaward flow through surf zone;function=redistributes water and sediment offshore locally
coastal littoral drift^^coastal geomorphology concept^net longshore sediment transport within nearshore zone;redistributes beach material along shoreline^characteristic=net longshore sediment transport within nearshore zone;function=redistributes beach material along shoreline
coastal overwash deposit^^coastal geomorphology concept^storm water carries sediment across barrier crest;builds landward washover fan^characteristic=storm water carries sediment across barrier crest;function=builds landward washover fan
coastal tombolo^^coastal geomorphology concept^sedimentary ridge connecting island to mainland or another island;forms through wave refraction and sediment deposition^characteristic=sedimentary ridge connecting island to mainland or another island;function=forms through wave refraction and sediment deposition
coastal cuspate foreland^^coastal geomorphology concept^triangular sediment projection formed by convergent transport processes;creates shoreline protrusion^characteristic=triangular sediment projection formed by convergent transport processes;function=creates shoreline protrusion
coastal berm crest^^coastal geomorphology concept^topographic ridge near upper active beach zone;marks deposition by swash processes^characteristic=topographic ridge near upper active beach zone;function=marks deposition by swash processes
coastal beach scarp^^coastal geomorphology concept^steep erosional step in beach sediment;records episodes of profile erosion^characteristic=steep erosional step in beach sediment;function=records episodes of profile erosion
""")
infer=G.infer
