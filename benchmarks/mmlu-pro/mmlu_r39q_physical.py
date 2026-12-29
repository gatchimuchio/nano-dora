# SPDX-License-Identifier: Apache-2.0
"""Scoped abstract physics and engineering models, consistent input units throughout."""
from mmlu_r39q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

# PHYSICS
def pendulum(m,M,v,g):
    positive(m,M,g);nonnegative(v)
    u=m*v/(m+M);h=u*u/(2*g)
    return u,h,m*v*v/2-(m+M)*u*u/2
add("ideal horizontal inelastic collision where a moving mass joins a suspended stationary mass before frictionless rise to a momentarily stationary turning point",
    {"m":S("moving mass"),"M":S("stationary suspended mass"),"v":S("initial speed"),"g":S("gravitational acceleration")},
    "inelastic_pendulum_rise","Conserve horizontal momentum during sticking and mechanical energy during subsequent swing.",
    pendulum,("combined speed after contact","maximum vertical rise","mechanical energy lost during collision"))

def curie(c,t,h):
    positive(c,t)
    chi=c/t
    return chi,chi*h
add("ideal paramagnetic material following curie law with linear magnetization response",
    {"c":S("curie constant"),"t":S("absolute temperature"),"h":S("signed applied field strength")},
    "curie_paramagnetic_response","Curie susceptibility varies inversely with absolute temperature; linear magnetization follows applied field.",
    curie,("magnetic susceptibility","signed magnetization"))

def coulomb_drop(w,b,e):
    positive(w);nonnegative(b);nz(e)
    return (w-b)/e,abs((w-b)/e)
add("abstract stationary charged droplet under downward weight upward buoyancy and upward positive signed vertical electric field",
    {"w":S("downward weight magnitude"),"b":S("upward buoyancy magnitude"),"e":S("signed vertical electric field")},
    "charged_drop_force_balance","Vertical force balance equates weight minus buoyancy to signed charge times field.",
    coulomb_drop,("signed electric charge","absolute electric charge"))

def dipole(m,b,c):
    nonnegative(m,b);between(c,-1,1)
    return -m*b*c,m*b*sqrt(1-c*c)
add("ideal permanent magnetic dipole in uniform external field with supplied orientation cosine",
    {"m":S("magnetic dipole moment magnitude"),"b":S("magnetic flux density magnitude"),"c":S("cosine of dipole field angle")},
    "magnetic_dipole_orientation","Dipole energy is negative moment dot field; torque magnitude is moment times field times sine.",
    dipole,("magnetic orientation potential energy",approx("magnetic torque magnitude")))

# ENGINEERING
def belt(mu,th,t):
    nonnegative(mu,th);positive(t)
    if mu*th>40:raise ValueError("exponential range")
    tight=float(t)*math.exp(float(mu*th))
    return tight,tight-float(t)
add("ideal dry flexible friction belt at impending slip with wrap angle in radians",
    {"mu":S("friction coefficient"),"th":S("wrap angle in radians"),"t":S("slack side tension")},
    "capstan_belt_tensions","Euler belt friction relation gives tight side tension from the slip threshold.",
    belt,(approx("tight side tension"),approx("effective tension difference")))

def bearing(c,p,s):
    positive(c,p,s)
    life=(c/p)**3
    return life,life*10**6/(60*s)
add("ideal rated ball bearing life calculation with constant equivalent load and speed in revolutions per minute",
    {"c":S("dynamic load rating"),"p":S("equivalent constant load"),"s":S("rotation speed rpm")},
    "ball_bearing_rating_life","Nominal L10 life in million revolutions scales as the cube of rating-to-load; convert by rotational speed.",
    bearing,("rated life million revolutions","rated life hours"))

def vessel(p,r,t):
    positive(p,r,t)
    if t/r>F(1,10):raise ValueError("outside thin wall idealization")
    return p*r/t,p*r/(2*t)
add("ideal closed thin walled circular cylinder under internal gauge pressure",
    {"p":S("internal gauge pressure"),"r":S("mean cylinder radius"),"t":S("uniform wall thickness")},
    "thin_wall_cylinder_membrane","Hoop equilibrium and axial end-force equilibrium give thin-wall membrane stresses.",
    vessel,("hoop membrane stress","axial membrane stress"))

def springs(k,f):
    positive(*k);nonnegative(f)
    disp=tuple(f/x for x in k);compliance=sum(F(1)/x for x in k)
    return 1/compliance,disp,sum(disp)
add("ideal linear springs in a single series chain carrying common applied tensile force",
    {"k":V("spring stiffness vector"),"f":S("applied tensile force")},
    "series_spring_chain","Series springs share force; displacement and compliances sum.",
    springs,("equivalent stiffness",vv("individual extension vector"),"total extension"))
