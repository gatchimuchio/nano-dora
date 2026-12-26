# SPDX-License-Identifier: Apache-2.0
"""Closed-form equilibria, transformations and thermal cycles.

Thermal-energy signs are explicit: W is work done BY the gas, Q heat INTO
the gas. Molar capacities are independent physical observations, not assumed.
"""
import math

from .physics_model_support import Model, R, solve_models
from .quantity_laws import _AMOUNT, _DIMLESS, _ENERGY, _PRESSURE, _TEMPERATURE, _VOLUME

GAS_R = 8.31446261815324
_MOLAR_HEAT = (1,2,-2,-1,-1,0)
_MOLAR_ENERGY = (1,2,-2,0,-1,0)
_MOLAR_VOLUME = (0,3,0,0,-1,0)
NUM = lambda *n: R(_DIMLESS,"1",*n)
POS = lambda *n: R(_DIMLESS,"1",*n,domain="positive")
PROB = lambda *n: R(_DIMLESS,"1",*n,domain="probability")
T = lambda *n: R(_TEMPERATURE,"K",*n,domain="positive")
N = lambda *n: R(_AMOUNT,"mol",*n,domain="positive")
V = lambda *n: R(_VOLUME,"m^3",*n,domain="positive")
P = lambda *n: R(_PRESSURE,"Pa",*n,domain="positive")
CV = lambda *n: R(_MOLAR_HEAT,"J/mol/K",*n,domain="positive")
U = R(_ENERGY,"J","internal energy change","change in internal energy","delta U","ΔU")
W = R(_ENERGY,"J","work done by gas","work done by the gas","work by gas","W")
Q = R(_ENERGY,"J","heat added to gas","heat into gas","heat supplied to gas","Q")
S = R((1,2,-2,-1,0,0),"J/K","entropy change","change in entropy","delta S","ΔS")
ETA = NUM("efficiency","thermal efficiency","eta","η")
COP = NUM("coefficient of performance","COP")
NI = N("amount of gas","amount","moles","n")
VI = V("initial volume","V1")
VF = V("final volume","V2")
TI = T("initial temperature","T1")
TF = T("final temperature","T2")
PI = P("initial pressure","P1")
HOT = T("hot temperature","hot reservoir temperature","Th")
COLD = T("cold temperature","cold reservoir temperature","Tc")
GAMMA = POS("heat capacity ratio","gamma","γ")
CVR = CV("molar isochoric heat capacity","molar heat capacity at constant volume","molar Cv","Cv")
CR = POS("compression ratio","r")

def _isothermal(d):
    return d["n"]*GAS_R*d["T"]*math.log(d["V2"]/d["V1"])

def _cp(d):
    return d["cv"]+GAS_R

def _du(d):
    return d["n"]*d["cv"]*(d["T2"]-d["T1"])

def _isobaric_work(d):
    return d["n"]*GAS_R*(d["T2"]-d["T1"])

def _adiabatic_tf(d):
    if d["gamma"]<=1:
        raise ValueError("heat capacity ratio")
    return d["T1"]*(d["V1"]/d["V2"])**(d["gamma"]-1)

def _adiabatic_work(d):
    return d["n"]*GAS_R*(d["T1"]-_adiabatic_tf(d))/(d["gamma"]-1)

def _poly_pressure(d):
    return d["P1"]*(d["V1"]/d["V2"])**d["k"]

def _poly_work(d):
    k=d["k"]
    if abs(1-k)<1e-9:
        return d["P1"]*d["V1"]*math.log(d["V2"]/d["V1"])
    # Stable also near k=1.
    return d["P1"]*d["V1"]*math.expm1((1-k)*math.log(d["V2"]/d["V1"]))/(1-k)

def _carnot(d):
    if d["Th"]<=d["Tc"]:
        raise ValueError("ordered reservoirs")
    return 1-d["Tc"]/d["Th"]

def _otto(d):
    if d["gamma"]<=1 or d["r"]<=1:
        raise ValueError("compression/heat capacity ratio")
    return -math.expm1((1-d["gamma"])*math.log(d["r"]))

