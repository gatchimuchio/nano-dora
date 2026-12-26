# SPDX-License-Identifier: Apache-2.0
"""Independent nonlinear mechanics, orbital, gas dynamics and statistical thermodynamics."""
import math
from .physics_model_support import Model,R,ANGLE,ANGULAR_RATE,TIME,POWER
from .extended_physical_support import solve_extended_models
from .quantity_laws import _DIMLESS,_MASS,_LENGTH,_SPEED,_ENERGY,_TEMPERATURE,_PRESSURE,_FORCE,_AMOUNT,_ACCELERATION,_DENSITY,_VOLUME

_G=6.67430e-11
_C=299792458.
_R=8.31446261815324
_K=1.380649e-23
_HBAR=1.054571817e-34
N=lambda *a:R(_DIMLESS,"1",*a)
P=lambda *a:R(_DIMLESS,"1",*a,domain="positive")
L=lambda *a:R(_LENGTH,"m",*a,domain="positive")
M=lambda *a:R(_MASS,"kg",*a,domain="positive")
V=lambda *a:R(_SPEED,"m/s",*a,domain="positive")
T=lambda *a:R(TIME,"s",*a,domain="nonnegative")
E=lambda *a:R(_ENERGY,"J",*a)
ANG=lambda *a:R(ANGLE,"rad",*a)
GR=R(_ACCELERATION,"m/s^2","gravitational acceleration","g",domain="positive")
DENS=R(_DENSITY,"kg/m^3","mass density","density","rho",domain="positive")
TEMP=lambda *a:R(_TEMPERATURE,"K",*a,domain="positive")
INERTIA=lambda *a:R((1,2,0,0,0,0),"kg m^2",*a,domain="positive")
TORQUE=lambda *a:R((1,2,-2,0,0,0),"N m",*a)
RATE=lambda *a:R(ANGULAR_RATE,"rad/s",*a,domain="positive")
FORCE=lambda *a:R(_FORCE,"N",*a,domain="positive")
PRE=lambda *a:R(_PRESSURE,"Pa",*a,domain="positive")
VOL=lambda *a:R(_VOLUME,"m^3",*a,domain="positive")
AMT=lambda *a:R(_AMOUNT,"mol",*a,domain="positive")
HEAT=R((1,2,-2,-1,0,0),"J/K","heat capacity","C",domain="positive")
LENGTH=L("length","L")
MASS=M("mass","m")
RADIUS=L("radius","r")
TEMP1=TEMP("initial temperature","T1")
TEMP2=TEMP("final temperature","T2")
SPEED=V("speed","v")
THETA=ANG("inclination angle","angle","theta","θ")
GAMMA=P("heat capacity ratio","specific heat ratio","gamma","γ")
ETA=N("efficiency","thermal efficiency","eta")
WORK=E("work done by gas","work output","work")
ENTROPY=R((1,2,-2,-1,0,0),"J/K","entropy change","delta S")

def _pendulum(d):
    theta=abs(d["theta"])
    if not theta<math.pi:raise ValueError("oscillation below separatrix")
    a=1.; b=math.cos(theta/2)
    # Complete elliptic integral K(k)=pi/(2 AGM(1,sqrt(1-k^2)))
    for _ in range(60):
        if abs(a-b)<=2e-15*a:break
        a,b=(a+b)/2,math.sqrt(a*b)
    else:raise ValueError("elliptic convergence")
    return 2*math.pi*math.sqrt(d["L"]/d["g"])/a

def _rolling_acc(d):
    if not 0<=d["theta"]<math.pi/2:raise ValueError("slope")
    return d["g"]*math.sin(d["theta"])/(1+d["I"]/(d["m"]*d["r"]**2))

def _hohmann(d,which):
    r1,r2=d["r1"],d["r2"]
    mu=_G*d["M"]
    a=(r1+r2)/2
    if r1==r2:raise ValueError("distinct circular orbits")
    if which=="time":return math.pi*math.sqrt(a**3/mu)
    v1=math.sqrt(mu/r1);v2=math.sqrt(mu/r2)
    t1=math.sqrt(mu*(2/r1-1/a));t2=math.sqrt(mu*(2/r2-1/a))
    return abs(t1-v1) if which=="first" else abs(v2-t2) if which=="second" else abs(t1-v1)+abs(v2-t2)

