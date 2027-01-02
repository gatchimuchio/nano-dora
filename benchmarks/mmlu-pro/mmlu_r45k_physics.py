# SPDX-License-Identifier: Apache-2.0
ROWS = """
displacement|kinematic vector quantity|component=final position minus initial position|unit=meters in SI units
distance traveled|kinematic scalar quantity|characteristic=total length along actual trajectory|unit=meters in SI units
velocity|kinematic vector quantity|characteristic=time derivative of position vector|unit=meters per second
speed|kinematic scalar quantity|component=magnitude of velocity vector|unit=meters per second
acceleration|kinematic vector quantity|characteristic=time derivative of velocity vector|unit=meters per second squared
momentum|mechanical vector quantity|component=mass multiplied by velocity in nonrelativistic mechanics|unit=kilogram meters per second
linear impulse|mechanical vector quantity|component=time integral of net force|effect=equals change of linear momentum
force|mechanical vector quantity|characteristic=interaction changes momentum of object|unit=newtons in SI units
torque|rotational mechanical quantity|component=position vector crossed with force|unit=newton meters in SI
angular momentum|rotational mechanical quantity|component=position crossed with linear momentum for particle|unit=kilogram meters squared per second
angular velocity|rotational kinematic quantity|characteristic=rate of change of angular orientation|unit=radians per second
angular acceleration|rotational kinematic quantity|characteristic=rate of change of angular velocity|unit=radians per second squared
kinetic energy|mechanical energy quantity|characteristic=energy associated with object motion|unit=joules in SI units
gravitational potential energy|mechanical energy quantity|characteristic=energy associated with relative gravitational configuration|target=objects interacting through gravity
elastic potential energy|mechanical energy quantity|characteristic=stored energy of reversible deformation|target=elastic springs and materials
mechanical work|mechanical scalar quantity|component=line integral of force along displacement|unit=joules in SI units
mechanical power|mechanical scalar quantity|characteristic=rate of mechanical work transfer|unit=watts in SI units
conservative force|mechanical force class|characteristic=work independent of path endpoints fixed|effect=closed path work equals zero
nonconservative force|mechanical force class|characteristic=work depends on path traversed|target=mechanical forces without global potential
static friction|contact force type|characteristic=opposes impending relative surface sliding|target=surfaces not sliding relative to each other
kinetic friction|contact force type|characteristic=opposes actual relative surface sliding|target=surfaces moving across contact
centripetal acceleration|kinematic vector quantity|characteristic=acceleration directed toward curvature center|target=motion along curved trajectory
Newton first law|classical mechanical law|characteristic=velocity persists absent net external force|target=motion in inertial reference frames
Newton second law|classical mechanical law|characteristic=net force equals momentum time derivative|target=motion in inertial reference frames
Newton third law|classical mechanical law|characteristic=interaction force pair equal and opposite|target=forces on interacting distinct bodies
conservation of momentum|mechanical conservation law|characteristic=total momentum constant without external impulse|target=isolated or force balanced system
conservation of angular momentum|mechanical conservation law|characteristic=angular momentum constant without net external torque|target=system relative to specified origin
elastic collision|collision category|characteristic=total kinetic energy conserved during collision|target=isolated interacting body system
inelastic collision|collision category|characteristic=total kinetic energy not conserved mechanically|target=interacting body system
perfectly inelastic collision|collision category|characteristic=bodies share final velocity after interaction|effect=maximum kinetic energy loss for given momenta
simple harmonic motion|oscillation category|characteristic=restoring acceleration proportional to negative displacement|target=linear undamped oscillator
resonance|oscillation phenomenon|characteristic=large response near characteristic driving frequency|cause=periodic forcing coupled to natural mode
damping|oscillation phenomenon|characteristic=oscillation energy decreases over time|cause=dissipative interactions in oscillator
amplitude|oscillation quantity|characteristic=maximum displacement from reference position|target=periodic oscillatory motion
frequency|periodic motion quantity|characteristic=cycles completed per unit time|unit=hertz in SI units
wavelength|wave quantity|characteristic=spatial period of repeating wave|unit=meters in SI units
phase difference|wave quantity|characteristic=relative angular offset of periodic motions|unit=radians or angular degrees
transverse wave|wave category|characteristic=disturbance perpendicular to propagation direction|target=wave polarization relative to travel
longitudinal wave|wave category|characteristic=disturbance parallel to propagation direction|target=wave motion along travel axis
standing wave|wave phenomenon|characteristic=fixed nodes and antinodes occur|cause=superposition of opposing traveling waves
interference|wave phenomenon|cause=superposition of coherent or overlapping waves|effect=combined amplitude varies with relative phase
diffraction|wave phenomenon|characteristic=wave spreads around aperture or obstruction|target=wave propagation near spatial boundaries
Doppler effect|wave phenomenon|cause=relative source observer motion|effect=observed frequency differs from emitted frequency
refraction|wave phenomenon|cause=change of wave speed across interface|effect=propagation direction can change
reflection|wave phenomenon|characteristic=wave returns from encountered boundary|target=interface interacting with incident wave
refractive index|optical quantity|component=vacuum light speed divided by phase speed|function=characterizes optical propagation in medium
Snell law|optical refraction relation|characteristic=indices times sine angles are equal|target=refraction across stationary planar interface
total internal reflection|optical phenomenon|characteristic=no transmitted propagating ray above critical angle|target=incidence from higher to lower index
polarization|transverse wave property|characteristic=orientation of transverse oscillation|target=electromagnetic or other transverse wave
photoelectric effect|quantum optical phenomenon|cause=absorption of sufficiently energetic photons|effect=electrons are emitted from material
Compton scattering|quantum optical phenomenon|characteristic=photon wavelength changes through charged particle scattering|target=photon electron energy momentum exchange
de Broglie wavelength|quantum wave quantity|component=Planck constant divided by momentum magnitude|function=relates matter momentum with wavelength
Heisenberg uncertainty principle|quantum principle|characteristic=noncommuting observables can impose simultaneous uncertainty bounds|target=canonically conjugate observables
superposition principle|quantum principle|characteristic=linear combinations of admissible states form states|target=quantum state representation
quantum entanglement|quantum state property|characteristic=joint state cannot be factored into subsystem states|target=correlated composite quantum system
quantum tunneling|quantum phenomenon|characteristic=nonzero transmission through classically forbidden region|target=wavefunction across potential barrier
Pauli exclusion principle|quantum principle|characteristic=identical fermions cannot share one single particle quantum state|target=antisymmetric fermion states
boson|quantum particle category|characteristic=integer spin and symmetric exchange statistics|target=particles obeying Bose Einstein statistics
fermion|quantum particle category|characteristic=half integer spin and antisymmetric exchange statistics|target=particles obeying Fermi Dirac statistics
electric field|electromagnetic vector quantity|component=force per positive test charge|unit=newtons per coulomb
electric potential|electromagnetic scalar quantity|characteristic=electric potential energy per charge|unit=volts in SI units
capacitance|electromagnetic circuit quantity|component=stored charge relative to potential difference|unit=farads in SI units
resistance|electrical circuit quantity|characteristic=potential difference to current ratio under specified conditions|unit=ohms in SI units
conductance|electrical circuit quantity|component=reciprocal of electrical resistance|unit=siemens in SI units
electric current|electrical circuit quantity|characteristic=rate of charge passing cross section|unit=amperes in SI units
current density|electromagnetic vector quantity|characteristic=charge flow per unit cross sectional area|unit=amperes per square meter
magnetic flux|electromagnetic quantity|component=surface integral of magnetic flux density|unit=webers in SI units
magnetic flux density|electromagnetic vector quantity|characteristic=magnetic field entering Lorentz force relation|unit=teslas in SI units
inductance|electromagnetic circuit quantity|component=flux linkage relative to circuit current|unit=henries in SI units
Faraday induction law|electromagnetic law|characteristic=induced electromotive force relates to flux change|target=changing linked magnetic flux
Lenz law|electromagnetic law|characteristic=induced effects oppose generating flux change|target=direction of electromagnetic induction
Kirchhoff current law|circuit analysis law|characteristic=algebraic incoming and outgoing currents balance|target=lumped circuit junctions
Kirchhoff voltage law|circuit analysis law|characteristic=voltage changes sum to zero in lumped closed loop|target=lumped circuit loop analysis
Ohm law|electrical constitutive law|characteristic=voltage proportional to current at fixed resistance|target=ohmic circuit element
Joule heating|electrical energy phenomenon|cause=electrical current through resistive material|effect=electrical energy converts to thermal energy
electromagnetic induction|electromagnetic phenomenon|cause=changing magnetic flux or moving conducting circuit|effect=electromotive force produced in circuit
Maxwell equations|electromagnetic field equations|component=two divergence and two curl relations|function=describe classical electromagnetic field dynamics
"""
