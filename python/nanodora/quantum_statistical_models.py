# SPDX-License-Identifier: Apache-2.0
"""Angular-momentum coupling, quantum gases, and statistical occupations.

All angular momentum quantum numbers are dimensionless; energies refer to
the explicitly specified one-particle model. Chemical potential is not
silently assumed zero except for the photon-specific models.
"""
import math
from .physics_model_support import Model, R, solve_models, FIELD_B
from .quantity_laws import _DIMLESS, _ENERGY, _TEMPERATURE, _PRESSURE, _MASS, _FREQUENCY

_K=1.380649e-23
_H=6.62607015e-34
_HBAR=_H/(2*math.pi)
_C=299792458.
_E=1.602176634e-19
_M_E=9.1093837139e-31
_MU_B=_E*_HBAR/(2*_M_E)
_EPS0=8.8541878188e-12
_NUMBER_DENSITY=(0,-3,0,0,0,0)
_ENERGY_DENSITY=(1,-1,-2,0,0,0)
_MAG_MOMENT=(0,2,0,0,0,1)
_MOMENTUM=(1,1,-1,0,0,0)
NUM=lambda *n:R(_DIMLESS,"1",*n)
NONNEG=lambda *n:R(_DIMLESS,"1",*n,domain="nonnegative")
POS=lambda *n:R(_DIMLESS,"1",*n,domain="positive")
COUNT=lambda *n:R(_DIMLESS,"1",*n,domain="count")
E=lambda *n:R(_ENERGY,"J",*n)
EP=lambda *n:R(_ENERGY,"J",*n,domain="positive")
TEMP=R(_TEMPERATURE,"K","temperature","T",domain="positive")
L=NONNEG("orbital angular momentum quantum number","orbital quantum number","L")
S=NONNEG("spin angular momentum quantum number","spin quantum number","S")
J=NONNEG("total angular momentum quantum number","total quantum number","J")
A=E("spin orbit coupling constant","spin-orbit coupling constant","A")
N=R(_NUMBER_DENSITY,"m^-3","number density","particle density","n",domain="positive")
M=R(_MASS,"kg","particle mass","mass","m",domain="positive")
F=R(_FREQUENCY,"Hz","frequency","f","nu","ν",domain="positive")
_B=R(FIELD_B,"T","magnetic field","field strength","B",domain="nonnegative")

def _quantum(x):
    if x<0 or x>1e5 or not (2*x).is_integer():
        raise ValueError("quantum number")
    return x

def _ls(d):
    l,s,j=(_quantum(d[x]) for x in ("L","S","J"))
    if not l.is_integer() or not abs(l-s)<=j<=l+s or not (l+s-j).is_integer():
        raise ValueError("invalid angular momentum addition")
    return l*(l+1),s*(s+1),j*(j+1)

def _spin_orbit(d):
    l,s,j=_ls(d)
    return d["A"]*(j-l-s)/2

def _lande(d):
    l,s,j=_ls(d)
    if j==0:
        raise ValueError("J=0 does not define g_J")
    return 1+(j+s-l)/(2*j)

def _zeeman(d):
    g=_lande(d)
    m=d["mJ"]
    if abs(m)>d["J"] or not (m+d["J"]).is_integer():
        raise ValueError("magnetic quantum number")
    return _MU_B*g*m*d["B"]

def _fermi_momentum(d):
    return _HBAR*(3*math.pi**2*d["n"])**(1/3)

def _fermi_energy(d):
    p=_fermi_momentum(d)
    if p/(d["m"]*_C)>0.1:
        raise ValueError("nonrelativistic regime not satisfied")
    return p*p/(2*d["m"])

def _fermi_occupation(d):
    x=(d["E"]-d["mu"])/(_K*d["T"])
    ex=math.exp(-abs(x))
    return ex/(1+ex) if x>=0 else 1/(1+ex)

def _bose_occupation(d):
    x=(d["E"]-d["mu"])/(_K*d["T"])
    if x<=0:
        raise ValueError("Bose occupation requires E>mu")
    if x>700:
        return 0.
    return 1/math.expm1(x)

def _planck_occupation(d):
    x=_H*d["f"]/(_K*d["T"])
    return 0. if x>700 else 1/math.expm1(x)