def _rocket(d,relative=False):
    if not d["m1"]>=d["m2"]:raise ValueError("fuel loss")
    dv=d["ve"]*math.log(d["m1"]/d["m2"])
    if relative:
        if d["ve"]>=_C:raise ValueError("subluminal exhaust")
        return _C*math.tanh(dv/_C)
    if dv>.1*_C:raise ValueError("nonrelativistic limit")
    return dv

def _shock(d,key):
    g,m=d["g"],d["M"]
    if g<=1 or m<=1:raise ValueError("compressive supersonic shock")
    p=1+2*g*(m*m-1)/(g+1)
    rho=(g+1)*m*m/((g-1)*m*m+2)
    m2=math.sqrt((1+(g-1)/2*m*m)/(g*m*m-(g-1)/2))
    return dict(p=p,rho=rho,t=p/rho,m=m2)[key]

def _hydraulic_ratio(d):
    Fr=d["v"]/math.sqrt(d["g"]*d["h"])
    if Fr<=1:raise ValueError("upstream supercritical flow")
    return .5*(math.sqrt(1+8*Fr**2)-1)

def _critical_depth(d):
    return (d["q"]**2/d["g"])**(1/3)

def _orifice_speed(d):
    return math.sqrt(2*d["g"]*d["h"])

def _efflux(d):
    if d["A"]<=d["a"]:raise ValueError("tank area")
    # Quasi-steady small-orifice Torricelli model.
    if d["a"]/d["A"]>=.1:raise ValueError("small orifice approximation")
    return d["A"]/d["a"]*math.sqrt(2*d["h"]/d["g"])

def _heat_contact(d):
    return (d["C1"]*d["T1"]+d["C2"]*d["T2"])/(d["C1"]+d["C2"])

def _stirling(d):
    if not d["Th"]>d["Tc"] or not d["Vmax"]>d["Vmin"]:raise ValueError("engine order")
    return d["n"]*_R*(d["Th"]-d["Tc"])*math.log(d["Vmax"]/d["Vmin"])

def _debye(d):
    t=d["T"]/d["TD"]
    if t>.1:raise ValueError("low temperature approximation")
    return 12*math.pi**4/5*d["n"]*_R*t**3

def _maxwell(d,key):
    thermal=_K*d["T"]/d["m"]
    return math.sqrt({"mode":2,"mean":8/math.pi,"rms":3}[key]*thermal)

def _rel_elastic_scatter(d):
    # Elastic projectile scattering at fixed incident and observation angle
    # from a fixed, heavy repulsive Coulomb center.
    if not 0<d["theta"]<=math.pi:raise ValueError("finite scattering angle")
    return (d["coupling"]/(4*d["E"]*math.sin(d["theta"]/2)**2))**2

