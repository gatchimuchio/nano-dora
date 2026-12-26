# SPDX-License-Identifier: Apache-2.0
"""Numerical approximation errors and explicitly stated regime thresholds.

Relative error is |approx-exact|/|exact|; removable zero limits are handled
analytically. Qualitative validity is relative to the user-stated tolerance,
never an unmarked universal physical rule.
"""
import math,re
from .physics_model_support import Model,R,ANGLE,TIME,_lookup
from .quantity_laws import _DIMLESS,_LENGTH,_SPEED,_MASS,_DENSITY,_TEMPERATURE,_ENERGY
from .extended_physical_support import solve_extended_models,_scope
from .scientific_prose_adapter import _ASK,_compile
from .quantum_linear import _single

_C=299792458.;_K=1.380649e-23;_G=6.67430e-11
N=lambda *a:R(_DIMLESS,"1",*a)
P=lambda *a:R(_DIMLESS,"1",*a,domain="positive")
L=lambda *a:R(_LENGTH,"m",*a,domain="positive")
V=lambda *a:R(_SPEED,"m/s",*a,domain="nonnegative")
M=lambda *a:R(_MASS,"kg",*a,domain="positive")
TEMP=lambda *a:R(_TEMPERATURE,"K",*a,domain="positive")
TH=R(ANGLE,"rad","angle","theta")
SPEED=V("speed","v")
ERR=N("relative error","fractional error","error")
NUMBER=N("dimensionless number","criterion value")
TOL=R(_DIMLESS,"1","relative error tolerance","maximum allowed relative error","tolerance",domain="nonnegative")
LIMIT=R(_DIMLESS,"1","maximum criterion value","upper threshold","threshold",domain="positive")
def _relative(actual,approx):
    if actual==0:return 0. if approx==0 else math.nan
    return abs((approx-actual)/actual)

def _sin(d):
    x=abs(d["theta"])
    if x>math.pi/2:raise ValueError("small angle domain")
    return _relative(math.sin(x),x)

def _tan(d):
    x=abs(d["theta"])
    if x>=math.pi/2:raise ValueError("paraxial domain")
    return _relative(math.tan(x),x)

def _pendulum(d):
    x=abs(d["theta"])
    if x>=math.pi:raise ValueError("below separatrix")
    a,b=1.,math.cos(x/2)
    for _ in range(64):
        if abs(a-b)<=2e-15*a:break
        a,b=(a+b)/2,math.sqrt(a*b)
    else:raise ValueError("AGM convergence")
    return abs(1-a)

def _beta(d):
    beta=d["v"]/_C
    if not 0<=beta<1:raise ValueError("subluminal")
    return beta

def _ke(d):
    # K_nr/K_rel=(1+sqrt(1-beta^2))*sqrt(1-beta^2)/2.
    beta=_beta(d);s=math.sqrt(1-beta*beta)
    return beta*beta*(s+2)/(2*(1+s))

def _p(d):
    beta=_beta(d)
    return beta*beta/(1+math.sqrt(1-beta*beta))

def _doppler(d):
    beta=_beta(d)
    return _relative(math.sqrt((1-beta)/(1+beta)),1-beta)

def _redshift(d):
    u=2*_G*d["m"]/(_C**2*d["r"])
    if not 0<=u<1:raise ValueError("outside Schwarzschild radius")
    return _relative(math.sqrt(1-u),1-u/2)

def _boltz(d):
    x=(d["E"]-d["mu"])/(_K*d["T"])
    if x<=0:raise ValueError("positive gap")
    return math.exp(-x)

def _stirling(d):
    n=int(d["n"])
    if not 1<=n<=1e6:raise ValueError("bounded factorial")
    logapprox=(n+.5)*math.log(n)-n+.5*math.log(2*math.pi)
    return abs(math.expm1(logapprox-math.lgamma(n+1)))

def _poisson(d):
    n=int(d["n"]);x=int(d["x"]);p=d["p"]
    if n>10000 or not 0<=x<=n or not 0<p<1:raise ValueError("interior binomial probability")
    logbin=math.lgamma(n+1)-math.lgamma(x+1)-math.lgamma(n-x+1)+x*math.log(p)+(n-x)*math.log1p(-p)
    mean=n*p
    logpois=x*math.log(mean)-mean-math.lgamma(x+1)
    return abs(math.expm1(logpois-logbin))

