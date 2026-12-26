# SPDX-License-Identifier: Apache-2.0
"""Independent continuum physics: fluid mechanics, heat, diffusion, elasticity.

Named boundary conditions and idealizations must be explicit. Forward
solutions are computed from source quantities before reading alternatives;
invalid physical domains and missing assumptions never select an answer.
"""
import math
from .physics_model_support import Model,R,solve_models,TIME,POWER,ANGLE
from .quantity_laws import (
    _PRESSURE,_DENSITY,_DIMLESS,_LENGTH,_SPEED,_ENERGY,_FORCE,_ACCELERATION,
    _MASS,_SPRING_CONSTANT,_FREQUENCY,_TEMPERATURE,
)
from .composed_quantity_laws import _AREA,_FLOW,_VOLUME,_HEAT_CAPACITY

VISCOSITY=(1,-1,-1,0,0,0)
FLOW_RESISTANCE=(1,-4,-1,0,0,0)
THERMAL_K=(1,1,-3,-1,0,0)
HEAT_FLUX=(1,0,-3,0,0,0)
THERMAL_RESISTANCE=(-1,-2,3,1,0,0)
CONVECTION_H=(1,0,-3,-1,0,0)
DIFFUSIVITY=(0,2,-1,0,0,0)
MOL_CONC=(0,-3,0,0,1,0)
MOL_FLUX=(0,-2,-1,0,1,0)
MOL_RATE=(0,0,-1,0,1,0)
DAMPING=(1,0,-1,0,0,0)
ANGULAR_FREQUENCY=(0,0,-1,0,0,0,1)
E_PER_VOL=(1,-1,-2,0,0,0)
A=R(_AREA,"m^2","cross-sectional area","cross sectional area","area","A",domain="positive")
D=R(_LENGTH,"m","slab thickness","thickness","length","L",domain="positive")
RAD=R(_LENGTH,"m","pipe radius","radius","r",domain="positive")
L=R(_LENGTH,"m","pipe length","length","L",domain="positive")
MU=R(VISCOSITY,"Pa*s","dynamic viscosity","viscosity","μ",domain="positive")
DP=R(_PRESSURE,"Pa","pressure drop","pressure difference","ΔP")
K=R(THERMAL_K,"W/m/K","thermal conductivity","conductivity","k",domain="positive")
DT=R(_TEMPERATURE,"K","temperature difference","temperature drop","ΔT")
RHO=R(_DENSITY,"kg/m^3","fluid mass density","fluid density","mass density","density","ρ",domain="positive")
V=R(_SPEED,"m/s","speed","flow speed","flow velocity","velocity")
G=R(_ACCELERATION,"m/s^2","gravitational acceleration","acceleration due to gravity","g",domain="positive")
TIME_IN=R(TIME,"s","elapsed time","duration","time","t",domain="nonnegative")
DIFF=R(DIFFUSIVITY,"m^2/s","diffusion coefficient","diffusivity","D",domain="positive")
Y=R(_PRESSURE,"Pa","Young modulus","Young's modulus","elastic modulus","E",domain="positive")
KSPRING=R(_SPRING_CONSTANT,"N/m","spring constant","stiffness","k",domain="positive")
MASS=R(_MASS,"kg","mass","m",domain="positive")
TEMP=R(_TEMPERATURE,"K","initial temperature","T0",domain="positive")
H=R(CONVECTION_H,"W/m^2/K","heat transfer coefficient","convective heat transfer coefficient","h",domain="positive")


def _poiseuille(x,k):
    resistance=8*x["mu"]*x["l"]/(math.pi*x["r"]**4)
    q=x["dp"]/resistance
    avg=q/(math.pi*x["r"]**2)
    return {"q":q,"avg":avg,"max":2*avg,"res":resistance}[k]

