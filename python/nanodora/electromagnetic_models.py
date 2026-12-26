# SPDX-License-Identifier: Apache-2.0
"""Ideal sinusoidal circuits, transients, induction and charged-particle motion."""
import math
from .physics_model_support import *
from .quantity_laws import _DIMLESS,_CURRENT,_VOLTAGE,_RESISTANCE,_LENGTH,_MASS,_SPEED,_FORCE,_FREQUENCY,_ENERGY
from .composed_quantity_laws import _CAPACITANCE,_INDUCTANCE,_CHARGE,_AREA

PI2=2*math.pi
V=R(_VOLTAGE,"V","voltage","supply voltage","source voltage","V",domain="nonnegative")
V_RMS=R(_VOLTAGE,"V","rms voltage","source rms voltage","rms source voltage","rms applied voltage","V_rms",domain="positive")
RES=R(_RESISTANCE,"Ω","resistance","R",domain="positive")
CAP=R(_CAPACITANCE,"F","capacitance","C",domain="positive")
IND=R(_INDUCTANCE,"H","inductance","L",domain="positive")
T=R(TIME,"s","elapsed time","duration","time","t",domain="nonnegative")
FREQ=R(_FREQUENCY,"Hz","frequency","driving frequency","f",domain="positive")
CUR=R(_CURRENT,"A","current","current magnitude","I")
P=R(POWER,"W","power","average power","average dissipated power","mean power","power dissipation")
Q=R(_CHARGE,"C","charge","stored charge","Q")
ENERGY=R(_ENERGY,"J","energy","stored energy","E")
TAU=R(TIME,"s","time constant","τ","tau")
V_CAP=R(_VOLTAGE,"V","capacitor voltage","voltage across capacitor")
V_IND=R(_VOLTAGE,"V","inductor voltage","voltage across inductor")
R_OMEGA=R(_RESISTANCE,"Ω","impedance magnitude","impedance","Z")
PF=R(_DIMLESS,"1","power factor")
PHI=R(ANGLE,"rad","impedance phase","phase angle","phase of voltage relative to current","phase of impedance")

def _z(x):
    w=PI2*x["f"]
    reactance=w*x["l"]-1/(w*x["c"])
    return math.hypot(x["r"],reactance), reactance

def _rlc(x,k):
    z,react=_z(x)
    return {"z":z,"x":react,"i":x["v"]/z,"p":x["v"]**2*x["r"]/z**2,
            "pf":x["r"]/z,"phi":math.atan2(react,x["r"]),"v_r":x["v"]*x["r"]/z,
            "v_l":x["v"]*PI2*x["f"]*x["l"]/z,"v_c":x["v"]/(PI2*x["f"]*x["c"]*z)}[k]

def _rc(x,k,charge):
    t=x["t"]/(x["r"]*x["c"])
    v=x["v"]*(-math.expm1(-t) if charge else math.exp(-t))
    i=x["v"]/x["r"]*math.exp(-t)*(1 if charge else -1)
    return {"vc":v,"i":i,"q":x["c"]*v,"e":.5*x["c"]*v*v,"tau":x["r"]*x["c"]}[k]

def _rl(x,k):
    t=x["t"]*x["r"]/x["l"]
    i=x["v"]/x["r"]*(-math.expm1(-t))
    return {"i":i,"vl":x["v"]*math.exp(-t),"e":.5*x["l"]*i*i,"tau":x["l"]/x["r"]}[k]

def _per_turn_flux(x):
    return x["b"]*x["a"]*math.cos(x["theta"])

def _particle(x,k):
    if x["q"]==0 or x["v"]>=.1*299792458:
        raise ValueError("nonrelativistic charged-particle regime required")
    w=abs(x["q"])*x["b"]/x["m"]
    return {"r":x["v"]/w,"f":w/PI2,"t":PI2/w,"force":abs(x["q"])*x["v"]*x["b"]}[k]