def _dipole(d):
    u=d["ratio"]/2
    if not 0<u<1:raise ValueError("observer outside pair")
    return u*u*(2-u*u)

def _rayleigh(d):
    x=1.22*d["lambda"]/d["D"]
    if not 0<x<=1:raise ValueError("Rayleigh geometry")
    return _relative(math.asin(x),x)

def _exp(d):
    x=d["x"]
    return _relative(math.exp(x),1+x)

def _log(d):
    x=d["x"]
    if x<=-1:raise ValueError("log domain")
    return _relative(math.log1p(x),x)

def _entry(name,headers,inputs,formula,op,criterion=False):
    return Model(name,headers,inputs,{"value":(NUMBER if criterion else ERR,formula,op)}),criterion

_MODELS=(
 _entry("small_angle_sine",("small-angle sine approximation","linear sine approximation"),{"theta":TH},"|theta-sin(theta)|/|sin(theta)|",_sin),
 _entry("paraxial_tangent",("paraxial tangent approximation","small-angle tangent approximation"),{"theta":TH},"|theta-tan(theta)|/|tan(theta)|",_tan),
 _entry("pendulum_small_angle_period",("small-angle simple pendulum period approximation","small amplitude pendulum period approximation"),{"theta":R(ANGLE,"rad","angular amplitude","amplitude","theta")},"1-AGM(1,cos(theta/2)); comparison with elliptic period",_pendulum),
 _entry("nonrelativistic_kinetic_energy",("nonrelativistic kinetic energy approximation","classical kinetic energy approximation to relativistic energy"),{"v":SPEED},"error=1-K_classical/K_relativistic",_ke),
 _entry("nonrelativistic_momentum",("nonrelativistic momentum approximation","classical momentum approximation to relativistic momentum"),{"v":SPEED},"error=1-sqrt(1-beta^2)",_p),
 _entry("first_order_doppler",("first-order longitudinal recession Doppler approximation","linear recession Doppler frequency ratio approximation"),{"v":SPEED},"compare 1-beta with sqrt((1-beta)/(1+beta))",_doppler),
 _entry("weak_field_redshift",("weak field Schwarzschild photon frequency approximation","linear gravitational frequency ratio approximation"),{"m":M("central mass","mass","M"),"r":L("emission radius","radius","r")},"compare 1-GM/(rc^2) with sqrt(1-2GM/(rc^2))",_redshift),
 _entry("boltzmann_vs_fermi",("Boltzmann approximation to Fermi Dirac occupation","classical approximation to Fermi-Dirac occupation"),{"E":R(_ENERGY,"J","state energy","energy","E"),"mu":R(_ENERGY,"J","chemical potential","mu"),"T":TEMP("temperature","T")},"relative occupation error=exp[-(E-mu)/(kT)]",_boltz),
 _entry("boltzmann_vs_bose",("Boltzmann approximation to Bose Einstein occupation","classical approximation to Bose-Einstein occupation"),{"E":R(_ENERGY,"J","state energy","energy","E"),"mu":R(_ENERGY,"J","chemical potential","mu"),"T":TEMP("temperature","T")},"relative occupation error=exp[-(E-mu)/(kT)]",_boltz),
 _entry("stirling_factorial",("leading Stirling factorial approximation","Stirling approximation with square root prefactor"),{"n":R(_DIMLESS,"1","factorial argument","integer","n",domain="count")},"relative error from exp(log Stirling-log Gamma(n+1))",_stirling),
 _entry("poisson_vs_binomial",("Poisson approximation to binomial event probability","Poisson approximation of binomial probability at specified count"),{"n":R(_DIMLESS,"1","number of trials","trials","n",domain="count"),"p":R(_DIMLESS,"1","success probability","p",domain="probability"),"x":R(_DIMLESS,"1","event count","success count","x",domain="nonnegative")},"relative mass error comparing Pois(np) and Bin(n,p)",lambda d:_poisson(d) if d["x"].is_integer() else math.nan),
 _entry("farfield_axial_dipole",("far-field axial dipole approximation to two opposite point charges","axial point dipole far field approximation"),{"ratio":P("charge separation to observation distance ratio","separation ratio")},"u=d/(2r), relative electric field error=2u^2-u^4",_dipole),
 _entry("small_angle_rayleigh",("small-angle Rayleigh angular resolution approximation","paraxial circular aperture Rayleigh angle approximation"),{"lambda":L("wavelength","lambda"),"D":L("aperture diameter","diameter","D")},"compare 1.22 lambda/D with asin(1.22 lambda/D)",_rayleigh),
 _entry("linear_exponential",("first-order exponential approximation","linear approximation to exponential"),{"x":N("argument","x")},"|1+x-exp(x)|/exp(x)",_exp),
 _entry("linear_logarithm",("first-order logarithm approximation","linear approximation to natural logarithm of one plus argument"),{"x":N("argument","x")},"|x-log(1+x)|/|log(1+x)|",_log),
 _entry("reynolds",("Reynolds criterion for Newtonian flow","Reynolds number regime check"),{"rho":R(_DENSITY,"kg/m^3","fluid density","density","rho",domain="positive"),"v":V("characteristic speed","speed","v"),"L":L("characteristic length","length","L"),"mu":R((1,-1,-1,0,0,0),"Pa s","dynamic viscosity","viscosity","mu",domain="positive")},"Re=rho v L/mu",lambda d:d["rho"]*d["v"]*d["L"]/d["mu"],True),
 _entry("mach",("Mach number compressibility criterion","Mach number regime check"),{"v":V("flow speed","speed","v"),"c":R(_SPEED,"m/s","sound speed","c",domain="positive")},"Ma=v/c",lambda d:d["v"]/d["c"],True),
 _entry("knudsen",("Knudsen continuum criterion","Knudsen number regime check"),{"l":L("mean free path","lambda"),"L":L("characteristic length","length","L")},"Kn=lambda/L",lambda d:d["l"]/d["L"],True),
 _entry("biot",("Biot lumped thermal capacitance criterion","Biot number regime check"),{"h":R((1,0,-3,-1,0,0),"W/m^2/K","heat transfer coefficient","h",domain="positive"),"L":L("characteristic length","length","L"),"k":R((1,1,-3,-1,0,0),"W/m/K","thermal conductivity","k",domain="positive")},"Bi=hL/k",lambda d:d["h"]*d["L"]/d["k"],True),
 _entry("peclet",("thermal Peclet number regime check","thermal Peclet criterion"),{"v":V("flow speed","speed","v"),"L":L("characteristic length","length","L"),"a":R((0,2,-1,0,0,0),"m^2/s","thermal diffusivity","alpha",domain="positive")},"Pe=vL/alpha",lambda d:d["v"]*d["L"]/d["a"],True),
)
def find_approximation_regime_models(question,choices):
    if not isinstance(question,str):return ()
    # Quantitative requests reuse existing scalar matching.
    direct=solve_extended_models(tuple(m for m,_ in _MODELS),question,choices)
    if direct:return direct
    q=" ".join(question.split())
    ask=re.search(r"[.;]\s*(?:is|does)\s+(?:the\s+)?(?:approximation\s+(?:within|meet)|(?:regime\s+)?criterion\s+(?:within|meet)|regime\s+within)\s+(?:the\s+)?(?:specified\s+|stated\s+)?(?:tolerance|threshold|limit)\s*\?\s*$",q,re.I)
    if not ask:return ()
    source=q[:ask.start()].strip();compiled=[]
    for model,criterion in _MODELS:
        scope=_scope(model.headers).match(source)
        if scope is None:continue
        body=source[scope.end():].strip(" .;:,")
        role=LIMIT if criterion else TOL
        extended=Model(model.name,model.headers,{**model.inputs,"threshold":role},model.outputs)
        obs=_compile(body,extended)
        if obs is None:continue
        d={k:v for k,_,v in obs};threshold=d.pop("threshold")
        try:value=float(model.outputs["value"][2](d))
        except (ArithmeticError,ValueError,TypeError):continue
        if not math.isfinite(value) or value<0:continue
        valid=value<=threshold
        compiled.append((model,valid,value,threshold,obs))
    if len(compiled)!=1:return ()
    m,valid,value,threshold,obs=compiled[0]
    positive={"yes","valid","within tolerance","within the tolerance","within threshold","criterion satisfied","acceptable"}
    negative={"no","invalid","outside tolerance","outside the tolerance","above threshold","criterion not satisfied","not acceptable"}
    hits=[i for i,c in enumerate(choices) if isinstance(c,str) and " ".join(c.casefold().strip(" .!?").split()) in (positive if valid else negative)]
    return _single(hits,"regime_check:"+m.name,"within" if valid else "outside",
                   (f"explicit observations={obs}",m.outputs["value"][1],f"computed={value:.17g}; stated threshold={threshold:.17g}"))
