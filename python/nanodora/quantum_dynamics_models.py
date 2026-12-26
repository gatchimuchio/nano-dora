# SPDX-License-Identifier: Apache-2.0
"""Candidate-independent quantum time evolution and bound-state calculations."""
import math
from .physics_model_support import *
from .quantity_laws import _DIMLESS,_LENGTH,_MASS,_ENERGY,_FREQUENCY,_SPEED

H=6.62607015e-34
HBAR=H/(2*math.pi)
C=299792458.
M=R(_MASS,"kg","particle mass","mass","m",domain="positive")
T=R(TIME,"s","interaction time","elapsed time","duration","time","t",domain="nonnegative")
N=R(_DIMLESS,"1","quantum number","state quantum number","n",domain="count")
L=R(_LENGTH,"m","well width","box length","length","L",domain="positive")
OMEGA=R(ANGULAR_RATE,"rad/s","angular Rabi frequency","Rabi angular frequency","Rabi frequency","Ω",domain="nonnegative")
PROB=R(_DIMLESS,"1","excited-state probability","excitation probability","probability of excited state","excited state probability","excited state population")

def _rabi(x):
    w=math.hypot(x["detuning"],x["omega"])
    return 0. if w==0 else (x["omega"]/w)**2*math.sin(w*x["t"]/2)**2

def _tunnel(x):
    e,v=x["e"],x["v"]
    if not 0<e<v:
        raise ValueError("sub-barrier model requires 0<E<V0")
    u=4*e*(v-e)/v**2
    y=x["l"]*math.sqrt(2*x["m"]*(v-e))/HBAR
    # exp(-2y) form prevents overflow at thick barriers.
    a=math.exp(-2*y)
    return 4*u*a/(4*u*a+math.expm1(-2*y)**2)

def _overbarrier(x):
    e,v=x["e"],x["v"]
    if not e>v>0:
        raise ValueError("above-barrier model requires E>V0>0")
    k=x["l"]*math.sqrt(2*x["m"]*(e-v))/HBAR
    return 1/(1+v*v/(4*e*(e-v))*math.sin(k)**2)

def _well(x):
    return H*H*x["n"]**2/(8*x["m"]*x["l"]**2)

def _transition(x):
    if x["n1"]==x["n2"]:
        raise ValueError("transition requires two states")
    return H*H*abs(x["n2"]**2-x["n1"]**2)/(8*x["m"]*x["l"]**2)

def _spread(x):
    return math.hypot(x["s"],HBAR*x["t"]/(2*x["m"]*x["s"]))

_BARRIER={"m":M,"l":R(_LENGTH,"m","barrier width","width","a",domain="positive"),
          "e":R(_ENERGY,"J","kinetic energy","particle energy","incident energy","E",domain="positive"),
          "v":R(_ENERGY,"J","barrier height","potential barrier height","V0",domain="positive")}
_T=R(_DIMLESS,"1","transmission probability","transmission coefficient","probability of transmission")
_R=R(_DIMLESS,"1","reflection probability","reflection coefficient","probability of reflection")

