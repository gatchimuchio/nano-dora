# SPDX-License-Identifier: Apache-2.0
"""合成可能な科学観測: 完全な条件、役割、単位から結果を導出する。
Independent textbook relations; no dataset identifiers or candidate-based input inference.
References: OpenStax University Physics vols. 1–2, Chemistry 2e,
Biology 2e, Introductory Statistics 2e. Applicability is deliberately finite.
"""
import math
import re
from .scientific_natural_r30 import (
    r, rule, check, classical, _views, _target, _observed, _choice, admissible,
    P, NN, Q, CNT, M, L, L0, AREA, VOL, V, A, F, T0, TEMP, DT, ENERGY,
    W, FREQ, PRESS, DENS, VOLT, RES, CUR, CAP, CHRP, BF, MOL, MOL0, MM,
    CONC0, MOLEN, MOLENT, HC, RG, SIGMA,
)
INTENSITY=r((1,0,-3,0,0,0),"W/m^2","positive")
# Every field is a typed role; declarations are interchangeable in order.
MODELS=(
    ("static incompressible fluid", {"rho":(DENS,"density"),"g":(A,"gravitational acceleration"),"h":(L0,"depth")},
     rule("hydrostatic_gauge",(),{"rho":DENS,"g":A,"h":L0},("p",PRESS,"gauge pressure","rho*g*h",lambda d:d["rho"]*d["g"]*d["h"]))),
    ("static incompressible fluid under external pressure", {"p0":(PRESS,"surface pressure"),"rho":(DENS,"density"),"g":(A,"gravitational acceleration"),"h":(L0,"depth")},
     rule("hydrostatic_absolute",(),{"p0":PRESS,"rho":DENS,"g":A,"h":L0},("p",PRESS,"absolute pressure","p0+rho*g*h",lambda d:d["p0"]+d["rho"]*d["g"]*d["h"]))),
    ("fully submerged body in a uniform fluid", {"rho":(DENS,"fluid density"),"g":(A,"gravitational acceleration"),"v":(VOL,"displaced volume")},
     rule("buoyancy",(),{"rho":DENS,"g":A,"v":VOL},("f",F,"buoyant force","rho*g*v",lambda d:d["rho"]*d["g"]*d["v"]))),
    ("steady incompressible flow", {"a1":(AREA,"inlet area"),"v1":(V,"inlet speed"),"a2":(AREA,"outlet area")},
     rule("continuity",(),{"a1":AREA,"v1":V,"a2":AREA},("v2",V,"outlet speed","a1*v1/a2",lambda d:d["a1"]*d["v1"]/d["a2"]))),
    ("steady inviscid incompressible horizontal flow", {"p1":(PRESS,"inlet pressure"),"rho":(DENS,"density"),"v1":(V,"inlet speed"),"v2":(V,"outlet speed")},
     rule("bernoulli",(),{"p1":PRESS,"rho":DENS,"v1":V,"v2":V},("p2",PRESS,"outlet pressure","p1+rho*(v1*v1-v2*v2)/2",lambda d:d["p1"]+d["rho"]*(d["v1"]*d["v1"]-d["v2"]*d["v2"])/2))),
    ("uniform axially loaded bar", {"f":(F,"tensile force"),"a":(AREA,"cross sectional area|cross-sectional area")},
     rule("stress",(),{"f":F,"a":AREA},("s",PRESS,"tensile stress","f/a",lambda d:d["f"]/d["a"]))),
    ("uniformly stretched bar", {"dl":(L0,"extension"),"l":(L,"original length")},
     rule("strain",(),{"dl":L0,"l":L},("e",NN,"engineering strain","dl/l",lambda d:d["dl"]/d["l"]))),
    ("linear elastic uniform tensile bar", {"f":(F,"tensile force"),"l":(L,"original length"),"y":(PRESS,"young's modulus|elastic modulus"),"a":(AREA,"cross sectional area|cross-sectional area")},
     rule("elastic_extension",(),{"f":F,"l":L,"y":PRESS,"a":AREA},("dl",L0,"extension","f*l/(y*a)",lambda d:d["f"]*d["l"]/(d["y"]*d["a"])))),
    ("discharging ideal RC circuit", {"u0":(VOLT,"initial voltage"),"t":(T0,"elapsed time"),"r":(RES,"resistance"),"c":(CAP,"capacitance")},
     rule("rc_decay",(),{"u0":VOLT,"t":T0,"r":RES,"c":CAP},("u",VOLT,"capacitor voltage","u0*math.exp(-t/(r*c))",lambda d:d["u0"]*math.exp(-d["t"]/(d["r"]*d["c"]))))),
    ("initially uncharged ideal RC circuit", {"u0":(VOLT,"supply voltage"),"t":(T0,"elapsed time"),"r":(RES,"resistance"),"c":(CAP,"capacitance")},
     rule("rc_charge",(),{"u0":VOLT,"t":T0,"r":RES,"c":CAP},("u",VOLT,"capacitor voltage","u0*(-math.expm1(-t/(r*c)))",lambda d:d["u0"]*(-math.expm1(-d["t"]/(d["r"]*d["c"])))))),
    ("nonrelativistic charge moving perpendicular to a uniform magnetic field", {"q":(CHRP,"charge magnitude"),"v":(V,"speed"),"b":(BF,"magnetic flux density")},
     rule("magnetic_force",(),{"q":CHRP,"v":V,"b":BF},("f",F,"magnetic force magnitude","check(classical(v),q*v*b)",lambda d:check(classical(d["v"]),d["q"]*d["v"]*d["b"])))),
    ("nonrelativistic charge moving perpendicular to a uniform magnetic field", {"m":(M,"mass"),"q":(CHRP,"charge magnitude"),"v":(V,"speed"),"b":(BF,"magnetic flux density")},
     rule("magnetic_radius",(),{"m":M,"q":CHRP,"v":V,"b":BF},("r",L,"orbital radius","check(classical(v),m*v/(q*b))",lambda d:check(classical(d["v"]),d["m"]*d["v"]/(d["q"]*d["b"]))))),
    ("straight conductor moving perpendicular to its length and a uniform magnetic field with field perpendicular to conductor", {"b":(BF,"magnetic flux density"),"l":(L,"conductor length"),"v":(V,"speed")},
     rule("motional_emf",(),{"b":BF,"l":L,"v":V},("u",VOLT,"induced emf magnitude","b*l*v",lambda d:d["b"]*d["l"]*d["v"]))),
    ("sinusoidal voltage", {"u0":(VOLT,"peak voltage")},
     rule("rms_voltage",(),{"u0":VOLT},("u",VOLT,"rms voltage","u0/math.sqrt(2)",lambda d:d["u0"]/math.sqrt(2)))),
    ("sinusoidal current", {"i0":(CUR,"peak current")},
     rule("rms_current",(),{"i0":CUR},("i",CUR,"rms current","i0/math.sqrt(2)",lambda d:d["i0"]/math.sqrt(2)))),
    ("ideal purely resistive AC load", {"u":(VOLT,"rms voltage"),"i":(CUR,"rms current")},
     rule("resistive_power",(),{"u":VOLT,"i":CUR},("p",W,"average power","u*i",lambda d:d["u"]*d["i"]))),
    ("ideal series RLC circuit", {"r":(RES,"resistance"),"xl":(RES,"inductive reactance"),"xc":(RES,"capacitive reactance")},
     rule("series_rlc",(),{"r":RES,"xl":RES,"xc":RES},("z",RES,"impedance magnitude","math.hypot(r,xl-xc)",lambda d:math.hypot(d["r"],d["xl"]-d["xc"])))),
    ("lossless isotropic point source", {"p":(W,"radiated power"),"r":(L,"distance")},
     rule("isotropic_intensity",(),{"p":W,"r":L},("i",INTENSITY,"intensity","p/(4*math.pi*r*r)",lambda d:d["p"]/(4*math.pi*d["r"]*d["r"])))),
    ("ideal blackbody radiating into a negligible-temperature environment", {"a":(AREA,"surface area"),"t":(TEMP,"absolute temperature")},
     rule("blackbody_power",(),{"a":AREA,"t":TEMP},("p",W,"radiated power","SIGMA*a*t**4",lambda d:SIGMA*d["a"]*d["t"]**4))),
    ("ideal gas", {"p":(PRESS,"pressure"),"m":(MM,"molar mass"),"t":(TEMP,"absolute temperature")},
     rule("gas_density",(),{"p":PRESS,"m":MM,"t":TEMP},("rho",DENS,"mass density","p*m/(RG*t)",lambda d:d["p"]*d["m"]/(RG*d["t"])))),
    ("fixed amount of ideal gas at constant pressure", {"v1":(VOL,"initial volume"),"t1":(TEMP,"initial absolute temperature"),"t2":(TEMP,"final absolute temperature")},
     rule("gas_isobaric",(),{"v1":VOL,"t1":TEMP,"t2":TEMP},("v2",VOL,"final volume","v1*t2/t1",lambda d:d["v1"]*d["t2"]/d["t1"]))),
    ("fixed amount of ideal gas at constant volume", {"p1":(PRESS,"initial pressure"),"t1":(TEMP,"initial absolute temperature"),"t2":(TEMP,"final absolute temperature")},
     rule("gas_isochoric",(),{"p1":PRESS,"t1":TEMP,"t2":TEMP},("p2",PRESS,"final pressure","p1*t2/t1",lambda d:d["p1"]*d["t2"]/d["t1"]))),
    ("fixed amount of ideal gas at constant temperature", {"p1":(PRESS,"initial pressure"),"v1":(VOL,"initial volume"),"v2":(VOL,"final volume")},
     rule("gas_isothermal",(),{"p1":PRESS,"v1":VOL,"v2":VOL},("p2",PRESS,"final pressure","p1*v1/v2",lambda d:d["p1"]*d["v1"]/d["v2"]))),
    ("reversible isothermal ideal gas expansion or compression", {"n":(MOL,"amount"),"t":(TEMP,"absolute temperature"),"v1":(VOL,"initial volume"),"v2":(VOL,"final volume")},
     rule("gas_isothermal_work",(),{"n":MOL,"t":TEMP,"v1":VOL,"v2":VOL},("w",ENERGY,"work done by the gas","n*RG*t*math.log(v2/v1)",lambda d:d["n"]*RG*d["t"]*math.log(d["v2"]/d["v1"])))),
    ("ideal gas mixture", {"x":(Q,"component mole fraction"),"p0":(PRESS,"total pressure")},
     rule("partial_pressure",(),{"x":Q,"p0":PRESS},("p",PRESS,"component partial pressure","x*p0",lambda d:d["x"]*d["p0"]))),
    ("constant-temperature reaction with specified molar state changes", {"h":(MOLEN,"molar enthalpy change"),"t":(TEMP,"absolute temperature"),"s":(MOLENT,"molar entropy change")},
     rule("gibbs",(),{"h":MOLEN,"t":TEMP,"s":MOLENT},("g",MOLEN,"molar gibbs energy change","h-t*s",lambda d:d["h"]-d["t"]*d["s"]))),
    ("reaction at standard equilibrium", {"g":(MOLEN,"standard molar gibbs energy change"),"t":(TEMP,"absolute temperature")},
     rule("equilibrium_k",(),{"g":MOLEN,"t":TEMP},("k",P,"dimensionless equilibrium constant","math.exp(-g/(RG*t))",lambda d:math.exp(-d["g"]/(RG*d["t"]))))),
    ("ideal first-order decay", {"n0":(MOL,"initial amount"),"k":(FREQ,"rate constant"),"t":(T0,"elapsed time")},
     rule("decay",(),{"n0":MOL,"k":FREQ,"t":T0},("n",MOL0,"remaining amount","n0*math.exp(-k*t)",lambda d:d["n0"]*math.exp(-d["k"]*d["t"])))),
    ("dilution with conserved dissolved solute", {"c1":(CONC0,"initial concentration"),"v1":(VOL,"initial volume"),"v2":(VOL,"final volume")},
     rule("dilution",(),{"c1":CONC0,"v1":VOL,"v2":VOL},("c2",CONC0,"final concentration","c1*v1/v2",lambda d:d["c1"]*d["v1"]/d["v2"]))),
    ("single-phase substance with constant specific heat", {"m":(M,"mass"),"c":(HC,"specific heat capacity"),"dt":(DT,"temperature change")},
     rule("heat",(),{"m":M,"c":HC,"dt":DT},("q",ENERGY,"heat absorbed","m*c*dt",lambda d:d["m"]*d["c"]*d["dt"]))),
    ("abstract two-allele population in Hardy-Weinberg equilibrium", {"p":(Q,"first allele frequency")},
     rule("hw_heterozygote",(),{"p":Q},("h",Q,"heterozygote frequency","2*p*(1-p)",lambda d:2*d["p"]*(1-d["p"])))),
    ("abstract two-allele population in Hardy-Weinberg equilibrium", {"p":(Q,"first allele frequency")},
     rule("hw_recessive",(),{"p":Q},("h",Q,"second-allele homozygote frequency","(1-p)**2",lambda d:(1-d["p"])**2))),
    ("two independent events", {"p1":(Q,"first event probability"),"p2":(Q,"second event probability")},
     rule("independent_joint",(),{"p1":Q,"p2":Q},("p",Q,"joint probability","p1*p2",lambda d:d["p1"]*d["p2"]))),
    ("two independent events", {"p1":(Q,"first event probability"),"p2":(Q,"second event probability")},
     rule("independent_union",(),{"p1":Q,"p2":Q},("p",Q,"probability of at least one event","p1+p2-p1*p2",lambda d:d["p1"]+d["p2"]-d["p1"]*d["p2"]))),
    ("binomial distribution", {"n":(CNT,"number of trials"),"p":(Q,"success probability")},
     rule("binomial_mean",(),{"n":CNT,"p":Q},("m",NN,"expected number of successes","n*p",lambda d:d["n"]*d["p"]))),
    ("binomial distribution", {"n":(CNT,"number of trials"),"p":(Q,"success probability")},
     rule("binomial_variance",(),{"n":CNT,"p":Q},("v",NN,"variance","n*p*(1-p)",lambda d:d["n"]*d["p"]*(1-d["p"])))),
    ("abstract population following continuous logistic growth", {"k":(P,"carrying capacity"),"n0":(P,"initial population size"),"r":(FREQ,"intrinsic growth rate"),"t":(T0,"elapsed time")},
     rule("logistic",(),{"k":P,"n0":P,"r":FREQ,"t":T0},("n",NN,"expected population size","k/(1+(k/n0-1)*math.exp(-r*t))",lambda d:d["k"]/(1+(d["k"]/d["n0"]-1)*math.exp(-d["r"]*d["t"]))))),
    ("closed abstract population over a fixed interval", {"n":(CNT,"initial population size"),"b":(CNT,"birth count"),"d":(CNT,"death count")},
     rule("population_balance",(),{"n":CNT,"b":CNT,"d":CNT},("n",CNT,"final population size","check(n+b>=d,n+b-d)",lambda d:check(d["n"]+d["b"]>=d["d"],d["n"]+d["b"]-d["d"])))),
    ("abstract binary classifier", {"s":(Q,"sensitivity"),"c":(Q,"specificity"),"p":(Q,"positive class prevalence")},
     rule("classifier_accuracy",(),{"s":Q,"c":Q,"p":Q},("a",Q,"accuracy","s*p+c*(1-p)",lambda d:d["s"]*d["p"]+d["c"]*(1-d["p"])))),
    ("abstract binary classifier", {"s":(Q,"sensitivity"),"c":(Q,"specificity"),"p":(Q,"positive class prevalence")},
     rule("classifier_negative",(),{"s":Q,"c":Q,"p":Q},("v",Q,"negative predictive value","c*(1-p)/(c*(1-p)+(1-s)*p)",lambda d:d["c"]*(1-d["p"])/(d["c"]*(1-d["p"])+(1-d["s"])*d["p"])))),
)

