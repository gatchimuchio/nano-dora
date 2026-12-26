# SPDX-License-Identifier: Apache-2.0
"""Macroscopic material transport, radiation, electrostatics and transmission."""
import math
import re
from .physics_model_support import Model,R,FIELD_B,ANGLE,TIME,ANGULAR_RATE,POWER
from .extended_physical_support import solve_extended_models
from .quantity_laws import _DIMLESS,_LENGTH,_MASS,_SPEED,_ENERGY,_VOLTAGE,_CURRENT,_RESISTANCE,_TEMPERATURE,_FREQUENCY,_FORCE,_PRESSURE

_C=299792458.
_EPS0=8.8541878188e-12
_MU0=1.25663706127e-6
_E=1.602176634e-19
_K=1.380649e-23
_SIGMA=5.670374419e-8
_H=6.62607015e-34
_CHARGE=(0,0,1,0,0,1)
_CONDUCTIVITY=(-1,-3,3,0,0,2)
_RESISTIVITY=(1,3,-3,0,0,-2)
_EFIELD=(1,1,-3,0,0,-1)
_CHARGE_DENSITY=(0,-3,1,0,0,1)
_NUMBER_DENSITY=(0,-3,0,0,0,0)
_MAGNETIZATION=(0,-1,0,0,0,1)
_DIPOLE=(0,1,1,0,0,1)
_CAPACITANCE=(-1,-2,4,0,0,2)
_INDUCTANCE_PER_LEN=(1,1,-2,0,0,-2)
_CAPACITANCE_PER_LEN=(-1,-3,4,0,0,2)
_INTENSITY=(1,0,-3,0,0,0)
_AREA=(0,2,0,0,0,0)
_THERMAL_COND=(1,1,-3,-1,0,0)
_SEEBECK=(1,2,-3,-1,0,-1)

NUM=lambda *n:R(_DIMLESS,"1",*n)
POS=lambda *n:R(_DIMLESS,"1",*n,domain="positive")
L=lambda *n:R(_LENGTH,"m",*n,domain="positive")
P=lambda *n:R(POWER,"W",*n,domain="positive")
V=lambda *n:R(_VOLTAGE,"V",*n)
VP=lambda *n:R(_VOLTAGE,"V",*n,domain="positive")
I=lambda *n:R(_CURRENT,"A",*n)
RES=lambda *n:R(_RESISTANCE,"ohm",*n,domain="positive")
Q=lambda *n:R(_CHARGE,"C",*n)
F=lambda *n:R(_FREQUENCY,"Hz",*n,domain="positive")
TEMP=lambda *n:R(_TEMPERATURE,"K",*n,domain="positive")
MU=POS("relative permeability","mu_r")
EPS=POS("relative permittivity","epsilon_r")
N=R(_NUMBER_DENSITY,"m^-3","carrier number density","number density","n",domain="positive")
M=R(_MASS,"kg","carrier effective mass","mass","m",domain="positive")
SIGNQ=Q("signed carrier charge","carrier charge","q")
TAU=R(TIME,"s","relaxation time","collision time","tau",domain="positive")
B=R(FIELD_B,"T","signed magnetic field","magnetic field","B")
G=R(_CONDUCTIVITY,"S/m","conductivity","sigma",domain="positive")
A=R(_AREA,"m^2","cross sectional area","cross section","A",domain="positive")
RADIUS=L("radius","r")
OMEGA=R(ANGULAR_RATE,"rad/s","angular frequency","omega","ω",domain="positive")
CAP=R(_CAPACITANCE,"F","capacitance","C",domain="positive")
EF=R(_EFIELD,"V/m","electric field magnitude","electric field","E",domain="positive")
BM=R(FIELD_B,"T","magnetic field magnitude","magnetic field","B",domain="positive")
CP=R(_CAPACITANCE_PER_LEN,"F/m","capacitance per unit length","Cprime",domain="positive")
LP=R(_INDUCTANCE_PER_LEN,"H/m","inductance per unit length","Lprime",domain="positive")

def _hall(d):
    if d["q"]==0:raise ValueError("carrier charge zero")
    return d["I"]*d["B"]/(d["n"]*d["q"]*d["t"])

def _drude(d):
    if d["q"]==0:raise ValueError("carrier charge zero")
    return d["n"]*d["q"]**2*d["tau"]/d["m"]

def _coax(d,key):
    if not d["b"]>d["a"]:raise ValueError("coax geometry")
    c=2*math.pi*_EPS0*d["eps"]/math.log(d["b"]/d["a"])
    l=_MU0*d["mu"]/(2*math.pi)*math.log(d["b"]/d["a"])
    return {"c":c,"l":l,"z":math.sqrt(l/c),"v":1/math.sqrt(l*c)}[key]

