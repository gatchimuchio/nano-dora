# SPDX-License-Identifier: Apache-2.0
"""Typed paleobiological process definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("paleobiology_taphonomy_processes_r37", """
fossil permineralization^^paleobiological process^minerals precipitate within pores of remains;preserves structure by filling internal voids^characteristic=minerals precipitate within pores of remains;function=preserves structure by filling internal voids
fossil replacement^^paleobiological process^original hard part material replaced by different mineral;preserves form with altered composition^characteristic=original hard part material replaced by different mineral;function=preserves form with altered composition
fossil carbonaceous compression^^paleobiological process^volatile loss and burial flatten organic remains into carbon rich film;preserves two dimensional outlines and details^characteristic=volatile loss and burial flatten organic remains into carbon rich film;function=preserves two dimensional outlines and details
fossil external mold^^paleobiological process^negative impression records outer surface of original object;preserves external morphology after dissolution or removal^characteristic=negative impression records outer surface of original object;function=preserves external morphology after dissolution or removal
fossil internal mold^^paleobiological process^sediment fills internal cavity then hardens;records internal cavity morphology of original object^characteristic=sediment fills internal cavity then hardens;function=records internal cavity morphology of original object
fossil cast^^paleobiological process^mineral or sediment fills preexisting mold;produces positive replica of original shape^characteristic=mineral or sediment fills preexisting mold;function=produces positive replica of original shape
fossil amber inclusion^^paleobiological process^organism trapped in resin that becomes preserved amber;can retain fine external and internal anatomical details^characteristic=organism trapped in resin that becomes preserved amber;function=can retain fine external and internal anatomical details
fossil trace coprolite^^paleobiological process^preserved fecal material;provides indirect evidence of feeding and digestive behavior^characteristic=preserved fecal material;function=provides indirect evidence of feeding and digestive behavior
fossil trace ichnofabric^^paleobiological process^sediment texture modified by biological disturbance;records activity and intensity of bioturbation^characteristic=sediment texture modified by biological disturbance;function=records activity and intensity of bioturbation
fossil articulated skeleton^^paleobiological process^skeletal elements remain connected approximately in life arrangement;may indicate limited transport or rapid burial^characteristic=skeletal elements remain connected approximately in life arrangement;function=may indicate limited transport or rapid burial
""")
infer=G.infer
