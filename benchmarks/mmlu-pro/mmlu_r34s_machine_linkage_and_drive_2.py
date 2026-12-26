# SPDX-License-Identifier: Apache-2.0
"""Typed machine linkage and drive 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("machine_linkage_and_drive_2_r34","""
dog clutch^^mechanical engineering mechanism^positive toothed coupling;transmits torque through interlocking faces^characteristic=positive toothed coupling;function=transmits torque through interlocking faces
multi plate clutch^^mechanical engineering mechanism^stacked alternating friction discs;transmits torque across multiple friction interfaces^characteristic=stacked alternating friction discs;function=transmits torque across multiple friction interfaces
torque converter stator^^mechanical engineering mechanism^hydrodynamic reaction member;redirects return flow during torque multiplication^characteristic=hydrodynamic reaction member;function=redirects return flow during torque multiplication
Belleville spring^^mechanical engineering mechanism^conical elastic disc;provides axial force during flattening^characteristic=conical elastic disc;function=provides axial force during flattening
torsion bar spring^^mechanical engineering mechanism^straight elastic member loaded in twist;stores energy under torsional deformation^characteristic=straight elastic member loaded in twist;function=stores energy under torsional deformation
constant force spring^^mechanical engineering mechanism^prestressed coiled ribbon;delivers approximately fixed extension force^characteristic=prestressed coiled ribbon;function=delivers approximately fixed extension force
leaf spring^^mechanical engineering mechanism^elongated flexural elastic member;stores energy by bending^characteristic=elongated flexural elastic member;function=stores energy by bending
dashpot^^mechanical engineering mechanism^viscous fluid resistance device;dissipates energy during relative movement^characteristic=viscous fluid resistance device;function=dissipates energy during relative movement
""")
infer=G.infer