def _line(d):
    return math.sqrt(d["L"]/d["C"])

def _reflection(d):
    return (d["ZL"]-d["Z0"])/(d["ZL"]+d["Z0"])

def _vswr(d):
    g=abs(_reflection(d))
    return (1+g)/(1-g)

def _skin(d):
    return math.sqrt(2/(2*math.pi*d["f"]*_MU0*d["mu"]*d["sigma"]))

def _dipole(d):
    # Polar-angle measured relative to dipole moment direction.
    if not 0<=d["theta"]<=math.pi:raise ValueError("polar angle")
    return d["p"]*math.cos(d["theta"])/(4*math.pi*_EPS0*d["r"]**2)

def _miller(d):
    return d["S"]*(d["T2"]-d["T1"])

def _rad_energy(d):
    if not 0<=d["em"]<=1:raise ValueError("emissivity")
    return d["em"]*_SIGMA*d["A"]*(d["T"]**4-d["Ts"]**4)

def _wiedemann(d):
    return math.pi**2/3*(_K/_E)**2*d["sigma"]*d["T"]

def _drift(d):
    if d["q"]==0:raise ValueError("zero carrier charge")
    return d["I"]/(d["n"]*d["q"]*d["A"])

def _wire_temp(d):
    factor=1+d["alpha"]*(d["T2"]-d["T1"])
    if factor<=0 or abs(factor-1)>.3:raise ValueError("linear regime")
    return d["R"]*factor

