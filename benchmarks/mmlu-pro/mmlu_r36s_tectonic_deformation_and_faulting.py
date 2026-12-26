# SPDX-License-Identifier: Apache-2.0
"""Typed tectonic deformation and faulting identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("tectonic_deformation_and_faulting_r36", """
fault gouge^^structural geology process^fine fragmented material in fault core;can modify friction and fluid transport^characteristic=fine fragmented material in fault core;characteristic=can modify friction and fluid transport
fault breccia^^structural geology process^coarse angular fragments from fault crushing;records brittle deformation^characteristic=coarse angular fragments from fault crushing;characteristic=records brittle deformation
fault damage zone^^structural geology process^fractured region adjacent to fault core;alters stiffness and permeability^characteristic=fractured region adjacent to fault core;characteristic=alters stiffness and permeability
fault step over^^structural geology process^offset linking neighboring fault segments;can produce local extension or compression^characteristic=offset linking neighboring fault segments;characteristic=can produce local extension or compression
restraining bend^^structural geology process^fault curvature promoting local compression;can form uplift and thrust structures^characteristic=fault curvature promoting local compression;characteristic=can form uplift and thrust structures
releasing bend^^structural geology process^fault curvature promoting local extension;can form pull apart basin^characteristic=fault curvature promoting local extension;characteristic=can form pull apart basin
slickenside striation^^structural geology process^linear markings on slipped fault surface;indicate local motion direction^characteristic=linear markings on slipped fault surface;characteristic=indicate local motion direction
rake angle fault^^structural geology process^angle of slip line within fault plane;distinguishes dip and strike components^characteristic=angle of slip line within fault plane;characteristic=distinguishes dip and strike components
fold axial surface^^structural geology process^surface linking hinges of folded layers;describes fold geometry^characteristic=surface linking hinges of folded layers;characteristic=describes fold geometry
fold vergence^^structural geology process^asymmetrical fold overturn direction;can reflect tectonic transport^characteristic=asymmetrical fold overturn direction;characteristic=can reflect tectonic transport
boudinage pinch swell^^structural geology process^extension induced segmentation of competent layer;forms elongated isolated blocks^characteristic=extension induced segmentation of competent layer;characteristic=forms elongated isolated blocks
mylonitic foliation^^structural geology process^planar fabric from localized crystal plastic shear;records ductile deformation zone^characteristic=planar fabric from localized crystal plastic shear;characteristic=records ductile deformation zone
S C fabric^^structural geology process^intersecting shear and foliation structures;can indicate relative shear sense^characteristic=intersecting shear and foliation structures;characteristic=can indicate relative shear sense
stylolite seam^^structural geology process^irregular dissolution surface in sedimentary rock;concentrates insoluble residue^characteristic=irregular dissolution surface in sedimentary rock;characteristic=concentrates insoluble residue
seismic focal mechanism double couple^^structural geology process^representation of shear fault radiation;constrains nodal planes and slip type^characteristic=representation of shear fault radiation;characteristic=constrains nodal planes and slip type
""")
infer=G.infer