def _roles(body, domain, fields):
    match=re.fullmatch(r"(?:a |an |the )?"+re.escape(domain)+r"\s+(?:has|with|is characterized by)\s+(.+)",body,re.I)
    if not match:
        return None
    values={}; trace=[]
    for part in re.split(r"\s*(?:[,;]|\band\b|\bwith\b)\s*",match[1]):
        found=[]
        for key,(role,aliases) in fields.items():
            for alias in aliases.split("|"):
                item=re.fullmatch(r"(?:the )?"+re.escape(alias)+r"\s*(?:=|:|\bis\b|\bof\b|\s)\s*(.+)",part,re.I)
                if item:
                    obs=_observed(item[1].strip(),role)
                    if obs is not None:
                        found.append((key,obs,role))
        if len(found)!=1:
            return None
        key,(raw,value),role=found[0]
        if key in values or not math.isfinite(value) or abs(value)>=1e90:
            return None
        if role.domain=="count" and value>2**53-1:
            return None
        values[key]=value
        trace.append((key,raw,value,role.si))
    return (values,tuple(sorted(trace))) if set(values)==set(fields) else None

def find_scientific_natural_r32(question, choices):
    if not isinstance(question,str) or not 12<=len(question)<=3200:
        return ()
    q=" ".join(question.replace("−","-").split()).rstrip(" .?!")
    interpretations=[]
    for body,goal in _views(q):
        for domain,fields,model in MODELS:
            target=_target(goal,model)
            if target is None:
                continue
            observed=_roles(body,domain,fields)
            if observed is not None:
                interpretations.append((model,target,observed))
    if len(interpretations)!=1:
        return ()
    model,(key,display),(values,witness)=interpretations[0]
    role,law,operation=model.outputs[key]
    try:
        result=float(operation(values))
        if not math.isfinite(result) or not admissible(result,role.domain):
            return ()
        choice=_choice(choices,result,role,display)
    except (ArithmeticError,ValueError,TypeError):
        return ()
    if choice is None:
        return ()
    trace=("complete typed scientific role composition",
           *(f"observed {k}={raw} = {v:.17g} {u}" for k,raw,v,u in witness),
           f"law={law}",f"derived {key}={result:.17g} {role.si}")
    return ((choice,f"natural_r32:{model.name}:{key}",result,role.si,trace),)