_MODELS=(
    Model("series_rlc_steady_state",("ideal series RLC circuit in sinusoidal steady state","series RLC circuit in sinusoidal steady state","series RLC circuit"),
          {"r":RES,"l":IND,"c":CAP,"f":FREQ,"v":V_RMS},{
        "z":(R_OMEGA,"|Z|=sqrt(R²+(ωL−1/(ωC))²)",lambda x:_rlc(x,"z")),
        "x":(R(_RESISTANCE,"Ω","net reactance","reactance","X"),"X=ωL−1/(ωC)",lambda x:_rlc(x,"x")),
        "i":(R(_CURRENT,"A","rms current","current rms"),"I_rms=V_rms/|Z|",lambda x:_rlc(x,"i")),
        "p":(P,"P=I_rms² R",lambda x:_rlc(x,"p")),
        "pf":(PF,"cosφ=R/|Z|",lambda x:_rlc(x,"pf")),
        "phi":(PHI,"φ=atan2(X,R)",lambda x:_rlc(x,"phi")),
        "v_r":(R(_VOLTAGE,"V","rms resistor voltage"),"V_R=IR",lambda x:_rlc(x,"v_r")),
        "v_l":(R(_VOLTAGE,"V","rms inductor voltage"),"V_L=IωL",lambda x:_rlc(x,"v_l")),
        "v_c":(R(_VOLTAGE,"V","rms capacitor voltage"),"V_C=I/(ωC)",lambda x:_rlc(x,"v_c"))}),
    Model("series_lc_resonance",("ideal LC oscillator","ideal LC circuit","series RLC resonance","ideal series RLC resonant circuit"),
          {"l":IND,"c":CAP},{
        "f":(R(_FREQUENCY,"Hz","resonant frequency","natural frequency","frequency"),"f=1/(2πsqrt(LC))",lambda x:1/(PI2*math.sqrt(x["l"]*x["c"]))),
        "t":(R(TIME,"s","period","oscillation period"),"T=2πsqrt(LC)",lambda x:PI2*math.sqrt(x["l"]*x["c"])),
        "w":(R(ANGULAR_RATE,"rad/s","angular frequency","resonant angular frequency"),"ω=1/sqrt(LC)",lambda x:1/math.sqrt(x["l"]*x["c"]))}),
    *(Model("rc_"+mode,headers,{"r":RES,"c":CAP,"t":T,"v":source},{
        "vc":(V_CAP,"V_C(t)="+formula,lambda x,ch=charge:_rc(x,"vc",ch)),
        "i":(R(_CURRENT,"A","signed charging current","signed current","charging current"),"I=C dV_C/dt",lambda x,ch=charge:_rc(x,"i",ch)),
        "q":(Q,"Q=CV_C",lambda x,ch=charge:_rc(x,"q",ch)),
        "e":(ENERGY,"U=CV_C²/2",lambda x,ch=charge:_rc(x,"e",ch)),
        "tau":(TAU,"τ=RC",lambda x,ch=charge:_rc(x,"tau",ch))})
      for mode,headers,source,charge,formula in (
       ("charging",("ideal RC circuit charging from zero voltage","initially uncharged series RC circuit charging from a constant voltage source","charging initially uncharged RC circuit"),
        V,True,"V_s(1-exp(-t/RC))"),
       ("discharging",("ideal RC discharge through a resistor","discharging isolated RC circuit","isolated RC circuit discharging through a resistor"),
        R(_VOLTAGE,"V","initial capacitor voltage","initial voltage","V0",domain="nonnegative"),False,"V_0 exp(-t/RC)"))
    ),
    Model("rl_step_response",("ideal series RL circuit starting from zero current","RL circuit with a DC voltage step and zero initial current"),
          {"r":RES,"l":IND,"t":T,"v":V},{
        "i":(CUR,"I(t)=V/R(1-exp(-tR/L))",lambda x:_rl(x,"i")),
        "vl":(V_IND,"V_L(t)=V exp(-tR/L)",lambda x:_rl(x,"vl")),
        "tau":(TAU,"τ=L/R",lambda x:_rl(x,"tau")),
        "e":(ENERGY,"U=LI²/2",lambda x:_rl(x,"e"))}),
    Model("uniform_normal_flux",("flat coil in a uniform magnetic field","planar coil in a uniform magnetic field"),
          {"b":R(FIELD_B,"T","magnetic field magnitude","magnetic field","B",domain="nonnegative"),
           "a":R(_AREA,"m^2","area of each turn","turn area","area","A",domain="positive"),
           "theta":R(ANGLE,"rad","angle between field and area normal","angle with area normal","normal angle","theta"),
           "n":R(_DIMLESS,"1","number of turns","turns","N",domain="count")},{
        "flux":(R(FLUX,"Wb","magnetic flux per turn","flux through each turn"),"Φ=B A cosθ",_per_turn_flux),
        "link":(R(FLUX,"Wb","flux linkage","total flux linkage"),"Ψ=N B A cosθ",lambda x:x["n"]*_per_turn_flux(x))}),
    Model("faraday_finite_flux",("coil with a change in flux per turn","coil experiencing a finite change in magnetic flux per turn"),
          {"n":R(_DIMLESS,"1","number of turns","turns","N",domain="count"),
           "delta":R(FLUX,"Wb","change in flux per turn","flux change per turn","flux change","delta flux"),
           "t":R(TIME,"s","time interval","elapsed time","duration","t",domain="positive")},{
        "emf":(R(_VOLTAGE,"V","average emf magnitude","magnitude of average induced emf","induced emf magnitude"),"|emf|=N|ΔΦ|/Δt",lambda x:x["n"]*abs(x["delta"])/x["t"]),
        "signed":(R(_VOLTAGE,"V","signed average induced emf","signed average emf"),"emf=-NΔΦ/Δt",lambda x:-x["n"]*x["delta"]/x["t"])}),
    Model("nonrelativistic_cyclotron",("nonrelativistic charged particle moving perpendicular to a uniform magnetic field","nonrelativistic charged particle in perpendicular uniform magnetic field"),
          {"q":R(_CHARGE,"C","particle charge","electric charge","charge","q"),"m":R(_MASS,"kg","particle mass","mass","m",domain="positive"),
           "b":R(FIELD_B,"T","magnetic field strength","magnetic field magnitude","magnetic field","B",domain="positive"),
           "v":R(_SPEED,"m/s","speed","particle speed","v",domain="positive")},{
        "r":(R(_LENGTH,"m","gyroradius","cyclotron radius","orbital radius","radius"),"r=mv/(|q|B)",lambda x:_particle(x,"r")),
        "f":(R(_FREQUENCY,"Hz","cyclotron frequency","gyration frequency"),"f=|q|B/(2πm)",lambda x:_particle(x,"f")),
        "t":(R(TIME,"s","cyclotron period","orbital period"),"T=2πm/(|q|B)",lambda x:_particle(x,"t")),
        "force":(R(_FORCE,"N","magnetic force magnitude"),"F=|q|vB",lambda x:_particle(x,"force"))})
)

def find_electromagnetic_models(question,choices):
    return solve_models(_MODELS,question,choices)