AREA=lambda *n:R((0,2,0,0,0,0),"m^2",*n,domain="positive")
MODELS=(
    Model("finite_amplitude_simple_pendulum",("ideal simple pendulum with finite amplitude","undamped simple pendulum released from rest"),
          {"L":LENGTH,"g":GR,"theta":ANG("amplitude","angular amplitude","initial angle","theta")},
          {"period":(T("oscillation period","period"),"T=4 sqrt(L/g) K(sin(|theta|/2)); elliptic integral by AGM",_pendulum),
           "speed":(V("maximum speed","bottom speed"),"v=sqrt(2gL(1-cos theta))",lambda d:math.sqrt(2*d["g"]*d["L"]*(1-math.cos(d["theta"]))) if abs(d["theta"])<math.pi else math.nan)}),
    Model("rigid_body_rolling_incline",("rigid body rolling without slipping down a fixed incline","lossless rolling rigid body on incline"),
          {"m":MASS,"I":INERTIA("moment of inertia about center","moment of inertia","I"),"r":RADIUS,"theta":THETA,"g":GR},
          {"acceleration":(R(_ACCELERATION,"m/s^2","downhill acceleration","acceleration"),"a=g sin(theta)/(1+I/(m r^2))",_rolling_acc),
           "friction":(FORCE("static friction magnitude","friction force"),"f=I*a/r^2",lambda d:d["I"]*_rolling_acc(d)/d["r"]**2)}),
    Model("rigid_body_energy_partition",("rigid body rolling without slipping on horizontal surface","rolling rigid body energy model"),
          {"m":MASS,"I":INERTIA("moment of inertia about center","moment of inertia","I"),"r":RADIUS,"v":SPEED},
          {"energy":(E("total kinetic energy","kinetic energy"),"K=(m+I/r^2)v^2/2",lambda d:(d["m"]+d["I"]/d["r"]**2)*d["v"]**2/2),
           "rot_fraction":(N("rotational energy fraction"),"Krot/K=I/(m r^2+I)",lambda d:d["I"]/(d["m"]*d["r"]**2+d["I"]))}),
    Model("gyroscope_precession",("rapidly spinning ideal gyroscope under steady transverse torque","rapid symmetric gyroscope in steady precession"),
          {"I":INERTIA("spin-axis moment of inertia","moment of inertia","I"),"omega":RATE("spin angular speed","spin angular frequency","omega"),"tau":TORQUE("transverse torque","torque magnitude","tau")},
          {"precession":(RATE("precession angular frequency","precession rate"),"Omega_p=tau/(I omega)",lambda d:d["tau"]/(d["I"]*d["omega"]) if d["tau"]>0 and d["tau"]<.1*d["I"]*d["omega"]**2 else math.nan)}),
    Model("physical_pendulum_small_oscillation",("small angle physical pendulum","physical pendulum in the small angle limit"),
          {"I":INERTIA("moment of inertia about pivot","pivot moment of inertia","I"),"m":MASS,"g":GR,"d":L("pivot to center of mass distance","pivot distance","d")},
          {"period":(T("period","oscillation period"),"T=2pi sqrt(I/(mgd))",lambda d:2*math.pi*math.sqrt(d["I"]/(d["m"]*d["g"]*d["d"])))}),
    Model("parallel_axis_moment",("parallel axis rigid body model","parallel axis theorem for rigid body"),
          {"I":INERTIA("center of mass moment of inertia","central moment of inertia","Icm"),"m":MASS,"d":L("parallel axis displacement","axis distance","d")},
          {"inertia":(INERTIA("displaced axis moment of inertia","new moment of inertia"),"I=Icm+md^2",lambda d:d["I"]+d["m"]*d["d"]**2)}),
    Model("hohmann_transfer",("coplanar impulsive Hohmann transfer between circular orbits","ideal Newtonian Hohmann orbit transfer"),
          {"M":M("central mass","M"),"r1":L("initial orbital radius","initial radius","r1"),"r2":L("final orbital radius","final radius","r2")},
          {"delta_v1":(V("first burn delta v","first velocity change magnitude"),"first circular/transfer speed difference by vis viva",lambda d:_hohmann(d,"first")),
           "delta_v2":(V("second burn delta v","second velocity change magnitude"),"second circular/transfer speed difference by vis viva",lambda d:_hohmann(d,"second")),
           "delta_v":(V("total delta v","total velocity change magnitude"),"sum of two absolute tangential impulses",lambda d:_hohmann(d,"total")),
           "time":(T("transfer time","flight time"),"t=pi sqrt(((r1+r2)/2)^3/(GM))",lambda d:_hohmann(d,"time"))}),
    Model("classical_variable_mass_propulsion",("ideal nonrelativistic rocket with constant exhaust speed","ideal isolated Newtonian rocket"),
          {"m1":M("initial mass","m1"),"m2":M("final mass","m2"),"ve":V("exhaust speed relative to rocket","exhaust speed","ve")},
          {"dv":(R(_SPEED,"m/s","velocity increment","delta v"),"delta v=ve ln(m1/m2)",_rocket)}),
    Model("relativistic_variable_mass_propulsion",("ideal relativistic rocket initially at rest","isolated relativistic rocket with constant exhaust speed initially at rest"),
          {"m1":M("initial rest mass","m1"),"m2":M("final rest mass","m2"),"ve":V("exhaust speed relative to rocket","exhaust speed","ve")},
          {"v":(R(_SPEED,"m/s","final speed","speed"),"v=c tanh((ve/c) ln(m1/m2))",lambda d:_rocket(d,True))}),
    Model("synchronous_orbital_radius",("Newtonian circular synchronous orbit","Newtonian synchronous satellite orbit"),
          {"M":M("central mass","M"),"T":R(TIME,"s","rotation period","orbital period","T",domain="positive")},
          {"radius":(RADIUS,"r=[GMT^2/(4pi^2)]^(1/3)",lambda d:(_G*d["M"]*d["T"]**2/(4*math.pi**2))**(1/3))}),
    Model("newtonian_tidal_gradient",("Newtonian radial tidal field in point mass approximation","Newtonian point mass tidal gradient"),
          {"M":M("central mass","M"),"r":RADIUS,"ell":L("small radial separation","radial separation","ell")},
          {"differential_acceleration":(R(_ACCELERATION,"m/s^2","radial tidal acceleration difference","tidal acceleration"),"delta a≈2GM ell/r^3",lambda d:2*_G*d["M"]*d["ell"]/d["r"]**3 if d["ell"]<.01*d["r"] else math.nan)}),
    Model("normal_ideal_gas_shock",("stationary normal shock in calorically perfect ideal gas","normal shock wave in ideal gas"),
          {"g":GAMMA,"M":P("upstream Mach number","Mach number","M1")},
          {"pressure_ratio":(N("downstream to upstream pressure ratio","pressure ratio"),"P2/P1=1+2gamma(M1^2-1)/(gamma+1)",lambda d:_shock(d,"p")),
           "density_ratio":(N("downstream to upstream density ratio","density ratio"),"rho2/rho1=(gamma+1) M1^2/((gamma-1)M1^2+2)",lambda d:_shock(d,"rho")),
           "temperature_ratio":(N("downstream to upstream temperature ratio","temperature ratio"),"T2/T1=(P2/P1)/(rho2/rho1)",lambda d:_shock(d,"t")),
           "mach":(N("downstream Mach number","M2"),"M2^2=[1+(gamma-1) M1^2/2]/[gamma M1^2-(gamma-1)/2]",lambda d:_shock(d,"m"))}),
    Model("rectangular_hydraulic_jump",("steady hydraulic jump in a horizontal rectangular channel","rectangular channel hydraulic jump"),
          {"v":V("upstream speed","upstream velocity","v1"),"h":L("upstream depth","h1"),"g":GR},
          {"depth":(L("downstream depth","h2"),"h2/h1=(sqrt(1+8 Fr1^2)-1)/2",lambda d:d["h"]*_hydraulic_ratio(d)),
           "depth_ratio":(N("depth ratio"),"h2/h1=(sqrt(1+8 Fr1^2)-1)/2",_hydraulic_ratio),
           "speed":(V("downstream speed","downstream velocity"),"v2=v1*h1/h2",lambda d:d["v"]/_hydraulic_ratio(d))}),
    Model("rectangular_channel_critical_depth",("critical open channel flow in a rectangular channel","rectangular open channel critical flow"),
          {"q":R((0,2,-1,0,0,0),"m^2/s","discharge per unit width","unit discharge","q",domain="positive"),"g":GR},
          {"depth":(L("critical depth"),"yc=(q^2/g)^(1/3)",_critical_depth),
           "specific_energy":(L("minimum specific energy head","critical specific energy head"),"Emin=3yc/2",lambda d:1.5*_critical_depth(d))}),
    Model("gravity_tank_small_orifice",("quasi steady gravity draining tank with small outlet","Torricelli tank emptying with small outlet"),
          {"A":AREA("tank area","tank cross sectional area","A"),"a":AREA("orifice area","outlet area","a"),"h":L("initial liquid height","height","h"),"g":GR},
          {"drain_time":(T("emptying time","drain time"),"t=(A/a)sqrt(2h/g)",_efflux),
           "initial_speed":(V("initial efflux speed","initial outlet speed"),"v=sqrt(2gh) in small-orifice regime",lambda d:_orifice_speed(d) if d["a"]/d["A"]<.1 else math.nan)}),
    Model("thermal_contact_isolated_pair",("thermally isolated two body contact with constant heat capacities","isolated thermal contact between two bodies"),
          {"C1":R((1,2,-2,-1,0,0),"J/K","first heat capacity","C1",domain="positive"),
           "C2":R((1,2,-2,-1,0,0),"J/K","second heat capacity","C2",domain="positive"),
           "T1":TEMP("first initial temperature","T1"),"T2":TEMP("second initial temperature","T2")},
          {"temperature":(TEMP("equilibrium temperature"),"Tf=(C1 T1+C2 T2)/(C1+C2)",_heat_contact),
           "entropy":(ENTROPY,"delta S=C1 ln(Tf/T1)+C2 ln(Tf/T2)",lambda d:d["C1"]*math.log(_heat_contact(d)/d["T1"])+d["C2"]*math.log(_heat_contact(d)/d["T2"]))}),
    Model("ideal_regenerated_stirling",("ideal Stirling engine with perfect regeneration","reversible Stirling cycle with perfect regenerator"),
          {"n":AMT("amount of gas","n"),"Th":TEMP("hot reservoir temperature","hot temperature","Th"),"Tc":TEMP("cold reservoir temperature","cold temperature","Tc"),
           "Vmin":VOL("minimum volume","Vmin"),"Vmax":VOL("maximum volume","Vmax")},
          {"work":(WORK,"W=nR(Th-Tc) ln(Vmax/Vmin)",_stirling),
           "efficiency":(ETA,"eta=1-Tc/Th with perfect regeneration",lambda d:_stirling(d)/(d["n"]*_R*d["Th"]*math.log(d["Vmax"]/d["Vmin"])))}),
    Model("debye_low_temperature_heat_capacity",("low temperature Debye solid","Debye crystal in low temperature limit"),
          {"T":TEMP("temperature","T"),"TD":TEMP("Debye temperature","TD"),"n":AMT("amount of atoms","amount","n")},
          {"heat_capacity":(HEAT,"Cv=(12pi^4/5)nR(T/ThetaD)^3",_debye)}),
    Model("maxwell_boltzmann_distinct_speeds",("classical Maxwell Boltzmann gas speed distribution","classical Maxwell-Boltzmann particle speed distribution"),
          {"T":TEMP("temperature","T"),"m":M("particle mass","m")},
          {"most_probable_speed":(V("most probable speed","modal speed"),"v_mp=sqrt(2kT/m)",lambda d:_maxwell(d,"mode")),
           "mean_speed":(V("mean speed","average speed"),"mean v=sqrt(8kT/(pi m))",lambda d:_maxwell(d,"mean")),
           "rms_speed":(V("root mean square speed","rms speed"),"v_rms=sqrt(3kT/m)",lambda d:_maxwell(d,"rms"))}),
    Model("rutherford_differential_cross_section",("classical Rutherford scattering from a fixed repulsive center","classical elastic Coulomb scattering from a massive fixed center"),
          {"coupling":R((1,3,-2,0,0,0),"J m","Coulomb coupling constant","coupling",domain="positive"),
           "E":R(_ENERGY,"J","incident kinetic energy","kinetic energy","E",domain="positive"),"theta":ANG("scattering angle","theta")},
          {"cross_section":(AREA("differential cross section"),"d sigma/d Omega=(K/(4E sin^2(theta/2)))^2",_rel_elastic_scatter)}),
)
def find_advanced_dynamics_models(question,choices):
    return solve_extended_models(MODELS,question,choices)
