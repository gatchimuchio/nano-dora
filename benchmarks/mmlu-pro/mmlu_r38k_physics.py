# SPDX-License-Identifier: Apache-2.0
"""Typed independent physics knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_physics", """
Kramers Kronig dispersion relations^Kramers-Kronig relations^physical concept^causal linear response connects real and imaginary parts of susceptibility;frequency-domain integral transforms relate absorption and dispersion^function=relate dispersive and absorptive response components;characteristic=causal analytic response
Fano resonance profile^Fano line shape^physical concept^discrete excitation interferes with continuum scattering path;interference produces asymmetric line shape^cause=interference of discrete and continuum channels;effect=asymmetric spectral resonance
Breit Wigner line shape^Breit-Wigner resonance^physical concept^isolated unstable state has characteristic resonance energy and width;Lorentzian intensity follows simple resonant denominator^characteristic=isolated resonance line shape;function=describe resonant scattering cross section
Bloch oscillation^^physical concept^wave packet in periodic lattice subject to constant force;crystal momentum traverses Brillouin zone and velocity oscillates^cause=constant force in periodic potential;effect=periodic velocity oscillation
Landau Zener transition^^physical concept^two energy levels approach an avoided crossing during driven evolution;transition probability depends on coupling and sweep rate^function=estimate nonadiabatic transition probability;characteristic=driven avoided crossing
adiabatic geometric phase^Berry phase^physical concept^cyclic parameter evolution produces phase beyond dynamical phase;depends on path in parameter space^characteristic=geometrical contribution to quantum phase;cause=cyclic parameter transport
Aharonov Bohm phase^^physical concept^charged matter wave phase depends on vector potential along path;interference can change even with zero field along propagation paths^effect=relative interference phase shift;characteristic=gauge-invariant flux-dependent phase difference
Pancharatnam phase^^physical concept^relative optical polarization states acquire geometrical phase under cyclic changes;phase linked to trajectory on polarization sphere^cause=cyclic polarization transformation;characteristic=polarization geometrical phase
Gouy phase shift^^physical concept^focused beam acquires additional phase near focal region;phase differs from corresponding plane wave propagation^location=beam focus;characteristic=focus-induced phase variation
Goos Hanchen shift^Goos-Hänchen displacement^physical concept^finite beam undergoes total internal reflection at interface;reflected beam exhibits lateral displacement from geometrical reflection point^cause=angle-dependent reflection phase;effect=lateral displacement of reflected beam
Imbert Fedorov shift^^physical concept^finite reflected light beam shows polarization-dependent transverse displacement;shift occurs perpendicular to plane of incidence^direction=perpendicular to plane of incidence;cause=polarization-dependent reflection phase
Sagnac effect^^physical concept^counterpropagating waves traverse rotating closed path;rotation produces differential phase or transit time^cause=rotation of closed propagation loop;effect=counterpropagating travel difference
Sommerfeld radiation condition^^physical concept^outgoing wave solution satisfies asymptotic far-field behavior;excludes waves arriving from infinity in specified scattering problem^function=select physically outgoing wave solution;characteristic=far-field boundary constraint
Debye Waller factor^^physical concept^thermal or static positional fluctuations attenuate coherent scattering amplitude;attenuation increases with scattering momentum transfer for Gaussian displacement distribution^cause=positional fluctuations;effect=reduced coherent diffraction intensity
Stark broadening^^physical concept^electric microfields perturb emitting or absorbing atoms;spectral line width depends on electric environment^cause=electric fields;effect=spectral line broadening
Dicke narrowing^^physical concept^frequent velocity-changing collisions constrain molecular displacement during light interaction;Doppler line width can decrease relative to free ballistic motion^cause=velocity-changing collisions;effect=reduced effective Doppler broadening
Mossbauer recoil free emission^Mössbauer recoil-free emission^physical concept^nuclear gamma transition occurs in solid lattice;momentum recoil can be taken up by whole lattice without exciting phonons^characteristic=recoil-free nuclear resonance;location=solid lattice
Casimir Lifshitz interaction^^physical concept^electromagnetic fluctuations interact with material boundaries and dielectric response;force depends on geometry temperature and material properties^cause=electromagnetic fluctuation modes;effect=interaction force between bodies
critical slowing down^^physical concept^relaxation time grows near continuous phase transition or stability threshold;restoring dynamics become weak^cause=vanishing restoring rate near criticality;effect=increased relaxation time
Kibble Zurek mechanism^Kibble-Zurek scaling^physical concept^system driven across continuous transition has finite relaxation rate;nonequilibrium correlation length controls defect density scaling^function=estimate topological defect formation in quenches;cause=loss of adiabatic following near criticality
""")
infer = G.infer
