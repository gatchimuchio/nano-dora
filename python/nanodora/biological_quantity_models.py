# SPDX-License-Identifier: Apache-2.0
"""Abstract textbook enzyme and population models with declared parameters.

No intervention design, pathogen traits, real organism data, or laboratory
procedure is represented; these are bounded scalar mathematical relations.
"""
import math
from .chemical_model_input import (
    CONC,TIME,RATE,INV_TIME,ELAPSED,role,read_state,checked_value,close_columns,reader,
)
from .quantity_laws import _DIMLESS

_POS=lambda x:x>0
_NONNEG=lambda x:x>=0
_FRAC=lambda x:0<=x<=1
_ANY=math.isfinite

def _enzyme(question,mode):
    roles={
        "s":role(CONC,"mol/m^3","substrate concentration","[S]"),
        "km":role(CONC,"mol/m^3","michaelis constant","michaelis-menten constant","Km","K_m"),
        "vm":role(RATE,"mol/m^3/s","maximum reaction rate","maximum rate","maximum velocity","Vmax","V_max"),
        "v":role(RATE,"mol/m^3/s","initial reaction rate","initial rate","initial velocity","reaction rate","velocity","v"),
        "f":role(_DIMLESS,"1","fraction of maximum rate","fraction of maximum velocity","v/Vmax"),
    }
    if mode=="mixed":
        roles.update(
            a=role(_DIMLESS,"1","alpha","α","free-enzyme kinetic factor"),
            b=role(_DIMLESS,"1","alpha prime","alpha'","α'","enzyme-substrate kinetic factor"))
        headers=("mixed-inhibition michaelis-menten model","mixed inhibition michaelis-menten model",
                 "michaelis-menten model with explicit mixed inhibition factors")
    else:
        headers=("michaelis-menten enzyme","michaelis-menten enzyme model","michaelis menten model",
                 "michaelis-menten model","uninhibited michaelis-menten enzyme")
    p=read_state(question,headers,roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    if mode=="mixed":
        if not {"a","b"}<=s.keys() or min(s["a"],s["b"])<1:return None
        a,b=s["a"],s["b"]
    else:
        a=b=1
    limits={"s":_NONNEG,"km":_POS,"vm":_POS,"v":_NONNEG,"f":lambda x:0<=x<1/b}
    if mode=="mixed":limits.update(a=lambda x:x>=1,b=lambda x:x>=1)
    forms=[
       ("f",("s","km"),lambda x,k:x/(a*k+b*x)),
       ("v",("f","vm"),lambda f,v:f*v),
       ("f",("v","vm"),lambda v,vm:v/vm),
       ("s",("f","km"),lambda f,k:a*k*f/(1-b*f)),
    ]
    # Inverse Michaelis constant and maximum rate require a nonzero,
    # identifiable velocity. A zero-rate experiment alone is degenerate.
    if s.get("s",0)>0:
        forms.append(("km",("s","f"),lambda x,f:x*(1-b*f)/(a*f) if f else None))
    if s.get("v",0)>0:
        forms.append(("vm",("v","f"),lambda v,f:v/f if f else None))
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value("michaelis_menten_"+mode+"_"+target,v[target],target,spec,display,s,
                         f"v/Vmax=S/(alpha*Km+alpha_prime*S); alpha={a}; alpha_prime={b}")


def _population(question,mode):
    roles={
      "n0":role(_DIMLESS,"1","initial population size","initial population","initial abundance","N0"),
      "n":role(_DIMLESS,"1","final population size","population size","final population","population","N"),
      "r":role(INV_TIME,"1/s","intrinsic per-capita growth rate","intrinsic growth rate","per-capita growth rate","growth constant","r"),
      "t":ELAPSED,
      "rate":role(INV_TIME,"1/s","instantaneous population growth rate","instantaneous population change rate","dN/dt"),
    }
    if mode=="logistic":
        roles["k"]=role(_DIMLESS,"1","carrying capacity","K")
        headers=("continuous logistic population model","continuous logistic growth model",
                 "continuous logistic population growth","logistic population growth model")
    else:
        roles["doubling"]=role(TIME,"s","doubling time")
        headers=("continuous exponential population model","continuous exponential growth model",
                 "exponential population growth model")
    p=read_state(question,headers,roles,roles)
    if not p:return None
    s,target,spec,display=p
    if target in s:return None
    if mode=="logistic":
        if "k" not in s or s["k"]<=0:return None
        k=s["k"]
        if any(s[x]>k for x in ("n0","n") if x in s):return None
        if target in {"n0","n","r","t","rate"} and s.get("n0")==k:
            # Exact equilibrium is a valid forward state, but cannot
            # identify elapsed time or intrinsic growth parameter.
            if target=="n":result=k
            elif target=="rate" and "r" in s:result=0.0
            else:return None
            if "n" in s and s["n"]!=k:return None
            if s.get("t",0)<0 or s.get("r",0)<0:return None
            return checked_value("continuous_logistic_"+target,result,target,spec,display,s,"N=K equilibrium")
        limits={"n0":lambda x:0<x<k,"n":lambda x:0<x<k,"r":_POS,"t":_NONNEG,"k":_POS,"rate":_NONNEG}
        def forward(n0,r,t):
            return k/(1+(k/n0-1)*math.exp(-r*t))
        def inv(n0,n):
            return math.log((k/n0-1)/(k/n-1))
        forms=[
           ("n",("n0","r","t"),forward),
           ("n0",("n","r","t"),lambda n,r,t:k/(1+(k/n-1)*math.exp(r*t))),
           ("t",("n0","n","r"),lambda n0,n,r:inv(n0,n)/r),
           ("rate",("r","n"),lambda r,n:r*n*(1-n/k)),
        ]
        if s.get("t",0)>0:forms.append(("r",("n0","n","t"),lambda n0,n,t:inv(n0,n)/t))
    else:
        limits={"n0":_POS,"n":_POS,"r":_ANY,"t":_NONNEG,"rate":_ANY,"doubling":_POS}
        forms=[
           ("n",("n0","r","t"),lambda n0,r,t:n0*math.exp(r*t)),
           ("n0",("n","r","t"),lambda n,r,t:n*math.exp(-r*t)),
           ("r",("doubling",),lambda d:math.log(2)/d),
           ("rate",("r","n"),lambda r,n:r*n),
        ]
        if s.get("r",0)>0 or "doubling" in s:
            forms.append(("doubling",("r",),lambda r:math.log(2)/r))
        if "r" in s and s["r"]!=0:
            forms.append(("t",("n0","n","r"),lambda n0,n,r:math.log(n/n0)/r))
        if s.get("t",0)>0:
            forms.append(("r",("n0","n","t"),lambda n0,n,t:math.log(n/n0)/t))
    v=close_columns(s,limits,forms)
    if not v or target not in v:return None
    return checked_value("continuous_"+mode+"_"+target,v[target],target,spec,display,s,
                         "N'=r*N*(1-N/K)" if mode=="logistic" else "N'=r*N",
                         "derived="+str(tuple(sorted(v.items()))))


def _selection(question):
    # A single abstract biallelic diploid locus: random mating produces
    # Hardy-Weinberg zygotes; explicitly supplied relative fitnesses are
    # observational model weights, not intervention recommendations.
    # Case-folding of genotype labels would conflate AA/aa; use distinct
    # descriptive role labels for the two homologous types instead.
    roles={
      "p":role(_DIMLESS,"1","initial first-allele frequency","initial allele 1 frequency","first-allele frequency"),
      "waa":role(_DIMLESS,"1","first homozygote relative fitness","first homozygote fitness"),
      "wab":role(_DIMLESS,"1","heterozygote relative fitness","heterozygote fitness"),
      "wbb":role(_DIMLESS,"1","second homozygote relative fitness","second homozygote fitness"),
    }
    targets={
      "p1":role(_DIMLESS,"1","post-selection first-allele frequency","final first-allele frequency"),
      "w":role(_DIMLESS,"1","mean relative fitness","mean fitness"),
      "aa":role(_DIMLESS,"1","post-selection first homozygote frequency"),
      "ab":role(_DIMLESS,"1","post-selection heterozygote frequency"),
      "bb":role(_DIMLESS,"1","post-selection second homozygote frequency"),
    }
    p=read_state(question,("single-locus diploid viability selection model with hardy-weinberg zygotes",
                          "biallelic diploid selection model with hardy-weinberg zygotes"),roles,targets)
    if not p:return None
    s,target,spec,display=p
    if set(s)!=set(roles) or not 0<=s["p"]<=1 or min(s["waa"],s["wab"],s["wbb"])<0:return None
    p=s["p"];q=1-p
    weights=(p*p*s["waa"],2*p*q*s["wab"],q*q*s["wbb"])
    mean=sum(weights)
    if mean<=0:return None
    aa,ab,bb=(w/mean for w in weights)
    result={"p1":aa+ab/2,"w":mean,"aa":aa,"ab":ab,"bb":bb}[target]
    return checked_value("single_locus_viability_selection_"+target,result,target,spec,display,s,
                         f"zygote frequencies={p*p,2*p*q,q*q}; normalized survivor frequencies={aa,ab,bb}")


def find_biological_quantity_models(question,choices):
    return reader(question,choices,(lambda q:_enzyme(q,"simple"),lambda q:_enzyme(q,"mixed"),
                                    lambda q:_population(q,"logistic"),lambda q:_population(q,"exponential"),
                                    _selection))
