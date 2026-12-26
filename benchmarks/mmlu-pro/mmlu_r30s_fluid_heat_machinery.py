# SPDX-License-Identifier: Apache-2.0
"""Fluid mechanics and thermal machinery at general engineering level."""
from mmlu_r30s_common import make_graph
G=make_graph("fluid_heat_machinery_r30","""
density^^fluid property^mass divided by volume|mass per unit volume;characterizes material compactness|bulk mass concentration^unit=kilogram per cubic meter
dynamic viscosity^^fluid property^ratio of shear stress to shear rate|proportionality in newtonian shear law;resistance to shear deformation|internal fluid friction^unit=pascal second
kinematic viscosity^^fluid property^dynamic viscosity divided by density|viscosity-density ratio;momentum diffusivity|diffusion of momentum^unit=square meter per second
newtonian fluid^^fluid class^shear stress proportional to shear rate|linear shear law;constant viscosity at fixed thermodynamic state|viscosity independent of shear rate^characteristic=linear shear response
nonnewtonian fluid^^fluid class^viscosity depends on shear rate|nonlinear shear stress relation;departs from constant viscosity model|nonlinear flow curve^characteristic=nonlinear shear response
shear thinning fluid^pseudoplastic fluid^nonnewtonian fluid^apparent viscosity decreases|viscosity falls;with increasing shear rate|as shear rate rises^characteristic=decreasing apparent viscosity
shear thickening fluid^dilatant fluid^nonnewtonian fluid^apparent viscosity increases|viscosity rises;with increasing shear rate|as shear rate rises^characteristic=increasing apparent viscosity
bingham plastic^^nonnewtonian fluid^yield stress must be exceeded|finite threshold stress;approximately linear shear above threshold|linear post-yield flow^characteristic=yield stress
hydrostatic pressure^^fluid quantity^static fluid at rest|fluid has no bulk motion;increases with depth in gravitational field|weight of fluid column^unit=pascal
pascal principle^^fluid law^pressure applied to confined fluid|pressure change imposed on enclosed fluid;transmitted undiminished|equally transmitted throughout fluid^function=describe hydraulic pressure transmission
archimedes principle^^fluid law^immersed body in fluid|body displaces fluid;buoyant force equals weight displaced fluid|upward force equal displaced fluid weight^function=determine buoyancy
streamline^^flow geometry^curve tangent to local velocity everywhere|tangent to instantaneous velocity field;no flow across curve at instant|instantaneous flow direction^characteristic=tangent to velocity
pathline^^flow geometry^trajectory of an individual fluid particle|path followed by fluid parcel;tracked over time|time history of particle position^characteristic=fluid-particle trajectory
streakline^^flow geometry^locus of particles previously passing fixed point|particles passing a shared injection point;present positions at same time|instantaneous tracer line^characteristic=common point history
laminar flow^^flow regime^orderly fluid layers|smooth layered motion;limited transverse mixing|viscous dominated flow^characteristic=ordered layers
turbulent flow^^flow regime^irregular velocity fluctuations|chaotic eddies;enhanced momentum mixing|strong fluctuating transport^characteristic=irregular fluctuating motion
reynolds number^^dimensionless flow number^ratio of inertial to viscous forces|inertia compared with viscosity;predicts flow regime|characterizes laminar and turbulent transition^characteristic=inertia to viscosity ratio
mach number^^dimensionless flow number^flow speed divided by local sound speed|ratio of velocity to acoustic speed;compressibility effects|subsonic and supersonic regimes^characteristic=flow speed to sound speed ratio
froude number^^dimensionless flow number^inertia compared with gravity|inertial to gravitational effects;free-surface flow|open channel wave behavior^characteristic=inertia to gravity comparison
prandtl number^^dimensionless transport number^momentum diffusivity divided by thermal diffusivity|kinematic viscosity over thermal diffusivity;ratio of velocity and thermal boundary layer scales|momentum versus heat diffusion^characteristic=momentum to heat diffusivity ratio
nusselt number^^dimensionless transport number^convective relative to conductive heat transfer|heat transfer coefficient times length over conductivity;dimensionless surface heat transfer|convection enhancement over conduction^characteristic=convection to conduction ratio
biot number^^dimensionless transport number^internal conductive resistance relative to surface convection resistance|surface heat transfer coefficient times characteristic length over solid conductivity;temperature uniformity of solid|lumped model applicability^characteristic=solid internal to surface thermal resistance
fourier number^^dimensionless transport number^thermal diffusivity times time divided by length squared|dimensionless diffusion time;transient heat conduction|time scale for heat diffusion^characteristic=dimensionless diffusion time
peclet number^^dimensionless transport number^advection relative to diffusion|advective to diffusive transport;flow speed times length over diffusivity|transport by bulk motion versus diffusion^characteristic=advection to diffusion ratio
weber number^^dimensionless flow number^inertial effects relative to surface tension|ratio inertia to surface tension;droplet deformation|interfacial breakup scaling^characteristic=inertia to capillary ratio
boundary layer^^flow structure^thin near-wall region|near-surface layer;velocity gradient due to no slip|viscous effects prominent near wall^location=near solid surface
flow separation^^flow phenomenon^boundary layer detaches|flow leaves solid surface;adverse pressure gradient|retarded near-wall flow^effect=detached boundary layer
cavitation^^flow phenomenon^local pressure drops below vapor pressure|vapor bubbles form in liquid;collapse in higher pressure region|voids collapse as pressure recovers^cause=low local pressure
water hammer^^flow phenomenon^rapid change in fluid velocity|abrupt change in liquid flow;pressure wave in pipe|transient pressure surge^cause=abrupt flow velocity change
positive displacement pump^^fluid machine^traps fixed fluid volume|captures discrete volumes;mechanical displacement to outlet|volume transported per cycle^function=move discrete fluid volumes
centrifugal pump^^fluid machine^rotating impeller imparts momentum|fluid accelerated by rotating impeller;velocity converted to pressure|diffuser or volute pressure rise^function=increase liquid pressure
axial flow pump^^fluid machine^rotating blades impart momentum|rotor blades;flow approximately parallel to shaft|fluid moves along axis^direction=parallel to shaft
compressor^^fluid machine^raises gas pressure|compresses gas;requires mechanical work input|work supplied to increase pressure^function=increase gas pressure
turbine^^fluid machine^fluid expands or loses hydraulic energy|extracts fluid energy;delivers shaft work|drives rotating shaft^function=extract mechanical work from fluid
heat exchanger^^thermal device^transfers heat between fluid streams|two streams exchange thermal energy;typically separates fluid streams by surface|fluids generally do not mix^function=transfer heat between streams
counterflow heat exchanger^^heat exchanger^streams travel opposite directions|opposing bulk flow direction;maintains temperature driving force along length|more uniform temperature difference^characteristic=opposite stream directions
parallel flow heat exchanger^^heat exchanger^both streams enter same end|streams move same direction;temperature difference generally decreases along length|co-current flow^characteristic=same stream direction
fouling thermal resistance^^heat transfer property^deposit layer on heat exchanger surface|surface deposits;additional heat transfer resistance|reduces overall heat transfer coefficient^effect=increased thermal resistance
thermal contact resistance^^heat transfer property^imperfect contact between solid surfaces|microscopic gaps at interface;temperature jump across interface|additional heat transfer resistance^cause=imperfect thermal contact
heat sink^^thermal component^extended conductive surface|fins or large surface area;dissipates heat to surroundings|enhances convective heat removal^function=remove heat from component
""")
infer=G.infer