def _hydrogen_level(d,n):
    if d["Z"]>137 or n>1e6:
        raise ValueError("nonrelativistic hydrogenic range")
    reduced_mass=_M_E/(1+_M_E/d["M"])
    return -reduced_mass*_E**4*d["Z"]**2/(2*(4*math.pi*_EPS0*_HBAR*n)**2)

def _hydrogen_transition(d):
    if d["ni"]==d["nf"]:
        raise ValueError("distinct levels")
    return abs(_hydrogen_level(d,d["ni"])-_hydrogen_level(d,d["nf"]))

def _einstein_cv(d):
    x=_H*d["f"]/(_K*d["T"])
    e=math.exp(-x)
    return 3*_K*d["N"]*x*x*e/(-math.expm1(-x))**2

def _photon_u(d):
    return math.pi**2/15*(_K*d["T"])**4/(_HBAR*_C)**3

def _harmonic_e(d):
    return _H*d["f"]*(d["n"]+.5) if d["n"].is_integer() else math.nan

_MODELS=(
    Model("ls_spin_orbit",("LS coupling spin orbit model","LS-coupled spin orbit model","Russell Saunders spin orbit model"),
          {"L":L,"S":S,"J":J,"A":A},
          {"energy":(E("spin orbit energy","spin-orbit energy","energy shift"),"A[J(J+1)-L(L+1)-S(S+1)]/2",_spin_orbit)}),
    Model("ls_lande_factor",("LS coupling Lande factor model","LS coupling Landé factor model","LS-coupled atomic level"),
          {"L":L,"S":S,"J":J},
          {"g_factor":(NUM("Lande factor","Landé factor","g factor","gJ"),"gJ=1+[J(J+1)+S(S+1)-L(L+1)]/[2J(J+1)]",_lande),
           "degeneracy":(NUM("magnetic degeneracy","degeneracy"),"2J+1 with angular momentum selection",lambda d:2*math.sqrt(_ls(d)[2]+.25))}),
    Model("ls_weak_field_zeeman",("LS coupled weak field Zeeman model","weak field LS Zeeman model"),
          {"L":L,"S":S,"J":J,"mJ":NUM("magnetic quantum number","mJ"),"B":_B},
          {"energy_shift":(E("Zeeman energy shift","energy shift","delta E"),"delta E=mu_B*g_J*mJ*B",_zeeman)}),
    Model("zero_temperature_fermi_gas",("nonrelativistic zero temperature spin one-half Fermi gas","nonrelativistic degenerate spin one-half Fermi gas"),
          {"n":N,"m":M},
          {"fermi_energy":(EP("Fermi energy","EF"),"pF=hbar(3pi^2 n)^(1/3); EF=pF^2/(2m)",_fermi_energy),
           "fermi_momentum":(R(_MOMENTUM,"kg m/s","Fermi momentum","pF"),"pF=hbar(3pi^2 n)^(1/3)",lambda d:math.sqrt(2*d["m"]*_fermi_energy(d))),
           "fermi_temperature":(R(_TEMPERATURE,"K","Fermi temperature","TF"),"TF=EF/k_B",lambda d:_fermi_energy(d)/_K),
           "mean_energy":(E("mean kinetic energy","mean energy per particle"),"<E>=3EF/5",lambda d:.6*_fermi_energy(d)),
           "pressure":(R(_PRESSURE,"Pa","degeneracy pressure","pressure"),"P=2nEF/5",lambda d:.4*d["n"]*_fermi_energy(d))}),
    Model("fermi_dirac_occupation",("Fermi Dirac occupation model","Fermi-Dirac occupation model"),
          {"E":E("state energy","energy","E"),"mu":E("chemical potential","mu","μ"),"T":TEMP},
          {"occupation":(NUM("mean occupation","occupation probability","occupation"),"f(E)=1/[exp((E-mu)/kT)+1]",_fermi_occupation)}),
    Model("bose_einstein_occupation",("Bose Einstein occupation model","Bose-Einstein occupation model"),
          {"E":E("state energy","energy","E"),"mu":E("chemical potential","mu","μ"),"T":TEMP},
          {"occupation":(NUM("mean occupation","occupation number","occupation"),"n(E)=1/[exp((E-mu)/kT)-1]",_bose_occupation)}),
    Model("thermal_single_photon_mode",("thermal photon mode","thermal electromagnetic mode"),
          {"f":F,"T":TEMP},
          {"occupation":(NUM("mean photon number","mean occupation"),"n=1/expm1(hf/kT)",_planck_occupation),
           "thermal_energy":(E("mean thermal energy","mean energy excluding zero point"),"hf/expm1(hf/kT)",lambda d:_H*d["f"]*_planck_occupation(d))}),
    Model("equilibrium_photon_gas",("equilibrium photon gas","blackbody photon gas"),
          {"T":TEMP},
          {"energy_density":(R(_ENERGY_DENSITY,"J/m^3","energy density","u"),"u=pi^2(kT)^4/[15(hbar c)^3]",_photon_u),
           "pressure":(R(_PRESSURE,"Pa","radiation pressure","P"),"P=u/3",lambda d:_photon_u(d)/3),
           "entropy_density":(R((1,-1,-2,-1,0,0),"J/m^3/K","entropy density"),"s=4u/(3T)",lambda d:4*_photon_u(d)/(3*d["T"]))}),
    Model("hydrogenic_reduced_mass",("nonrelativistic hydrogenic ion model","reduced mass hydrogenic ion model"),
          {"Z":COUNT("atomic number","nuclear charge number","Z"),"M":R(_MASS,"kg","nuclear mass","M",domain="positive"),
           "n":COUNT("principal quantum number","n")},
          {"energy":(E("level energy","energy","En"),"En=-mu e^4 Z^2/[2(4pi epsilon0 hbar n)^2]",lambda d:_hydrogen_level(d,d["n"]))}),
    Model("hydrogenic_transition",("nonrelativistic hydrogenic transition model","hydrogenic reduced mass transition"),
          {"Z":COUNT("atomic number","nuclear charge number","Z"),"M":R(_MASS,"kg","nuclear mass","M",domain="positive"),
           "ni":COUNT("initial principal quantum number","ni"),"nf":COUNT("final principal quantum number","nf")},
          {"photon_energy":(EP("photon energy","transition energy"),"|Ei-Ef|",_hydrogen_transition),
           "photon_wavelength":(R((0,1,0,0,0,0),"m","photon wavelength","wavelength"),"hc/|Ei-Ef|",lambda d:_H*_C/_hydrogen_transition(d)),
           "photon_frequency":(R(_FREQUENCY,"Hz","photon frequency","frequency"),"|Ei-Ef|/h",lambda d:_hydrogen_transition(d)/_H)}),
    Model("quantum_harmonic_oscillator_level",("quantum harmonic oscillator energy model","quantum harmonic oscillator level"),
          {"f":F,"n":NONNEG("oscillator quantum number","quantum number","n")},
          {"energy":(E("level energy","energy"),"En=hf(n+1/2)",_harmonic_e)}),
    Model("einstein_solid",("Einstein solid heat capacity model","Einstein crystal heat capacity"),
          {"f":F,"T":TEMP,"N":COUNT("number of atoms","N")},
          {"heat_capacity":(R((1,2,-2,-1,0,0),"J/K","heat capacity","Cv"),"Cv=3Nk x^2 exp(-x)/(1-exp(-x))^2, x=hf/kT",_einstein_cv)}),
    Model("spin_half_paramagnet",("noninteracting spin one-half paramagnet","independent two-level magnetic dipoles"),
          {"mu":R(_MAG_MOMENT,"A m^2","magnetic moment magnitude","mu","μ",domain="positive"),"B":_B,"T":TEMP,"n":N},
          {"polarization":(NUM("spin polarization","polarization"),"p=tanh(mu B/kT)",lambda d:math.tanh(d["mu"]*d["B"]/(_K*d["T"]))),
           "magnetization":(R((0,-1,0,0,0,1),"A/m","magnetization"),"M=n mu tanh(mu B/kT)",lambda d:d["n"]*d["mu"]*math.tanh(d["mu"]*d["B"]/(_K*d["T"])))}),
)
def find_quantum_statistical_models(question,choices):
    return solve_models(_MODELS,question,choices)
