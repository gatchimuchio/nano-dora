# SPDX-License-Identifier: Apache-2.0
"""General finite-state ideal aqueous charge and phase-partition balances.

No acid constants, biological membrane compositions, solvents or species
identities are guessed. Only explicitly supplied abstract equilibrium
parameters enter these candidate-independent computations.
"""
import math
from .chemical_model_input import (
    R_GAS,FARADAY,CONC,VOLTAGE,TEMPERATURE_ROLE,role,read_state,checked_value,reader,
)
from .quantity_laws import _DIMLESS,_VOLUME,_AMOUNT

def _acid(question,degree):
    kind=("monoprotic","diprotic","triprotic")[degree-1]
    roles={
       "c":role(CONC,"mol/m^3","total acid concentration","analytical acid concentration","acid concentration"),
       "kw":role(_DIMLESS,"1","water ion product","water autoprotolysis constant","Kw","K_w"),
       "plus":role(CONC,"mol/m^3","spectator monovalent cation concentration","counterion concentration"),
       "minus":role(CONC,"mol/m^3","spectator monovalent anion concentration"),
    }
    for i in range(1,degree+1):
        aliases=(f"acid dissociation constant {i}",f"Ka{i}",f"K_a{i}")
        if degree==1:aliases+=("acid dissociation constant","Ka","K_a")
        roles["ka"+str(i)]=role(_DIMLESS,"1",*aliases)
    targets={
       "h":role(CONC,"mol/m^3","hydrogen ion concentration","proton concentration","hydronium concentration","[H+]"),
       "oh":role(CONC,"mol/m^3","hydroxide concentration","hydroxide ion concentration","[OH-]"),
       "ph":role(_DIMLESS,"1","pH"),
       "poh":role(_DIMLESS,"1","pOH"),
       "dissociation":role(_DIMLESS,"1","total dissociated fraction","fraction of acid dissociated"),
       "mean":role(_DIMLESS,"1","mean negative charge per acid molecule","mean dissociation number"),
       "neutral":role(CONC,"mol/m^3","undissociated acid concentration","neutral acid concentration"),
       "ionized":role(CONC,"mol/m^3","total acid anion concentration","ionized acid concentration"),
    }
    for j in range(1,degree+1):
        targets["c"+str(j)]=role(CONC,"mol/m^3",f"{j}-fold deprotonated acid concentration")
        targets["f"+str(j)]=role(_DIMLESS,"1",f"{j}-fold deprotonated acid fraction")
    headers=("ideal "+kind+" acid equilibrium model","ideal aqueous "+kind+" acid model",
             "ideal pure "+kind+" acid equilibrium model")
    z=read_state(question,headers,roles,targets)
    if z is None:return None
    state,target,spec,display=z
    required={"c","kw",*("ka"+str(i) for i in range(1,degree+1))}
    if not required<=state.keys():return None
    c=state["c"]/1000
    plus=state.get("plus",0)/1000
    minus=state.get("minus",0)/1000
    if "ideal pure " in question.casefold() and (plus!=0 or minus!=0):return None
    kw=state["kw"]
    ka=tuple(state["ka"+str(i)] for i in range(1,degree+1))
    if not (0<c<=1000 and 0<=plus<=1000 and 0<=minus<=1000 and
            1e-100<=kw<=1 and all(1e-100<=x<=1e10 for x in ka)):return None
    # At proton activity h, alpha_j = (prod Ka_i)*h^-j / denominator.
    logs=[0.]
    for x in ka:logs.append(logs[-1]+math.log(x))
    def state_at(logh):
        exponent=[v-j*logh for j,v in enumerate(logs)]
        top=max(exponent)
        weights=[math.exp(v-top) for v in exponent]
        total=sum(weights)
        fractions=tuple(v/total for v in weights)
        h=math.exp(logh)
        oh=kw/h
        mean=sum(j*f for j,f in enumerate(fractions))
        res=math.fsum((h,plus,-oh,-minus,-c*mean))
        return res,h,oh,fractions,mean
    low,high=-400.,30.
    if state_at(low)[0]>=0 or state_at(high)[0]<=0:return None
    # Electroneutrality residual is strictly increasing with h; water
    # dissociation ensures a positive unique root at finite concentration.
    for _ in range(180):
        middle=(low+high)/2
        residual,h,oh,alpha,mean=state_at(middle)
        if residual>0:high=middle
        else:low=middle
        if high-low<1e-13:break
    residual,h,oh,alpha,mean=state_at((low+high)/2)
    if abs(residual)>1e-8*max(h,oh,plus,minus,c,1e-100):return None
    results={"h":1000*h,"oh":1000*oh,"ph":-math.log10(h),"poh":-math.log10(oh),
             "dissociation":sum(alpha[1:]),"mean":mean,"neutral":c*alpha[0]*1000,
             "ionized":1000*c*sum(alpha[1:])}
    for j in range(1,degree+1):
        results["c"+str(j)]=1000*c*alpha[j]
        results["f"+str(j)]=alpha[j]
    return checked_value("aqueous_"+kind+"_charge_balance_"+target,results[target],target,spec,display,state,
                         f"proton molarity={h:.17g}; hydroxide molarity={oh:.17g}; acid charge fractions={alpha}",
                         f"charge residual={residual:.3g} mol/L; mass and water ion product preserved")


