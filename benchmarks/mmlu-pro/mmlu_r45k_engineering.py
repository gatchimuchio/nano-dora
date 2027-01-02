# SPDX-License-Identifier: Apache-2.0
ROWS = """
Young modulus|elastic material property|component=axial normal stress over axial strain|function=measures uniaxial elastic stiffness
shear modulus|elastic material property|component=shear stress over shear strain|function=measures elastic shear stiffness
bulk modulus|elastic material property|component=pressure change over fractional volume compression|function=measures volumetric elastic stiffness
Poisson ratio|elastic material property|component=negative lateral strain divided by axial strain|function=measures transverse contraction response
creep|time dependent material deformation|characteristic=progressive deformation under sustained load|target=material under prolonged stress
stress relaxation|time dependent material behavior|characteristic=stress decreases while strain held fixed|target=viscoelastic material response
hardness|material mechanical property|characteristic=resistance to localized permanent indentation|function=compares local deformation resistance
brittleness|material mechanical property|characteristic=fracture occurs with little plastic deformation|target=material failure behavior
fracture toughness|material mechanical property|characteristic=resistance to crack extension under loading|function=characterizes flaw tolerance
strain hardening|material strengthening mechanism|cause=plastic deformation changes dislocation structure|effect=increased resistance to further deformation
annealing|material heat treatment concept|characteristic=thermal exposure promotes microstructural equilibration|effect=can reduce residual stress or hardness
recrystallization|material microstructural process|cause=thermal activation after prior plastic deformation|product=new relatively strain free grains
grain boundary|material microstructure feature|location=interface between differently oriented crystals|effect=affects transport and deformation behavior
solid solution|material phase concept|characteristic=solute incorporated within host crystalline lattice|component=host and dissolved atomic species
interstitial defect|crystal defect|characteristic=extra atom occupies nonlattice site|location=interstitial space of crystal
vacancy defect|crystal defect|characteristic=expected atomic lattice site is empty|location=regular crystal lattice position
edge dislocation|crystal line defect|characteristic=extra half plane of atoms terminates|target=local distortion of crystal lattice
screw dislocation|crystal line defect|characteristic=helical atomic planes surround dislocation line|target=local distortion of crystal lattice
stress concentration|structural mechanics concept|cause=geometric discontinuities alter stress distribution|effect=localized amplified stress near feature
factor of safety|engineering design measure|component=allowable capacity relative to required load|function=provides design margin against specified failure
buckling|structural instability|characteristic=lateral deformation grows beyond critical load|target=slender compressively loaded member
cantilever beam|structural beam type|characteristic=fixed at one end free at other|target=loads carried through fixed support
simply supported beam|structural beam type|component=ideal pin and roller supports|characteristic=allows end rotation under load
neutral axis|beam bending concept|location=line of zero longitudinal bending strain|target=cross section under bending
section modulus|section geometry measure|component=second area moment divided by extreme distance|function=relates bending moment to extreme stress
torsion|mechanical loading mode|cause=torque applied about member axis|effect=twisting deformation with shear stress
deflection|structural displacement quantity|characteristic=displacement relative to undeformed position|target=point of loaded member
free body diagram|engineering mechanics representation|component=isolated body and external forces|function=identifies force and moment balances
centroid|geometric section quantity|characteristic=weighted center of geometric region|target=area volume or line distribution
rolling bearing|mechanical bearing type|component=rolling elements between raceways|function=supports load with reduced sliding friction
plain bearing|mechanical bearing type|characteristic=relative motion through sliding interface|function=supports rotating or translating member
journal bearing|plain bearing type|target=radial load on rotating shaft|component=shaft journal and bearing surface
thrust bearing|mechanical bearing type|target=axial load along shaft direction|function=restrains relative axial movement
spur gear|gear type|characteristic=straight teeth parallel to gear axis|target=parallel axis rotary power transmission
helical gear|gear type|characteristic=teeth inclined relative to gear axis|effect=gradual engagement with axial force component
bevel gear|gear type|characteristic=toothed surfaces on approximate cones|target=power transfer between intersecting axes
worm gear|gear type|component=screw like worm and toothed wheel|function=transfers motion between skew axes
belt drive|power transmission mechanism|component=flexible belt around pulley wheels|function=transmits rotary motion by friction or engagement
coupling|shaft transmission component|component=connection between rotating shafts|function=transmits torque between shafts
clutch|shaft transmission component|characteristic=selectively engages power transfer|function=connects or disconnects rotating drive
centrifugal pump|fluid machine|component=rotating impeller and flow casing|function=adds fluid energy via rotating flow
positive displacement pump|fluid machine|characteristic=traps and displaces bounded fluid volume|function=moves fluid by cyclic volume change
compressor|fluid machine|target=gas or vapor working medium|function=increases fluid pressure through work input
turbine|energy conversion fluid machine|input=flowing fluid with available energy|function=converts fluid energy to shaft work
fan|fluid machine|characteristic=delivers comparatively modest pressure increase|function=moves large gaseous volume flow
cavitation|fluid flow phenomenon|cause=local pressure falls below vapor pressure|effect=vapor cavities form and may collapse
NPSH|pump suction measure|characteristic=suction head above vapor pressure head|function=assesses cavitation margin under specified conditions
laminar flow|fluid flow regime|characteristic=orderly motion in adjacent fluid layers|target=viscous fluid velocity field
turbulent flow|fluid flow regime|characteristic=irregular fluctuations and mixing occur|target=unsteady fluid velocity field
Reynolds number|fluid dynamics dimensionless quantity|component=inertial effects relative to viscous effects|function=characterizes similarity and flow regime
Mach number|compressible flow dimensionless quantity|component=flow speed divided by local sound speed|function=characterizes compressibility flow regime
Prandtl number|heat transfer dimensionless quantity|component=momentum diffusivity relative to thermal diffusivity|function=compares velocity and thermal diffusion
Nusselt number|heat transfer dimensionless quantity|component=convective transfer relative to conductive scale|function=characterizes convective heat transfer
conduction|heat transfer mode|characteristic=energy transfers through material temperature gradients|target=thermal transport without bulk flow requirement
convection|heat transfer mode|characteristic=thermal transport coupled with fluid motion|target=heat exchange between fluid and surface
thermal radiation|heat transfer mode|characteristic=energy transfers through electromagnetic emission|function=enables heat transfer across vacuum
thermal resistance|heat transfer quantity|component=temperature difference divided by heat rate|function=represents opposition to heat transfer
thermal conductivity|material transport property|characteristic=links conductive flux to temperature gradient|unit=watts per meter kelvin
specific heat capacity|thermal property|component=heat per mass per temperature increase|unit=joules per kilogram kelvin
latent heat|phase change thermal quantity|characteristic=energy exchanged during phase transition|target=material undergoing specified transition
closed system|thermodynamic system type|characteristic=mass does not cross system boundary|effect=energy may cross system boundary
open system|thermodynamic system type|characteristic=mass may cross chosen boundary|target=control volume with interacting surroundings
isolated system|thermodynamic system type|characteristic=neither matter nor energy crosses boundary|target=system separated from exchanges
control volume|thermodynamic analysis object|characteristic=specified spatial region with boundary|function=applies mass and energy balance to flows
feedforward control|control architecture|characteristic=uses measured disturbance or reference information|function=acts before output error is observed
feedback control|control architecture|characteristic=observed output influences subsequent control action|function=adjusts action using system response
proportional control|controller mode|characteristic=action scaled to present error|target=instantaneous tracking error
integral control|controller mode|characteristic=action depends on accumulated error|function=can eliminate steady offset in stable loops
derivative control|controller mode|characteristic=action depends on rate of error change|function=provides anticipatory damping contribution
transfer function|linear system representation|characteristic=output transform over input transform at zero initial conditions|target=linear time invariant system
step response|system response|input=step change in system input|function=characterizes transient and steady response
overshoot|control response quantity|characteristic=output exceeds final target value|target=transient response to changed reference
settling time|control response quantity|characteristic=time until response stays within tolerance band|target=transient decay toward target
steady state error|control response quantity|characteristic=long run discrepancy between reference and output|target=stable response to specified reference
"""