def _bernoulli(x,k):
    v2=x["a1"]*x["v1"]/x["a2"]
    p2=x["p1"] + .5*x["rho"]*(x["v1"]**2-v2*v2)+x["rho"]*x["g"]*(x["z1"]-x["z2"])
    if p2<=0:
        raise ValueError("model predicts nonpositive absolute pressure")
    return {"v2":v2,"p2":p2,"q":x["a1"]*x["v1"]}[k]

def _stokes(x,k):
    speed=(2/9)*(x["particle"]-x["fluid"])*x["g"]*x["r"]**2/x["mu"]
    reynolds=2*x["fluid"]*x["r"]*abs(speed)/x["mu"]
    if reynolds>.1:
        raise ValueError("Stokes creeping-flow limit not established")
    return {"v":speed,"re":reynolds}[k]

def _hydrostatic(x):
    return x["p0"]+x["rho"]*x["g"]*x["h"]

def _isentropic(x,k):
    if x["gamma"]<=1 or x["mach"]<0:
        raise ValueError("invalid ideal gas parameters")
    fac=1+(x["gamma"]-1)*x["mach"]**2/2
    return {"t":1/fac,"p":fac**(-x["gamma"]/(x["gamma"]-1)),"rho":fac**(-1/(x["gamma"]-1))}[k]

def _conduction(x,k):
    resistance=x["l"]/(x["k"]*x["a"])
    q=x["dt"]/resistance
    return {"res":resistance,"q":q,"flux":q/x["a"]}[k]

def _two_slabs(x,k):
    r1=x["l1"]/(x["k1"]*x["a"])
    r2=x["l2"]/(x["k2"]*x["a"])
    q=(x["t1"]-x["t2"])/(r1+r2)
    return {"res":r1+r2,"q":q,"flux":q/x["a"],"interface":x["t1"]-q*r1}[k]

def _cooling(x,k):
    tau=x["cap"]/(x["h"]*x["a"])
    temperature=x["tenv"]+(x["t0"]-x["tenv"])*math.exp(-x["t"]/tau)
    return {"tau":tau,"t":temperature,"q":x["cap"]*(x["t0"]-temperature),
            "power":x["h"]*x["a"]*(temperature-x["tenv"])}[k]

def _diffusion(x,k):
    flux=x["diff"]*(x["c1"]-x["c2"])/x["l"]
    return {"j":flux,"n":flux*x["a"]}[k]

def _brownian(x):
    if x["d"] not in (1,2,3):
        raise ValueError("spatial dimension must be 1, 2, or 3")
    return 2*x["d"]*x["diff"]*x["t"]

def _rod(x,k):
    stress=x["f"]/x["a"]
    strain=stress/x["e"]
    return {"stress":stress,"strain":strain,"dl":x["l"]*strain,
            "stiffness":x["a"]*x["e"]/x["l"],"energy":.5*x["f"]*x["l"]*strain}[k]

def _vessel(x,k):
    if x["thickness"]/x["r"]>.1:
        raise ValueError("not a thin shell")
    hoop=x["p"]*x["r"]/x["thickness"]
    return {"hoop":hoop,"axial":hoop/2}[k]

def _oscillator(x,k):
    omega0=math.sqrt(x["k"]/x["m"])
    alpha=x["b"]/(2*x["m"])
    ratio=alpha/omega0
    if k=="damped":
        if ratio>=1:
            raise ValueError("not an underdamped oscillator")
        return omega0*math.sqrt(1-ratio**2)
    return {"natural":omega0,"ratio":ratio,"critical":2*math.sqrt(x["k"]*x["m"]),"alpha":alpha}[k]

def _sound_doppler(x):
    # Along the line from source to receiver, both velocities use the
    # propagation direction as positive and are measured in medium frame.
    c=x["c"];vs=x["vs"];vo=x["vo"]
    if not abs(vs)<c or not abs(vo)<c:
        raise ValueError("subsonic model was required")
    return x["f"]*(c-vo)/(c-vs)