def _partition(question,repeated):
    roles={
       "k":role(_DIMLESS,"1","phase 2 to phase 1 partition coefficient","partition coefficient","distribution coefficient","K"),
       "v1":role(_VOLUME,"m^3","phase 1 volume","initial phase volume","original phase volume"),
       "v2":role(_VOLUME,"m^3","phase 2 volume","fresh phase volume","extracting phase volume"),
       "n":role(_AMOUNT,"mol","initial solute amount","total solute amount"),
    }
    targets={
       "remaining":role(_DIMLESS,"1","fraction remaining","phase 1 solute fraction"),
       "extracted":role(_DIMLESS,"1","fraction extracted","extracted fraction"),
       "left":role(_AMOUNT,"mol","remaining solute amount","solute amount in phase 1"),
       "out":role(_AMOUNT,"mol","extracted solute amount","solute amount extracted"),
       "c1":role(CONC,"mol/m^3","phase 1 concentration","remaining solute concentration"),
    }
    if repeated:
        roles["rounds"]=role(_DIMLESS,"1","number of identical fresh extractions","number of extractions","extractions")
        headers=("ideal repeated equilibrium extraction model","ideal repeated phase partition model")
    else:
        headers=("ideal two-phase partition equilibrium","ideal two-phase partition model","ideal single equilibrium extraction model")
        targets["c2"]=role(CONC,"mol/m^3","phase 2 concentration")
    parsed=read_state(question,headers,roles,targets)
    if not parsed:return None
    s,target,spec,display=parsed
    required={"k","v1","v2"}
    if repeated:required.add("rounds")
    if not required<=s.keys() or any(s[x]<=0 for x in required):return None
    rounds=s.get("rounds",1.0)
    if not rounds.is_integer() or rounds>10000:return None
    n=s.get("n",0.)
    if n<0 or target not in ("extracted","remaining") and "n" not in s:return None
    z=s["k"]*s["v2"]/s["v1"]
    logr=-rounds*math.log1p(z)
    remaining=math.exp(logr)
    extracted=-math.expm1(logr)
    out={"remaining":remaining,"extracted":extracted,"left":n*remaining,
         "out":n*extracted,"c1":n*remaining/s["v1"]}
    if not repeated:out["c2"]=n*extracted/s["v2"]
    return checked_value("ideal_partition_"+("repeated_" if repeated else "single_")+target,out[target],target,spec,display,s,
                         "K=c2/c1; new phase 2 solvent each repeated extraction",
                         f"remaining fraction={remaining:.17g}; extracted fraction={extracted:.17g}")


def _membrane(question):
    roles={
       "z":role(_DIMLESS,"1","ion charge number","ion valence","charge number","valence","z"),
       "t":TEMPERATURE_ROLE,
       "i":role(CONC,"mol/m^3","intracellular ion concentration","inside ion concentration","internal ion concentration"),
       "o":role(CONC,"mol/m^3","extracellular ion concentration","outside ion concentration","external ion concentration"),
    }
    targets={
       "e":role(VOLTAGE,"V","inside-relative-to-outside equilibrium potential","inside relative to outside equilibrium potential",
                "inside-relative-to-outside membrane potential","inside relative to outside membrane potential"),
       "ratio":role(_DIMLESS,"1","outside to inside ion concentration ratio","external to internal ion concentration ratio"),
    }
    p=read_state(question,("ideal single-ion nernst membrane equilibrium","ideal membrane equilibrium for a single ion"),
                 roles,targets)
    if not p:return None
    s,target,spec,display=p
    if set(s)!=set(roles) or s["z"]==0 or not s["z"].is_integer() or abs(s["z"])>10 or min(s["t"],s["i"],s["o"])<=0:return None
    logr=math.log(s["o"])-math.log(s["i"])
    v=R_GAS*s["t"]*logr/(s["z"]*FARADAY)
    result=v if target=="e" else math.exp(logr)
    return checked_value("single_ion_nernst_membrane_"+target,result,target,spec,display,s,
                         "electric potential inside minus outside, RT/(zF)*ln(c_out/c_in)")


def find_aqueous_electroneutrality(question, choices):
    return reader(question,choices,(lambda q:_acid(q,1),lambda q:_acid(q,2),lambda q:_acid(q,3),
                                    lambda q:_partition(q,False),lambda q:_partition(q,True),_membrane))