MODELS=(
    Model("single_carrier_hall_bar",("single carrier Hall bar","Hall effect in a rectangular single carrier conductor"),
          {"n":N,"q":SIGNQ,"I":I("signed current","current","I"),"B":B,"t":L("bar thickness","thickness","t")},
          {"hall_voltage":(V("signed Hall voltage","Hall voltage"),"V_H=IB/(nqt), conventional Hall polarity",_hall),
           "hall_coefficient":(R((0,3,-1,0,0,-1),"m^3/C","signed Hall coefficient","Hall coefficient"),"R_H=1/(nq)",lambda d:1/(d["n"]*d["q"]))}),
    Model("drude_dc_conductivity",("single carrier Drude DC transport model","Drude free carrier DC conductivity model"),
          {"n":N,"q":SIGNQ,"m":M,"tau":TAU},
          {"conductivity":(G,"sigma=n q^2 tau/m",_drude),
           "resistivity":(R(_RESISTIVITY,"ohm m","resistivity"),"rho=m/(nq^2 tau)",lambda d:1/_drude(d)),
           "mobility":(R((-1,0,2,0,0,1),"m^2/V/s","mobility magnitude","mobility"),"mu=|q|tau/m",lambda d:abs(d["q"])*d["tau"]/d["m"] if d["q"] else math.nan)}),
    Model("drude_ac_dissipative",("single carrier Drude AC transport model","Drude conductivity at finite angular frequency"),
          {"n":N,"q":SIGNQ,"m":M,"tau":TAU,"omega":OMEGA},
          {"real_conductivity":(R(_CONDUCTIVITY,"S/m","real conductivity","real part of conductivity"),"Re sigma=sigma_dc/[1+(omega tau)^2]",lambda d:_drude(d)/(1+(d["omega"]*d["tau"])**2)),
           "magnitude":(R(_CONDUCTIVITY,"S/m","conductivity magnitude"),"|sigma|=sigma_dc/sqrt(1+(omega tau)^2)",lambda d:_drude(d)/math.hypot(1,d["omega"]*d["tau"]))}),
    Model("coaxial_lossless_line",("lossless homogeneous dielectric coaxial transmission line","ideal coaxial transmission line with homogeneous dielectric"),
          {"a":L("inner conductor radius","inner radius","a"),"b":L("outer conductor inner radius","outer radius","b"),"eps":EPS,"mu":MU},
          {"characteristic_impedance":(RES("characteristic impedance","Z0"),"Z0=sqrt(L'/C'), C'=2pi eps/ln(b/a), L'=mu ln(b/a)/(2pi)",lambda d:_coax(d,"z")),
           "phase_speed":(R(_SPEED,"m/s","phase speed","propagation speed"),"v=1/sqrt(L'C')",lambda d:_coax(d,"v")),
           "capacitance":(CP,"C'=2pi eps/ln(b/a)",lambda d:_coax(d,"c")),
           "inductance":(LP,"L'=mu ln(b/a)/(2pi)",lambda d:_coax(d,"l"))}),
    Model("lossless_line_distributed_parameters",("lossless transmission line with distributed parameters","lossless uniform transmission line"),
          {"C":CP,"L":LP},
          {"phase_speed":(R(_SPEED,"m/s","phase speed","propagation speed"),"v=1/sqrt(L'C')",lambda d:1/math.sqrt(d["L"]*d["C"])),
           "characteristic_impedance":(RES("characteristic impedance","Z0"),"Z0=sqrt(L'/C')",_line)}),
    Model("lossless_real_load_reflection",("lossless transmission line terminated in real positive load","lossless line with real resistive termination"),
          {"Z0":RES("characteristic impedance","Z0"),"ZL":RES("load resistance","load impedance","ZL")},
          {"reflection":(NUM("signed voltage reflection coefficient","voltage reflection coefficient"),"Gamma=(ZL-Z0)/(ZL+Z0)",_reflection),
           "power_reflection":(NUM("reflected power fraction","power reflection coefficient"),"|Gamma|^2",lambda d:_reflection(d)**2),
           "vswr":(NUM("voltage standing wave ratio","VSWR"),"(1+|Gamma|)/(1-|Gamma|)",_vswr),
           "transmission":(NUM("delivered power fraction","transmitted power fraction"),"1-|Gamma|^2",lambda d:1-_reflection(d)**2)}),
    Model("quarter_wave_transformer",("lossless quarter wave impedance transformer","ideal quarter-wave matching transformer"),
          {"Z0":RES("source line impedance","line impedance","Z0"),"ZL":RES("load resistance","load impedance","ZL")},
          {"transformer_impedance":(RES("transformer impedance","matching section impedance"),"Zt=sqrt(Z0 ZL)",lambda d:math.sqrt(d["Z0"]*d["ZL"]))}),
    Model("skin_effect_good_conductor",("classical skin effect in a good conductor","good-conductor skin depth model"),
          {"f":F("frequency","f"),"mu":MU,"sigma":G},
          {"skin_depth":(L("skin depth","penetration depth"),"delta=sqrt(2/(omega mu sigma))",_skin),
           "surface_resistance":(RES("surface resistance","surface resistance per square"),"Rs=1/(sigma delta)",lambda d:1/(d["sigma"]*_skin(d)))}),
    Model("point_electric_dipole",("ideal mathematical electric point dipole in vacuum","ideal point dipole electrostatic field in vacuum"),
          {"p":R(_DIPOLE,"C m","electric dipole moment magnitude","dipole moment","p",domain="positive"),
           "r":RADIUS,"theta":R(ANGLE,"rad","polar angle","theta")},
          {"potential":(V("electric potential","potential"),"V=p cos(theta)/(4pi eps0 r^2)",_dipole),
           "field_magnitude":(EF,"E=p sqrt(1+3 cos^2(theta))/(4pi eps0 r^3)",lambda d:d["p"]*math.sqrt(1+3*math.cos(d["theta"])**2)/(4*math.pi*_EPS0*d["r"]**3) if 0<=d["theta"]<=math.pi else math.nan)}),
    Model("uniform_parallel_plate_capacitor",("ideal fully dielectric filled parallel plate capacitor","parallel plate capacitor with uniform dielectric and negligible fringing"),
          {"A":R(_AREA,"m^2","plate area","area","A",domain="positive"),"d":L("plate separation","separation","d"),"eps":EPS,"V":VP("voltage","potential difference","V")},
          {"capacitance":(CAP,"C=eps0 eps_r A/d",lambda d:_EPS0*d["eps"]*d["A"]/d["d"]),
           "energy":(R(_ENERGY,"J","stored field energy","stored energy"),"U=C V^2/2",lambda d:_EPS0*d["eps"]*d["A"]*d["V"]**2/(2*d["d"])),
           "charge":(Q("charge magnitude","plate charge"),"Q=CV",lambda d:_EPS0*d["eps"]*d["A"]*d["V"]/d["d"]),
           "electric_field":(EF,"E=V/d",lambda d:d["V"]/d["d"])}),
    Model("vacuum_plane_wave_intensity",("sinusoidal plane electromagnetic wave in vacuum","monochromatic plane electromagnetic wave in vacuum"),
          {"E":R(_EFIELD,"V/m","peak electric field amplitude","electric field amplitude","E0",domain="positive")},
          {"intensity":(R(_INTENSITY,"W/m^2","cycle averaged intensity","average intensity","intensity"),"I=eps0 c E0^2/2",lambda d:_EPS0*_C*d["E"]**2/2),
           "magnetic_amplitude":(BM,"B0=E0/c",lambda d:d["E"]/_C),
           "energy_density":(R(_PRESSURE,"J/m^3","cycle averaged energy density","mean energy density"),"u=eps0 E0^2/2",lambda d:_EPS0*d["E"]**2/2)}),
    Model("normal_incidence_radiation_pressure",("normally incident radiation on opaque surface","normally incident light on an opaque absorbing reflecting surface"),
          {"I":R(_INTENSITY,"W/m^2","irradiance","intensity","I",domain="positive"),"R":R(_DIMLESS,"1","power reflectance","reflectance","R",domain="probability")},
          {"pressure":(R(_PRESSURE,"Pa","radiation pressure"),"P=(1+R)I/c for opaque surface",lambda d:(1+d["R"])*d["I"]/_C)}),
    Model("grey_surface_net_radiation",("diffuse gray surface in black radiative enclosure","grey surface in black enclosure with unit view factor"),
          {"em":R(_DIMLESS,"1","emissivity","epsilon",domain="probability"),"A":R(_AREA,"m^2","area","surface area","A",domain="positive"),
           "T":TEMP("surface temperature","T"),"Ts":TEMP("enclosure temperature","surroundings temperature","Ts")},
          {"net_power":(R(POWER,"W","net radiative heat loss","net outward radiative power"),"P=epsilon sigma A (T^4-Ts^4)",_rad_energy)}),
    Model("seebeck_open_circuit",("open circuit constant Seebeck coefficient thermoelectric model","constant Seebeck coefficient open circuit model"),
          {"S":R(_SEEBECK,"V/K","signed Seebeck coefficient","Seebeck coefficient","S"),
           "T1":TEMP("first terminal temperature","T1"),"T2":TEMP("second terminal temperature","T2")},
          {"voltage":(V("signed thermoelectric voltage","thermoelectric voltage"),"V=S (T2-T1), specified sign convention",_miller)}),
    Model("wiedemann_franz_electronic_conduction",("degenerate electron Wiedemann Franz model","Wiedemann-Franz electronic thermal conduction"),
          {"sigma":G,"T":TEMP("temperature","T")},
          {"thermal_conductivity":(R(_THERMAL_COND,"W/m/K","electronic thermal conductivity","thermal conductivity"),"k=L0 sigma T, L0=(pi^2/3)(k_B/e)^2",_wiedemann)}),
    Model("single_carrier_uniform_drift",("single carrier uniform current drift model","uniform conductor with one type of charge carrier"),
          {"n":N,"q":SIGNQ,"A":A,"I":I("signed current","current","I")},
          {"drift":(R(_SPEED,"m/s","signed drift velocity","drift velocity"),"v_d=I/(n q A)",_drift)}),
    Model("linear_temperature_resistance",("linear temperature coefficient resistance model","ohmic resistor with linear temperature coefficient"),
          {"R":RES("initial resistance","reference resistance","R1"),"T1":TEMP("initial temperature","reference temperature","T1"),"T2":TEMP("final temperature","T2"),
           "alpha":R((0,0,0,-1,0,0),"1/K","temperature coefficient of resistance","alpha")},
          {"resistance":(RES("final resistance","R2"),"R2=R1(1+alpha(T2-T1)) within linear regime",_wire_temp)}),
    Model("uniform_field_velocity_selector",("crossed uniform perpendicular electric magnetic velocity selector","classical crossed field velocity selector"),
          {"E":EF,"B":BM},
          {"velocity":(R(_SPEED,"m/s","undeflected speed","selected speed"),"v=E/B for electric and magnetic forces cancel",lambda d:d["E"]/d["B"] if d["E"]/d["B"]<_C else math.nan)}),
)
def _conductivity_notation(s):
    # A siemens is the reciprocal ohm. Existing unit parser accepts the
    # latter compound form; rewrite only an explicitly written S per length.
    prefixes={"":"Ω","m":"kΩ","u":"MΩ","µ":"MΩ","μ":"MΩ","k":"mΩ","M":"µΩ"}
    return re.sub(r"(?<![A-Za-zµμ])([muµμkM]?)S/(m|cm|mm)(?![A-Za-z])",
                  lambda m:prefixes[m[1]]+"^-1 "+m[2]+"^-1",s)

def find_electromagnetic_material_models(question,choices):
    if not isinstance(question,str) or any(not isinstance(c,str) for c in choices):return ()
    normalized=_conductivity_notation(question)
    result=solve_extended_models(MODELS,normalized,tuple(_conductivity_notation(c) for c in choices))
    if normalized!=question:
        return tuple((i,law,value,unit,(f"source={question}",*trace)) for i,law,value,unit,trace in result)
    return result