_MODELS=(
    Model("resonant_rabi_initial_ground",("resonantly driven two-level quantum system initially in the ground state",
                        "resonant two-level system initially in the ground state"),
          {"omega":OMEGA,"t":T},{
        "excited":(PROB,"P_e=sin²(Ωt/2)",lambda x:math.sin(x["omega"]*x["t"]/2)**2),
        "ground":(R(_DIMLESS,"1","ground-state probability","ground state probability","probability of ground state"),"P_g=cos²(Ωt/2)",lambda x:math.cos(x["omega"]*x["t"]/2)**2)}),
    Model("detuned_rabi_initial_ground",("coherently driven two-level system initially in the ground state under rotating-wave approximation",
                        "detuned two-level system initially in the ground state in the rotating-wave approximation"),
          {"omega":OMEGA,"t":T,"detuning":R(ANGULAR_RATE,"rad/s","angular detuning","detuning","Δ")},{
        "excited":(PROB,"P_e=Ω²/(Ω²+Δ²) sin²(t sqrt(Ω²+Δ²)/2)",_rabi),
        "ground":(R(_DIMLESS,"1","ground-state probability","ground state probability","probability of ground state"),"P_g=1−P_e",lambda x:1-_rabi(x)),
        "w":(R(ANGULAR_RATE,"rad/s","generalized Rabi frequency","effective angular Rabi frequency"),"Ω_eff=sqrt(Ω²+Δ²)",lambda x:math.hypot(x["omega"],x["detuning"]))}),
    Model("rectangular_quantum_subbarrier",("nonrelativistic particle incident on a rectangular potential barrier with equal zero outside potentials",
                        "nonrelativistic quantum particle tunneling through a rectangular barrier"),
          _BARRIER,{"t":(_T,"T=[1+V0²sinh²(κa)/(4E(V0−E))]⁻¹; κ=sqrt(2m(V0−E))/ℏ",_tunnel),
                    "r":(_R,"R=1−T",lambda x:1-_tunnel(x))}),
    Model("rectangular_quantum_abovebarrier",("nonrelativistic particle incident above a rectangular barrier with equal zero outside potentials",
                        "nonrelativistic quantum particle incident above a rectangular barrier"),
          _BARRIER,{"t":(_T,"T=[1+V0²sin²(ka)/(4E(E−V0))]⁻¹; k=sqrt(2m(E−V0))/ℏ",_overbarrier),
                    "r":(_R,"R=1−T",lambda x:1-_overbarrier(x))}),
    Model("infinite_well_stationary_state",("particle in a one-dimensional infinite square well","nonrelativistic particle in a one-dimensional infinite potential well"),
          {"m":M,"l":L,"n":N},{
        "e":(R(_ENERGY,"J","energy eigenvalue","state energy","energy"),"E_n=n²h²/(8mL²)",_well),
        "lambda":(R(_LENGTH,"m","de Broglie wavelength","standing wave wavelength","wavelength"),"λ=2L/n",lambda x:2*x["l"]/x["n"]),
        "p":(R((1,1,-1,0,0,0),"kg m/s","root mean square momentum","rms momentum","momentum magnitude"),"sqrt(<p²>)=nh/(2L)",lambda x:x["n"]*H/(2*x["l"]))}),
    Model("infinite_well_energy_transition",("particle transition in a one-dimensional infinite square well",
                        "transition between two states in a one-dimensional infinite square well"),
          {"m":M,"l":L,"n1":R(_DIMLESS,"1","initial quantum number","initial state quantum number","n1",domain="count"),
           "n2":R(_DIMLESS,"1","final quantum number","final state quantum number","n2",domain="count")},{
        "e":(R(_ENERGY,"J","photon energy","transition energy magnitude","energy difference magnitude"),"|ΔE|=h²|n₂²−n₁²|/(8mL²)",_transition),
        "f":(R(_FREQUENCY,"Hz","photon frequency","transition frequency"),"ν=|ΔE|/h",lambda x:_transition(x)/H),
        "lambda":(R(_LENGTH,"m","photon wavelength","transition wavelength"),"λ=hc/|ΔE|",lambda x:H*C/_transition(x))}),
    Model("minimum_uncertainty_free_gaussian",("nonrelativistic free Gaussian wave packet initially at minimum uncertainty with no position momentum covariance",
                        "free nonrelativistic minimum-uncertainty Gaussian wave packet initially uncorrelated"),
          {"m":M,"t":T,"s":R(_LENGTH,"m","initial position standard deviation","initial position uncertainty","initial rms width","σ0",domain="positive")},{
        "s":(R(_LENGTH,"m","position standard deviation","position uncertainty","rms width","final rms width","final position standard deviation"),"σ_x(t)=sqrt(σ_x(0)²+(ℏt/(2mσ_x(0)))²)",_spread),
        "p":(R((1,1,-1,0,0,0),"kg m/s","momentum standard deviation","momentum uncertainty"),"σ_p=ℏ/(2σ_x(0))",lambda x:HBAR/(2*x["s"]))})
)
def find_quantum_dynamics_models(question,choices):
    return solve_models(_MODELS,question,choices)
