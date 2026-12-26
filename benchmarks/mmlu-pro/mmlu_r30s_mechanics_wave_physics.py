# SPDX-License-Identifier: Apache-2.0
"""Foundational mechanics, oscillations and wave phenomena."""
from mmlu_r30s_common import make_graph
G=make_graph("mechanics_wave_physics_r30","""
inertial reference frame^^reference frame^nonaccelerating coordinate system|frame moving at constant velocity;newton's first law holds|free particles move uniformly^characteristic=zero acceleration
noninertial reference frame^^reference frame^accelerating coordinate system|rotating coordinate frame;fictitious forces needed|inertial forces appear^characteristic=accelerated frame
scalar quantity^^physical quantity^specified by magnitude only|magnitude without direction;no directional components|does not require direction^characteristic=magnitude only
vector quantity^^physical quantity^magnitude and direction|has magnitude and direction;vector addition rules|component representation^characteristic=magnitude and direction
instantaneous velocity^^kinematic quantity^rate of change of position|time derivative of displacement;at a particular instant|instantaneous derivative^unit=meter per second
acceleration^^kinematic quantity^rate of change of velocity|time derivative of velocity;change in speed or direction|velocity changes with time^unit=meter per second squared
angular velocity^^rotational quantity^rate of change of angular displacement|time derivative of angle;radians per unit time|angular displacement per time^unit=radian per second
angular acceleration^^rotational quantity^rate of change of angular velocity|time derivative of angular velocity;change in rotational speed|rotation rate varies^unit=radian per second squared
centripetal acceleration^^kinematic quantity^motion along curved path|motion along circle;directed toward center of curvature|inward radial direction^direction=toward center of curvature
centripetal force^^mechanical force^net inward force|radially inward resultant force;maintains circular motion|causes centripetal acceleration^direction=toward center
static friction^^contact force^prevents relative sliding|surfaces do not slide;adjusts up to limiting value|opposes impending motion^function=oppose impending sliding
kinetic friction^^contact force^surfaces sliding relative to each other|relative sliding occurs;opposes relative sliding direction|resists sliding motion^function=oppose relative sliding
normal force^^contact force^contact interaction;perpendicular to contact surface|normal to surface^direction=perpendicular to surface
tension force^^mechanical force^transmitted through taut string|force along stretched cable;pulls along connector|directed along string^direction=along taut connector
hooke law^^mechanical law^restoring force proportional to displacement|force linear in extension;opposite displacement direction|restoring direction^function=describe linear elastic restoring force
impulse^^mechanical quantity^force integrated over time|integral of force over time;change in linear momentum|equals momentum change^unit=newton second
linear momentum^^mechanical quantity^product of mass and velocity|mass times velocity;conserved in isolated system|conservation without net external force^unit=kilogram meter per second
angular momentum^^rotational quantity^cross product of position and momentum|rotational momentum;conserved without external torque|zero external torque conservation^unit=kilogram meter squared per second
torque^^rotational quantity^cross product of position and force|moment of a force;causes angular acceleration|turning effect of force^unit=newton meter
moment of inertia^^rotational quantity^mass distribution relative to axis|depends on distance from rotation axis;resistance to angular acceleration|rotational inertial property^unit=kilogram meter squared
parallel axis theorem^^rotational theorem^moment of inertia about parallel axis|parallel rotation axes;centroidal inertia plus mass times distance squared|add mass times offset squared^function=transfer moment of inertia between parallel axes
conservative force^^mechanical force^work independent of path|path-independent work;zero work around closed loop|potential energy function exists^characteristic=path-independent work
potential energy^^mechanical energy^depends on configuration|energy of configuration;associated with conservative force|recoverable by conservative work^unit=joule
kinetic energy^^mechanical energy^energy of motion|due to motion;one half mass times speed squared|proportional to square of speed^unit=joule
mechanical power^^mechanical quantity^rate of performing work|work per unit time;force dot velocity|scalar product force times velocity^unit=watt
elastic collision^^collision class^total momentum conserved|momentum conservation;total kinetic energy conserved|kinetic energy unchanged^characteristic=kinetic energy conservation
inelastic collision^^collision class^total momentum conserved|momentum conservation;kinetic energy not conserved|less kinetic energy after collision^characteristic=kinetic energy loss
perfectly inelastic collision^^collision class^objects stick together|bodies merge after collision;share final velocity|common final velocity^characteristic=shared final velocity
simple harmonic motion^^oscillation model^restoring acceleration proportional to displacement|linear restoring force;opposite direction to displacement|acceleration toward equilibrium^characteristic=linear restoring law
damped oscillation^^oscillation model^amplitude decreases with time|amplitude decay;mechanical energy dissipated|dissipative force^effect=oscillation amplitude decay
forced oscillation^^oscillation model^external periodic driving|periodic driving force;response at driving frequency|oscillator driven by external force^cause=external periodic force
natural frequency^^oscillation quantity^frequency of free oscillation|unforced oscillation frequency;determined by system parameters|depends on inertia and stiffness^unit=hertz
quality factor^^oscillation quantity^stored energy relative to energy loss|energy lost per cycle;sharpness of resonance|narrow resonance width^characteristic=dimensionless damping measure
transverse wave^^wave class^medium displacement perpendicular|oscillation perpendicular;direction of propagation|direction of travel^characteristic=perpendicular oscillations
longitudinal wave^^wave class^medium displacement parallel|oscillation parallel;direction of propagation|direction of travel^characteristic=parallel oscillations
standing wave^^wave class^nodes and antinodes|stationary nodes;superposition of opposite traveling waves|oppositely propagating waves^characteristic=stationary nodes
wave node^^wave structure^zero displacement amplitude|zero oscillation amplitude;fixed position in standing wave|stationary point of standing wave^characteristic=zero amplitude
wave antinode^^wave structure^maximum oscillation amplitude|largest displacement amplitude;fixed position in standing wave|stationary point of standing wave^characteristic=maximum amplitude
beat frequency^^wave phenomenon^superposition of nearby frequencies|two slightly different frequencies;periodic amplitude modulation|alternating loudness^characteristic=frequency difference
phase velocity^^wave quantity^speed of constant phase|motion of wave crest;angular frequency divided by wavenumber|omega over k^unit=meter per second
group velocity^^wave quantity^speed of wave packet envelope|velocity of modulation envelope;derivative of angular frequency with wavenumber|d omega by d k^unit=meter per second
wave dispersion^^wave phenomenon^phase speed varies with frequency|frequency-dependent wave speed;different spectral components travel differently|wave packet shape changes^effect=wave packet spreading
""")
infer=G.infer