def _steh(x):
    if x["nu"]<=-1 or x["nu"]>=.5:
        raise ValueError("isotropic stable elasticity requires -1<ν<0.5")
    return x["e"]/(2*(1+x["nu"])),x["e"]/(3*(1-2*x["nu"]))

_MODELS=(
    Model("laminar_poiseuille_pipe",("fully developed laminar Newtonian flow in a rigid circular pipe",
                 "steady fully developed incompressible laminar pipe flow"),
          {"mu":MU,"l":L,"r":RAD,"dp":DP},{
        "q":(R(_FLOW,"m^3/s","signed volume flow rate","volumetric flow rate","flow rate","Q"),"Q=πr⁴ΔP/(8μL)",lambda x:_poiseuille(x,"q")),
        "avg":(R(_SPEED,"m/s","mean axial flow velocity","mean flow velocity","average velocity"),"v_mean=Q/(πr²)",lambda x:_poiseuille(x,"avg")),
        "max":(R(_SPEED,"m/s","centerline velocity","centerline flow velocity"),"v_center=2v_mean",lambda x:_poiseuille(x,"max")),
        "res":(R(FLOW_RESISTANCE,"Pa s/m^3","hydraulic resistance","flow resistance"),"R_h=8μL/(πr⁴)",lambda x:_poiseuille(x,"res"))}),
    Model("steady_inviscid_bernoulli",("steady incompressible inviscid flow along a streamline between two pipe sections",
                 "steady incompressible inviscid flow through two pipe sections"),
          {"rho":RHO,"g":G,
           "a1":R(_AREA,"m^2","upstream area","section 1 area","A1",domain="positive"),
           "a2":R(_AREA,"m^2","downstream area","section 2 area","A2",domain="positive"),
           "v1":R(_SPEED,"m/s","upstream speed","section 1 speed","v1",domain="positive"),
           "p1":R(_PRESSURE,"Pa","upstream absolute pressure","section 1 absolute pressure","P1",domain="positive"),
           "z1":R(_LENGTH,"m","upstream elevation","section 1 elevation","z1"),
           "z2":R(_LENGTH,"m","downstream elevation","section 2 elevation","z2")},{
        "p2":(R(_PRESSURE,"Pa","downstream absolute pressure","section 2 absolute pressure","P2"),"A1v1=A2v2; P2=P1+ρ(v1²−v2²)/2+ρg(z1−z2)",lambda x:_bernoulli(x,"p2")),
        "v2":(R(_SPEED,"m/s","downstream speed","section 2 speed","v2"),"v2=A1v1/A2",lambda x:_bernoulli(x,"v2")),
        "q":(R(_FLOW,"m^3/s","volumetric flow rate","flow rate"),"Q=A1v1",lambda x:_bernoulli(x,"q"))}),
    Model("stokes_terminal_sphere",("rigid sphere settling in a Newtonian fluid in the Stokes creeping-flow limit",
                 "sphere moving at terminal velocity in a Newtonian fluid under Stokes drag"),
          {"particle":R(_DENSITY,"kg/m^3","particle density","sphere density",domain="positive"),
           "fluid":RHO,"mu":MU,"g":G,
           "r":R(_LENGTH,"m","particle radius","sphere radius","radius","r",domain="positive")},{
        "v":(R(_SPEED,"m/s","signed downward terminal velocity","terminal settling velocity","terminal velocity"),"v=2(ρ_s−ρ_f)gr²/(9μ), Reynolds check",lambda x:_stokes(x,"v")),
        "re":(R(_DIMLESS,"1","particle Reynolds number","Reynolds number"),"Re=2ρ_fr|v|/μ",lambda x:_stokes(x,"re"))}),
    Model("hydrostatic_incompressible_column",("homogeneous incompressible fluid at hydrostatic equilibrium","homogeneous static liquid column"),
          {"rho":RHO,"g":G,"p0":R(_PRESSURE,"Pa","absolute surface pressure","surface pressure","P0",domain="nonnegative"),
           "h":R(_LENGTH,"m","depth below surface","depth","h",domain="nonnegative")},{
        "p":(R(_PRESSURE,"Pa","absolute pressure at depth","absolute pressure","pressure"),"P=P0+ρgh",_hydrostatic),
        "pg":(R(_PRESSURE,"Pa","pressure increase relative to surface","hydrostatic pressure difference"),"ΔP=ρgh",lambda x:x["rho"]*x["g"]*x["h"])}),
    Model("ideal_gas_isentropic_stagnation",("calorically perfect ideal gas in isentropic flow",
                 "steady isentropic calorically perfect ideal gas flow"),
          {"gamma":R(_DIMLESS,"1","specific heat ratio","ratio of specific heats","γ",domain="positive"),
           "mach":R(_DIMLESS,"1","Mach number","M",domain="nonnegative")},{
        "t":(R(_DIMLESS,"1","static to stagnation temperature ratio","static temperature to stagnation temperature ratio"),"T/T0=[1+(γ−1)M²/2]⁻¹",lambda x:_isentropic(x,"t")),
        "p":(R(_DIMLESS,"1","static to stagnation pressure ratio","static pressure to stagnation pressure ratio"),"P/P0=[1+(γ−1)M²/2]^(-γ/(γ−1))",lambda x:_isentropic(x,"p")),
        "rho":(R(_DIMLESS,"1","static to stagnation density ratio","static density to stagnation density ratio"),"ρ/ρ0=[1+(γ−1)M²/2]^(-1/(γ−1))",lambda x:_isentropic(x,"rho"))}),
    Model("one_dimensional_steady_conduction",("homogeneous planar slab in one-dimensional steady heat conduction",
                 "plane wall in steady one-dimensional heat conduction"),
          {"l":D,"a":A,"dt":DT,"k":K},{
        "q":(R(POWER,"W","heat transfer rate","signed heat flow rate","heat flow rate"),"Q_dot=kA ΔT/L",lambda x:_conduction(x,"q")),
        "res":(R(THERMAL_RESISTANCE,"K/W","thermal resistance"),"R_th=L/(kA)",lambda x:_conduction(x,"res")),
        "flux":(R(HEAT_FLUX,"W/m^2","heat flux","signed heat flux"),"q=kΔT/L",lambda x:_conduction(x,"flux"))}),
    Model("two_slabs_series_thermal",("two perfectly contacting planar slabs in series under steady one-dimensional heat conduction",
                 "two planar walls in series with perfect thermal contact and steady one-dimensional heat conduction"),
          {"a":A,"l1":R(_LENGTH,"m","first slab thickness","slab 1 thickness","L1",domain="positive"),
           "l2":R(_LENGTH,"m","second slab thickness","slab 2 thickness","L2",domain="positive"),
           "k1":R(THERMAL_K,"W/m/K","first slab conductivity","slab 1 conductivity","k1",domain="positive"),
           "k2":R(THERMAL_K,"W/m/K","second slab conductivity","slab 2 conductivity","k2",domain="positive"),
           "t1":R(_TEMPERATURE,"K","first outer surface temperature","first boundary temperature","T1",domain="positive"),
           "t2":R(_TEMPERATURE,"K","second outer surface temperature","second boundary temperature","T2",domain="positive")},{
        "q":(R(POWER,"W","signed heat flow rate","heat flow rate"),"Q_dot=(T1−T2)/(L1/(k1A)+L2/(k2A))",lambda x:_two_slabs(x,"q")),
        "res":(R(THERMAL_RESISTANCE,"K/W","total thermal resistance","thermal resistance"),"R_th=L1/(k1A)+L2/(k2A)",lambda x:_two_slabs(x,"res")),
        "interface":(R(_TEMPERATURE,"K","interface temperature","contact temperature"),"T_interface=T1−Q_dot L1/(k1A)",lambda x:_two_slabs(x,"interface")),
        "flux":(R(HEAT_FLUX,"W/m^2","heat flux","signed heat flux"),"q=Q_dot/A",lambda x:_two_slabs(x,"flux"))}),
    Model("lumped_thermal_transient",("lumped thermal capacitance body cooling by Newton convection at constant ambient temperature",
                 "lumped capacitance body in Newton cooling with constant ambient temperature"),
          {"cap":R(_HEAT_CAPACITY,"J/K","total heat capacity","heat capacity","C",domain="positive"),"h":H,
           "a":R(_AREA,"m^2","exposed area","surface area","area","A",domain="positive"),"t":TIME_IN,"t0":TEMP,
           "tenv":R(_TEMPERATURE,"K","ambient temperature","environment temperature","T_inf",domain="positive")},{
        "t":(R(_TEMPERATURE,"K","body temperature","temperature at elapsed time","final temperature"),"T(t)=T∞+(T0−T∞)exp(−hAt/C)",lambda x:_cooling(x,"t")),
        "tau":(R(TIME,"s","thermal time constant","time constant"),"τ=C/(hA)",lambda x:_cooling(x,"tau")),
        "q":(R(_ENERGY,"J","heat lost by body","heat lost"),"Q_lost=C(T0−T(t))",lambda x:_cooling(x,"q")),
        "power":(R(POWER,"W","instantaneous heat loss rate","heat loss rate"),"Q_dot=hA(T(t)−T∞)",lambda x:_cooling(x,"power"))}),
    Model("steady_fick_plane",("steady one-dimensional Fick diffusion through a planar membrane without reaction",
                 "steady diffusion across a planar layer with constant diffusivity and no reaction"),
          {"diff":DIFF,"l":D,"a":A,
           "c1":R(MOL_CONC,"mol/m^3","first boundary concentration","side 1 concentration","c1",domain="nonnegative"),
           "c2":R(MOL_CONC,"mol/m^3","second boundary concentration","side 2 concentration","c2",domain="nonnegative")},{
        "j":(R(MOL_FLUX,"mol/m^2/s","signed molar flux from side 1 to side 2","molar flux"),"J=D(c1−c2)/L",lambda x:_diffusion(x,"j")),
        "n":(R(MOL_RATE,"mol/s","signed molar flow from side 1 to side 2","molar flow rate"),"n_dot=AJ",lambda x:_diffusion(x,"n"))}),
    Model("unbiased_brownian_diffusion",("unbiased isotropic free Brownian diffusion","isotropic Brownian motion without drift"),
          {"diff":DIFF,"t":TIME_IN,"d":R(_DIMLESS,"1","spatial dimension","number of spatial dimensions","dimension","d",domain="count")},{
        "msd":(R(_AREA,"m^2","mean squared displacement","mean square displacement"),"<r²>=2dDt",_brownian),
        "rms":(R(_LENGTH,"m","root mean square displacement","rms displacement"),"r_rms=sqrt(2dDt)",lambda x:math.sqrt(_brownian(x)))}),
    Model("hookean_axial_rod",("uniform linear elastic rod under uniaxial axial load","linearly elastic prismatic rod under uniaxial axial loading"),
          {"a":A,"e":Y,"l":R(_LENGTH,"m","original length","rod length","length","L",domain="positive"),
           "f":R(_FORCE,"N","signed tensile force","axial force","signed axial load","F")},{
        "stress":(R(_PRESSURE,"Pa","signed axial stress","axial stress"),"σ=F/A",lambda x:_rod(x,"stress")),
        "strain":(R(_DIMLESS,"1","signed axial strain","axial strain"),"ε=σ/E",lambda x:_rod(x,"strain")),
        "dl":(R(_LENGTH,"m","change in length","axial extension","signed extension"),"ΔL=FL/(AE)",lambda x:_rod(x,"dl")),
        "stiffness":(R(_SPRING_CONSTANT,"N/m","axial stiffness","stiffness"),"k=AE/L",lambda x:_rod(x,"stiffness")),
        "energy":(R(_ENERGY,"J","elastic strain energy","strain energy"),"U=F²L/(2AE)",lambda x:_rod(x,"energy"))}),
    Model("closed_thin_cylindrical_pressure_vessel",("closed-end thin-walled cylindrical pressure vessel",
                 "thin-walled closed cylindrical vessel under internal gauge pressure"),
          {"p":R(_PRESSURE,"Pa","internal gauge pressure","internal pressure difference","gauge pressure","p",domain="nonnegative"),
           "r":R(_LENGTH,"m","mean wall radius","mean radius","radius","r",domain="positive"),
           "thickness":R(_LENGTH,"m","wall thickness","thickness","t",domain="positive")},{
        "hoop":(R(_PRESSURE,"Pa","hoop stress","circumferential stress"),"σ_h=pr/t",lambda x:_vessel(x,"hoop")),
        "axial":(R(_PRESSURE,"Pa","axial membrane stress","longitudinal membrane stress","longitudinal stress","axial stress"),"σ_l=pr/(2t) for closed ends",lambda x:_vessel(x,"axial"))}),
    Model("viscously_damped_linear_oscillator",("viscously damped linear mechanical oscillator","linearly damped mass spring oscillator"),
          {"m":MASS,"k":KSPRING,"b":R(DAMPING,"kg/s","viscous damping coefficient","damping coefficient","b",domain="nonnegative")},{
        "natural":(R(ANGULAR_FREQUENCY,"rad/s","undamped natural angular frequency","natural angular frequency"),"ω0=sqrt(k/m)",lambda x:_oscillator(x,"natural")),
        "damped":(R(ANGULAR_FREQUENCY,"rad/s","damped angular frequency","damped oscillation angular frequency"),"ω_d=sqrt(k/m−(b/(2m))²)",lambda x:_oscillator(x,"damped")),
        "ratio":(R(_DIMLESS,"1","damping ratio"),"ζ=b/(2sqrt(km))",lambda x:_oscillator(x,"ratio")),
        "critical":(R(DAMPING,"kg/s","critical damping coefficient"),"b_c=2sqrt(km)",lambda x:_oscillator(x,"critical")),
        "alpha":(R(_FREQUENCY,"1/s","amplitude exponential decay constant","amplitude decay coefficient"),"α=b/(2m)",lambda x:_oscillator(x,"alpha"))}),
    Model("acoustic_doppler_medium_frame",("one-dimensional subsonic acoustic Doppler effect with positive velocities in propagation direction",
                 "subsonic sound Doppler effect with signed source and observer velocities along the wave propagation direction"),
          {"c":R(_SPEED,"m/s","sound speed in medium","sound speed","speed of sound","c",domain="positive"),
           "f":R(_FREQUENCY,"Hz","emitted sound frequency","emitted frequency","source frequency","f",domain="positive"),
           "vs":R(_SPEED,"m/s","signed source velocity in medium frame","signed source velocity","source velocity","v_s"),
           "vo":R(_SPEED,"m/s","signed observer velocity in medium frame","signed observer velocity","observer velocity","v_o")},{
        "fobs":(R(_FREQUENCY,"Hz","observed frequency","received frequency"),"f_obs=f_s(c−v_o)/(c−v_s)",_sound_doppler)}),
    Model("isotropic_elastic_moduli",("homogeneous stable isotropic linearly elastic solid","isotropic linear elastic material"),
          {"e":Y,"nu":R(_DIMLESS,"1","Poisson ratio","Poisson's ratio","ν")},{
        "shear":(R(_PRESSURE,"Pa","shear modulus","rigidity modulus"),"G=E/(2(1+ν))",lambda x:_steh(x)[0]),
        "bulk":(R(_PRESSURE,"Pa","bulk modulus"),"K=E/(3(1−2ν))",lambda x:_steh(x)[1])}),
)

def find_continuum_transport_models(question,choices):
    return solve_models(_MODELS,question,choices)