def _diesel(d):
    if not 1<d["rho"]<d["r"] or d["gamma"]<=1:
        raise ValueError("cycle geometry")
    g=d["gamma"]; rho=d["rho"]
    return 1-d["r"]**(1-g)*math.expm1(g*math.log(rho))/(g*(rho-1))

def _brayton(d):
    if d["gamma"]<=1 or d["rp"]<=1:
        raise ValueError("pressure ratio")
    return -math.expm1((1/d["gamma"]-1)*math.log(d["rp"]))

def _van_der_waals(d):
    volume_per_mole=d["V"]/d["n"]
    if volume_per_mole<=d["b"]:
        raise ValueError("excluded volume")
    result=GAS_R*d["T"]/(volume_per_mole-d["b"])-d["a"]/volume_per_mole**2
    if result<=0:
        raise ValueError("nonphysical pressure")
    return result

def _clapeyron(d):
    return d["P1"]*math.exp(d["H"]/GAS_R*(1/d["T1"]-1/d["T2"]))

_MODELS = (
    Model("ideal_gas_isothermal",("reversible isothermal ideal gas process","reversible isothermal ideal gas expansion","reversible isothermal ideal gas compression"),
          {"n":NI,"T":T("temperature","constant temperature","T"),"V1":VI,"V2":VF},
          {"work":(W,"W=nRT ln(V2/V1)",_isothermal),
           "heat":(Q,"Q=W for U constant",_isothermal),
           "entropy":(S,"delta S=nR ln(V2/V1)",lambda d:_isothermal(d)/d["T"]),
           "internal_energy":(U,"delta U=0 for ideal gas at constant T",lambda d:0.0)}),
    Model("ideal_gas_isochoric",("isochoric ideal gas process","constant volume ideal gas process"),
          {"n":NI,"cv":CVR,"T1":TI,"T2":TF},
          {"work":(W,"W=0 at fixed volume",lambda d:0.),
           "heat":(Q,"Q=delta U=n Cv (T2-T1)",_du),
           "internal_energy":(U,"delta U=n Cv (T2-T1)",_du),
           "entropy":(S,"delta S=n Cv ln(T2/T1)",lambda d:d["n"]*d["cv"]*math.log(d["T2"]/d["T1"]))}),
    Model("ideal_gas_isobaric",("isobaric ideal gas process","constant pressure ideal gas process"),
          {"n":NI,"cv":CVR,"T1":TI,"T2":TF},
          {"work":(W,"W=nR(T2-T1)",_isobaric_work),
           "internal_energy":(U,"delta U=n Cv (T2-T1)",_du),
           "heat":(Q,"Q=n(Cv+R)(T2-T1)",lambda d:_du(d)+_isobaric_work(d)),
           "entropy":(S,"delta S=n(Cv+R) ln(T2/T1)",lambda d:d["n"]*_cp(d)*math.log(d["T2"]/d["T1"]))}),
    Model("ideal_gas_reversible_adiabatic",("reversible adiabatic ideal gas process","isentropic ideal gas process"),
          {"n":NI,"gamma":GAMMA,"T1":TI,"V1":VI,"V2":VF},
          {"temperature":(TF,"T2=T1(V1/V2)^(gamma-1)",_adiabatic_tf),
           "work":(W,"W=nR(T1-T2)/(gamma-1)",_adiabatic_work),
           "internal_energy":(U,"delta U=-W",lambda d:-_adiabatic_work(d)),
           "heat":(Q,"Q=0 for reversible adiabatic",lambda d:_adiabatic_tf(d)*0.),
           "entropy":(S,"delta S=0 for reversible adiabatic",lambda d:_adiabatic_tf(d)*0.)}),
    Model("polytropic_boundary_work",("quasistatic polytropic gas process","polytropic gas process"),
          {"P1":PI,"V1":VI,"V2":VF,"k":NUM("polytropic exponent","k")},
          {"work":(W,"W=integral(P1*(V1/V)^k dV) with continuous k=1 limit",_poly_work),
           "pressure":(P("final pressure","P2"),"P2=P1*(V1/V2)^k",_poly_pressure)}),
    Model("carnot_engine",("reversible Carnot heat engine","Carnot heat engine","Carnot engine"),
          {"Th":HOT,"Tc":COLD},{"efficiency":(ETA,"eta=1-Tc/Th",_carnot)}),
    Model("carnot_refrigerator",("reversible Carnot refrigerator","Carnot refrigerator"),
          {"Th":HOT,"Tc":COLD},{"cop":(COP,"COP=Tc/(Th-Tc)",lambda d:(1-_carnot(d))/_carnot(d))}),
    Model("carnot_heat_pump",("reversible Carnot heat pump","Carnot heat pump"),
          {"Th":HOT,"Tc":COLD},{"cop":(COP,"COP=Th/(Th-Tc)",lambda d:1/_carnot(d))}),
    Model("air_standard_otto",("air standard Otto cycle","ideal Otto cycle"),
          {"r":CR,"gamma":GAMMA},{"efficiency":(ETA,"eta=1-r^(1-gamma)",_otto)}),
    Model("air_standard_diesel",("air standard Diesel cycle","ideal Diesel cycle"),
          {"r":CR,"gamma":GAMMA,"rho":POS("cutoff ratio","rho","ρ")},
          {"efficiency":(ETA,"eta=1-r^(1-gamma)*(rho^gamma-1)/(gamma*(rho-1))",_diesel)}),
    Model("air_standard_brayton",("air standard Brayton cycle","ideal Brayton cycle"),
          {"rp":POS("pressure ratio","rp"),"gamma":GAMMA},
          {"efficiency":(ETA,"eta=1-rp^(1/gamma-1)",_brayton)}),
    Model("van_der_waals_equation",("van der Waals gas","van der Waals fluid"),
          {"n":NI,"T":T("temperature","T"),"V":V("volume","V"),
           "a":R((1,5,-2,0,-2,0),"Pa m^6/mol^2","attraction parameter","a",domain="nonnegative"),
           "b":R(_MOLAR_VOLUME,"m^3/mol","excluded molar volume","b",domain="nonnegative")},
          {"pressure":(P("pressure","P"),"P=RT/(V/n-b)-a/(V/n)^2",_van_der_waals)}),
    Model("clausius_clapeyron",("constant latent heat vaporization model","Clausius-Clapeyron vapor equilibrium"),
          {"P1":PI,"T1":TI,"T2":TF,"H":R(_MOLAR_ENERGY,"J/mol","molar enthalpy of vaporization","latent molar heat","H",domain="positive")},
          {"pressure":(P("final vapor pressure","final pressure","P2"),"ln(P2/P1)=H/R*(1/T1-1/T2)",_clapeyron)}),
    Model("dalton_ideal_mixture",("ideal gas binary mixture","binary ideal gas mixture"),
          {"n1":N("amount of first gas","n1"),"n2":N("amount of second gas","n2"),"T":T("temperature","T"),"V":V("volume","V")},
          {"first_pressure":(P("first partial pressure","partial pressure of first gas","P1"),"P1=n1 RT/V",lambda d:d["n1"]*GAS_R*d["T"]/d["V"]),
           "second_pressure":(P("second partial pressure","partial pressure of second gas","P2"),"P2=n2 RT/V",lambda d:d["n2"]*GAS_R*d["T"]/d["V"]),
           "total_pressure":(P("total pressure","P"),"P=(n1+n2)RT/V",lambda d:(d["n1"]+d["n2"])*GAS_R*d["T"]/d["V"]),
           "first_mole_fraction":(PROB("mole fraction of first gas","first mole fraction"),"x1=n1/(n1+n2)",lambda d:d["n1"]/(d["n1"]+d["n2"]))}),
)
def find_thermodynamic_process_models(question,choices):
    return solve_models(_MODELS,question,choices)
