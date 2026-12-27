# SPDX-License-Identifier: Apache-2.0
"""Typed independent engineering knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_engineering", """
Bode sensitivity integral^^engineering concept^integral constrains closed loop sensitivity across frequency for suitable feedback systems;attenuation in one band may require amplification elsewhere^function=characterize feedback performance tradeoffs;characteristic=frequency-domain sensitivity conservation constraint
nonminimum phase zero^^engineering concept^system zero in unstable region of complex plane;can impose inverse response and bandwidth limitation^effect=performance limitation on achievable tracking response;characteristic=unstable transmission zero
right half plane pole^^engineering concept^continuous time linear system has pole with positive real component;unforced response includes exponentially growing mode unless uncoupled^effect=possible unstable natural response;location=right half of complex plane
integrator antiwindup^anti-windup|integrator windup prevention^engineering concept^actuator saturation can cause integral state accumulation;feedback or clamping limits accumulation^function=reduce post-saturation controller recovery delay;stimulus=actuator saturation
deadbeat control^^engineering concept^discrete controller drives state or error to target in finite samples under model conditions;closed loop poles placed at origin for ideal systems^function=achieve finite-step settling;characteristic=poles at origin under ideal model
balanced truncation^^engineering concept^state-space realization balances controllability and observability measures;states with small Hankel singular values are removed^function=construct lower order approximation;characteristic=joint controllability-observability reduction
modal assurance criterion^^engineering concept^compares two measured or modeled mode shape vectors;normalized squared inner product quantifies shape similarity^function=assess correlation between modal shapes;characteristic=dimensionless modal correlation
experimental modal analysis^^engineering concept^measures dynamic response to controlled excitation;identifies natural frequencies damping and mode shapes^function=identify structural vibration properties;product=modal parameters
Newmark beta method^Newmark method^engineering concept^stepwise integration of structural acceleration and velocity;uses parameterized update equations for displacement^function=integrate structural dynamic equations;characteristic=implicit or explicit time stepping family
Rayleigh damping model^^engineering concept^damping matrix is linear combination of mass and stiffness matrices;modal damping ratio varies with modal frequency^function=approximate proportional structural damping;component=mass and stiffness matrices
Rainflow cycle counting^^engineering concept^converts variable-amplitude loading record into load cycles;counts closed hysteresis-like ranges for cumulative damage analysis^function=quantify fatigue cycle distribution;input=variable-amplitude load history
critical plane fatigue criterion^^engineering concept^examines stress or strain histories on material plane orientations;damage correlated with most damaging plane^function=assess multiaxial fatigue damage;characteristic=orientation-dependent damage
brazed plate heat exchanger^^engineering concept^stacked corrugated plates joined by brazing;alternating flow channels transfer heat across thin metal walls^component=corrugated brazed plates;function=transfer heat between separated fluid streams
hydraulic accumulator bladder^^engineering concept^gas and hydraulic liquid separated by flexible bladder;compressed gas stores hydraulic energy^component=bladder separator;function=buffer hydraulic pressure and store energy
backlash compensation^^engineering concept^drive mechanism contains clearance between mating transmission elements;controller or mechanism adjusts motion to reduce lost movement^function=reduce position error due to drivetrain clearance;stimulus=mechanical backlash
eddy current displacement sensor^^engineering concept^alternating magnetic field induces currents in conductive target;coil impedance changes with target distance^function=measure noncontact displacement of conductor;characteristic=eddy-current impedance variation
LVDT differential transformer^^engineering concept^movable magnetic core couples primary and secondary coils;difference between secondary voltages indicates axial displacement^function=measure linear displacement;component=movable magnetic core
hot wire anemometry^^engineering concept^electrically heated thin wire transfers heat to measured fluid;resistance or heating power varies with flow velocity^function=measure fluid velocity;characteristic=convective cooling of heated wire
strain rosette^^engineering concept^multiple strain gauges arranged at distinct orientations;combines measured components to determine in-plane strain state^function=resolve in-plane strain components;component=oriented strain gauges
digital image correlation^DIC measurement^engineering concept^tracks surface texture in sequential deformation images;correlation estimates displacement and strain fields^function=measure full-field deformation;input=images of textured surface
""")
infer = G.infer
