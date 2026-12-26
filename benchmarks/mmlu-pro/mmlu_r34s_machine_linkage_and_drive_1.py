# SPDX-License-Identifier: Apache-2.0
"""Typed machine linkage and drive 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("machine_linkage_and_drive_1_r34","""
Geneva mechanism^^mechanical engineering mechanism^slotted wheel indexer;converts continuous rotary motion to discrete indexing^characteristic=slotted wheel indexer;function=converts continuous rotary motion to discrete indexing
Scotch yoke mechanism^^mechanical engineering mechanism^pin and sliding slot linkage;converts rotation to sinusoidal reciprocation^characteristic=pin and sliding slot linkage;function=converts rotation to sinusoidal reciprocation
Whitworth quick return mechanism^^mechanical engineering mechanism^slotted lever linkage;produces unequal cutting and return times^characteristic=slotted lever linkage;function=produces unequal cutting and return times
Peaucellier Lipkin linkage^^mechanical engineering mechanism^articulated rhombus inversor;generates exact straight line motion^characteristic=articulated rhombus inversor;function=generates exact straight line motion
Watt linkage^^mechanical engineering mechanism^three bar coupler linkage;constrains central point to approximate straight line path^characteristic=three bar coupler linkage;function=constrains central point to approximate straight line path
Chebyshev linkage^^mechanical engineering mechanism^four bar approximate straight line linkage;guides near linear translation^characteristic=four bar approximate straight line linkage;function=guides near linear translation
pantograph linkage^^mechanical engineering mechanism^parallelogram copying linkage;reproduces traced motion at selected scale^characteristic=parallelogram copying linkage;function=reproduces traced motion at selected scale
Roberts linkage^^mechanical engineering mechanism^four bar triangular coupler linkage;approximates straight line segment^characteristic=four bar triangular coupler linkage;function=approximates straight line segment
Grashof condition^^mechanical engineering mechanism^four bar link length criterion;determines possibility of continuous relative rotation^characteristic=four bar link length criterion;function=determines possibility of continuous relative rotation
toggle linkage^^mechanical engineering mechanism^near collinear articulated linkage;achieves high advantage near dead center^characteristic=near collinear articulated linkage;function=achieves high advantage near dead center
Hooke joint^^mechanical engineering mechanism^cross type universal coupling;transmits rotation with angular misalignment^characteristic=cross type universal coupling;function=transmits rotation with angular misalignment
double Cardan coupling^^mechanical engineering mechanism^paired universal joint assembly;can compensate speed variation when phased^characteristic=paired universal joint assembly;function=can compensate speed variation when phased
constant velocity ball joint^^mechanical engineering mechanism^angular coupling with constrained balls;maintains equal instantaneous input and output speeds^characteristic=angular coupling with constrained balls;function=maintains equal instantaneous input and output speeds
Ravigneaux planetary gearset^^mechanical engineering mechanism^compound planetary arrangement;combines two sun gears and interconnected planets^characteristic=compound planetary arrangement;function=combines two sun gears and interconnected planets
harmonic drive^^mechanical engineering mechanism^strain wave gear mechanism;reduces speed through flexible spline deformation^characteristic=strain wave gear mechanism;function=reduces speed through flexible spline deformation
cycloidal drive^^mechanical engineering mechanism^eccentric rolling disc reducer;reduces speed through lobed disc and pin contacts^characteristic=eccentric rolling disc reducer;function=reduces speed through lobed disc and pin contacts
Wolfrom gear train^^mechanical engineering mechanism^compound epicyclic architecture;obtains high speed ratio using ring gears^characteristic=compound epicyclic architecture;function=obtains high speed ratio using ring gears
face gear^^mechanical engineering mechanism^gear tooth arrangement on disc face;meshes with shaft mounted pinion^characteristic=gear tooth arrangement on disc face;function=meshes with shaft mounted pinion
herringbone gear^^mechanical engineering mechanism^opposed helical tooth form;cancels opposing axial thrust contributions^characteristic=opposed helical tooth form;function=cancels opposing axial thrust contributions
hypoid gear set^^mechanical engineering mechanism^offset axis spiral tooth pair;transmits torque across nonintersecting axes^characteristic=offset axis spiral tooth pair;function=transmits torque across nonintersecting axes
ball screw assembly^^mechanical engineering mechanism^recirculating ball screw mechanism;converts rotation into efficient linear thrust^characteristic=recirculating ball screw mechanism;function=converts rotation into efficient linear thrust
roller screw assembly^^mechanical engineering mechanism^threaded roller mechanism;converts rotation into high load translation^characteristic=threaded roller mechanism;function=converts rotation into high load translation
differential screw mechanism^^mechanical engineering mechanism^threads of differing pitch;provides fine displacement proportional to pitch difference^characteristic=threads of differing pitch;function=provides fine displacement proportional to pitch difference
thrust ball bearing^^mechanical engineering mechanism^axial rolling element support;supports shaft load along axis^characteristic=axial rolling element support;function=supports shaft load along axis
flexure pivot^^mechanical engineering mechanism^compliant joint without sliding interfaces;allows limited rotation by elastic deformation^characteristic=compliant joint without sliding interfaces;function=allows limited rotation by elastic deformation
blade flexure^^mechanical engineering mechanism^thin bending elastic element;guides displacement through compliance^characteristic=thin bending elastic element;function=guides displacement through compliance
cross spring pivot^^mechanical engineering mechanism^crossed elastic leaf arrangement;provides low friction angular movement^characteristic=crossed elastic leaf arrangement;function=provides low friction angular movement
centrifugal clutch^^mechanical engineering mechanism^speed responsive friction coupling;engages when rotational speed rises^characteristic=speed responsive friction coupling;function=engages when rotational speed rises
""")
infer=G.infer
