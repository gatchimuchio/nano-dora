# SPDX-License-Identifier: Apache-2.0
"""Electrochemical, ideal dilute solution and optical equilibrium models.

Conventions are explicit: standard concentration 1 mol/L, equilibrium
activities dimensionless, cell reaction n is the positive electron count.
No reaction, reagent, charge balance or chemical species is inferred.
"""
import math
from .chemical_model_input import (
    R_GAS,FARADAY,CONC,TEMPERATURE,VOLTAGE,MOL_ENERGY,LENGTH,PRESSURE,MOLALITY,
    TEMPERATURE_ROLE,role,read_state,checked_value,close_columns,reader,
)
from .quantity_laws import _DIMLESS

_POS=lambda x:x>0
_NONNEG=lambda x:x>=0
_ANY=math.isfinite
_INT=lambda x:1<=x<=100 and x.is_integer()

def _electrochem(question):
    roles={
       "n":role(_DIMLESS,"1","electrons transferred","number of electrons transferred","electron count","n"),
       "t":TEMPERATURE_ROLE,
       "q":role(_DIMLESS,"1","reaction quotient","Q"),
       "e0":role(VOLTAGE,"V","standard cell potential","standard cell voltage","standard potential","E0","E°"),
       "e":role(VOLTAGE,"V","cell potential","cell voltage","E"),
       "g0":role(MOL_ENERGY,"J/mol","standard gibbs energy change","standard gibbs free energy change","standard reaction gibbs energy","ΔG°","delta G0"),
       "g":role(MOL_ENERGY,"J/mol","gibbs energy change","gibbs free energy change","reaction gibbs energy","ΔG","delta G"),
       "k":role(_DIMLESS,"1","equilibrium constant","K"),
    }
    p=read_state(question,("reversible electrochemical cell","nernst cell","cell obeying the nernst equation",
                          "ideal electrochemical cell","electrochemical cell at equilibrium"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s or "n" not in s:return None
    if "at equilibrium" in question.casefold():
        if "e" in s and s["e"]!=0 or "g" in s and s["g"]!=0:return None
        s.update(e=0.0,g=0.0)
        if "k" in s:
            if "q" in s and not math.isclose(s["q"],s["k"],rel_tol=1e-8):return None
            s["q"]=s["k"]
        elif "q" in s:
            s["k"]=s["q"]
    limits={"n":_INT,"t":_POS,"q":_POS,"e0":_ANY,"e":_ANY,"g0":_ANY,"g":_ANY,"k":_POS}
    forms=(
      ("g0",("e0","n"),lambda e,n:-n*FARADAY*e),
      ("e0",("g0","n"),lambda g,n:-g/(n*FARADAY)),
      ("g",("e","n"),lambda e,n:-n*FARADAY*e),
      ("e",("g","n"),lambda g,n:-g/(n*FARADAY)),
      ("e",("e0","n","t","q"),lambda e,n,t,q:e-R_GAS*t*math.log(q)/(n*FARADAY)),
      ("e0",("e","n","t","q"),lambda e,n,t,q:e+R_GAS*t*math.log(q)/(n*FARADAY)),
      ("q",("e","e0","n","t"),lambda e,e0,n,t:math.exp((e0-e)*n*FARADAY/(R_GAS*t))),
      ("g0",("k","t"),lambda k,t:-R_GAS*t*math.log(k)),
      ("k",("g0","t"),lambda g,t:math.exp(-g/(R_GAS*t))),
    )
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    if "at equilibrium" in question.casefold() and "q" in v and "k" in v and not math.isclose(v["q"],v["k"],rel_tol=1e-7):return None
    return checked_value("electrochemical_thermodynamic_"+target,v[target],target,spec,display,s,
                         "E=E°-RT ln Q/(nF); ΔG=-nFE; ΔG°=-RT ln K")


def _absorbance(question):
    absorptivity=(0,2,0,0,-1,0)
    roles={
      "a":role(_DIMLESS,"1","absorbance","optical absorbance","A"),
      "tr":role(_DIMLESS,"1","transmittance","fraction transmitted","transmitted fraction"),
      "c":role(CONC,"mol/m^3","concentration","molar concentration","absorber concentration","c"),
      "l":role(LENGTH,"m","optical path length","path length","pathlength","l"),
      "epsilon":role(absorptivity,"m^2/mol","molar absorptivity","molar extinction coefficient","epsilon","ε"),
    }
    p=read_state(question,("beer-lambert model","beer-lambert solution","beer lambert solution",
                          "solution obeying beer-lambert law","solution obeying the beer-lambert law"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    limits={"a":_NONNEG,"tr":lambda x:0<x<=1,"c":_NONNEG,"l":_POS,"epsilon":_POS}
    forms=[
      ("a",("epsilon","c","l"),lambda e,c,l:e*c*l),
      ("tr",("a",),lambda a:10.**(-a)),
      ("a",("tr",),lambda t:-math.log10(t)),
      ("c",("a","epsilon","l"),lambda a,e,l:a/(e*l)),
    ]
    # Concentration zero is physically possible but it cannot identify
    # absorptivity or path length independently.
    if s.get("c") != 0:
        # If c is derived as zero we simply do not form further inverse
        # estimates, since the only compatible measurement then is A=0.
        if "c" in s and s["c"]>0:
            forms.extend((("epsilon",("a","c","l"),lambda a,c,l:a/(c*l)),
                         ("l",("a","c","epsilon"),lambda a,c,e:a/(c*e))))
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value("beer_lambert_"+target,v[target],target,spec,display,s,"A=epsilon*c*l; T=10^(-A)")


def _osmotic(question):
    roles={
      "p":role(PRESSURE,"Pa","osmotic pressure","π","pi"),
      "c":role(CONC,"mol/m^3","solute concentration","molar concentration","concentration","c"),
      "t":TEMPERATURE_ROLE,
      "i":role(_DIMLESS,"1","van't hoff factor","van’t hoff factor","vant hoff factor","i"),
    }
    p=read_state(question,("ideal dilute osmotic solution","ideal dilute solution obeying the van't hoff equation",
                          "ideal osmotic solution","ideal dilute solution with osmotic equilibrium"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    limits={k:_POS for k in roles}
    limits["p"]=_NONNEG
    limits["c"]=_NONNEG
    forms=[
       ("p",("i","c","t"),lambda i,c,t:i*c*R_GAS*t),
       ("c",("p","i","t"),lambda p,i,t:p/(i*R_GAS*t)),
    ]
    if "c" in s and s["c"]>0:
        forms.extend((("t",("p","i","c"),lambda p,i,c:p/(i*c*R_GAS)),
                      ("i",("p","c","t"),lambda p,c,t:p/(c*t*R_GAS))))
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value("ideal_osmotic_"+target,v[target],target,spec,display,s,"π=i*c*R*T")


def _temperature_shift(question,mode):
    kd=tuple(a-b for a,b in zip(TEMPERATURE,MOLALITY))
    label="freezing point depression" if mode=="freezing" else "boiling point elevation"
    roles={
      "shift":role(TEMPERATURE,"K",label,"temperature shift","temperature difference","ΔT"),
      "k":role(kd,"K*kg/mol",("cryoscopic constant" if mode=="freezing" else "ebullioscopic constant"),
               ("freezing point depression constant" if mode=="freezing" else "boiling point elevation constant"),
               ("Kf" if mode=="freezing" else "Kb")),
      "b":role(MOLALITY,"mol/kg","solute molality","molality","b","m"),
      "i":role(_DIMLESS,"1","van't hoff factor","van’t hoff factor","vant hoff factor","i"),
    }
    p=read_state(question,("ideal dilute "+label+" model","ideal "+label+" model"),roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    # The scalar is a magnitude in kelvin; temperature differences in °C
    # cannot pass the absolute-temperature conversion of the common reader.
    if "shift" in s and ("°C" in question or "celsius" in question.casefold() or "degC" in question):return None
    if display and display.offset:return None
    limits={"shift":_NONNEG,"k":_POS,"b":_NONNEG,"i":_POS}
    forms=[
       ("shift",("i","b","k"),lambda i,b,k:i*b*k),
       ("b",("shift","i","k"),lambda t,i,k:t/(i*k)),
    ]
    if s.get("b",0)>0:
        forms.extend((("k",("shift","b","i"),lambda t,b,i:t/(b*i)),
                      ("i",("shift","b","k"),lambda t,b,k:t/(b*k))))
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value("ideal_colligative_"+mode+"_"+target,v[target],target,spec,display,s,
                         "ΔT=i*K*m; positive shift magnitude in kelvin")


def _ksp(question):
    roles={
      "p":role(_DIMLESS,"1","cation stoichiometric coefficient","cation coefficient"),
      "q":role(_DIMLESS,"1","anion stoichiometric coefficient","anion coefficient"),
      "a0":role(CONC,"mol/m^3","initial cation concentration","background cation concentration"),
      "b0":role(CONC,"mol/m^3","initial anion concentration","background anion concentration"),
      "k":role(_DIMLESS,"1","solubility product","Ksp","K_sp"),
      "s":role(CONC,"mol/m^3","molar solubility","equilibrium molar solubility","salt solubility"),
    }
    targets={**roles,
      "a":role(CONC,"mol/m^3","equilibrium cation concentration","saturated cation concentration"),
      "b":role(CONC,"mol/m^3","equilibrium anion concentration","saturated anion concentration")}
    p=read_state(question,("ideal dilute salt solubility model","ideal dilute solubility product model",
                          "ideal uncomplexed salt solubility model"),roles,targets)
    if not p:return None
    state,target,spec,display=p
    if target in state or not {"p","q","a0","b0"}<=state.keys():return None
    p,q=(state[x] for x in ("p","q"))
    a,b=(state[x]/1000 for x in ("a0","b0"))
    if not (p.is_integer() and q.is_integer() and 1<=p<=12 and 1<=q<=12 and 0<=a<1e10 and 0<=b<1e10):return None
    def logq(x):
        ai,bi=a+p*x,b+q*x
        return p*math.log(ai)+q*math.log(bi) if min(ai,bi)>0 else -math.inf
    if target=="k":
        if set(state)!={"p","q","a0","b0","s"} or state["s"]<=0:return None
        result=math.exp(logq(state["s"]/1000))
        x=state["s"]/1000
    else:
        if set(state)!={"p","q","a0","b0","k"} or state["k"]<=0 or target not in {"s","a","b"}:return None
        logk=math.log(state["k"])
        # Require dissolution into an initially unsaturated solution.
        # Supersaturation and precipitation from existing solid require
        # different mass balances; do not silently use negative solubility.
        if logq(0)>=logk:return None
        lo,hi=0.,1.
        for _ in range(180):
            if logq(hi)>=logk:break
            hi*=2.
        else:return None
        for _ in range(500):
            x=(lo+hi)/2
            z=logq(x)
            if abs(z-logk)<=1e-10:break
            if z<logk:lo=x
            else:hi=x
        if abs(logq(x)-logk)>1e-7:return None
        result=1000*{"s":x,"a":a+p*x,"b":b+q*x}[target]
    return checked_value("ideal_solubility_product_"+target,result,target,spec,display,state,
                         "Ksp=(a0+p*s)^p(b0+q*s)^q; 1 mol/L standard concentration",
                         f"extent={x:.17g} mol/L; positive root")


def find_chemical_equilibrium_models(question,choices):
    return reader(question,choices,(_electrochem,_absorbance,_osmotic,
                                    lambda q:_temperature_shift(q,"freezing"),
                                    lambda q:_temperature_shift(q,"boiling"),_ksp))
