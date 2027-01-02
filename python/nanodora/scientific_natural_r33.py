# SPDX-License-Identifier: Apache-2.0
"""独立教科書の物理・化学・抽象生物計算を型付き観測から構成する。
No candidate-based parameter selection. Domain restrictions, units and
full role coverage are mandatory. Reuse the existing role and choice contract.
"""
import math
import re
from .scientific_natural_r30 import (
    r, rule, check, classical, _views, _target, _choice, admissible,
    N,P,NN,Q,CNT,M,M0,L,L0,AREA,VOL,V,V0,A,F,T,T0,TEMP,DT,ENERGY,ENP,
    W,FREQ,PRESS,DENS,SPR,VOLT,RES,CUR,CAP,CHRP,MOL,MOL0,MM,CONC,CONC0,
    MOLEN,MOLENT,HC,HEAT,MOM,C,H,RG,SIGMA,KB,
)
from .scientific_natural_r32 import _roles

INERTIA=r((1,2,0,0,0,0),"kg m^2","positive")
OMEGA=r((0,0,-1,0,0,0),"rad/s","positive")
IND=r((1,2,-2,0,0,-2),"H","positive")
DIFF=r((0,2,-1,0,0,0),"m^2/s","positive")
ENTROPY=r((1,2,-2,-1,0,0),"J/K")
FLOW=r((0,3,-1,0,0,0),"m^3/s","positive")
RATE=r((0,-3,-1,0,1,0),"mol/m^3/s","positive")

def model(domain,name,fields,*outputs):
    return domain,fields,rule(name,(),{k:v[0] for k,v in fields.items()},*outputs)

def temperature_pair(d):
    return check(d["h"]>d["c"],d["h"]-d["c"])

def velocity(d):
    return check(classical(d["v"]),d["v"])

def fraction(a,b):
    return check(0<=a<=b and b>0,a/b)

MODELS=(
model("ideal undamped harmonic oscillator","spring_oscillator",{"m":(M,"mass"),"k":(SPR,"spring constant|force constant")},
    ("t",T,"period|oscillation period","2*pi*sqrt(m/k)",lambda d:2*math.pi*math.sqrt(d["m"]/d["k"])),
    ("f",FREQ,"frequency|oscillation frequency","sqrt(k/m)/(2*pi)",lambda d:math.sqrt(d["k"]/d["m"])/(2*math.pi))),
model("ideal undamped harmonic oscillator","spring_energy",{"k":(SPR,"spring constant|force constant"),"a":(L0,"amplitude")},
    ("e",ENERGY,"total mechanical energy|oscillation energy","k*a^2/2",lambda d:d["k"]*d["a"]**2/2)),
model("small angle ideal pendulum","pendulum",{"l":(L,"pendulum length|length"),"g":(A,"gravitational acceleration")},
    ("t",T,"period|oscillation period","2*pi*sqrt(l/g)",lambda d:2*math.pi*math.sqrt(d["l"]/d["g"]))),
model("body in uniform circular motion","circular_motion",{"r":(L,"radius"),"v":(V,"speed")},
    ("a",A,"centripetal acceleration","v^2/r",lambda d:velocity(d)**2/d["r"]),
    ("t",T,"period|orbital period","2*pi*r/v",lambda d:2*math.pi*d["r"]/velocity(d))),
model("rigid body rotating about a fixed axis","rotation",{"i":(INERTIA,"moment of inertia"),"w":(OMEGA,"angular speed|angular velocity magnitude")},
    ("e",ENERGY,"rotational kinetic energy","I*omega^2/2",lambda d:d["i"]*d["w"]**2/2)),
model("reversible carnot heat engine","carnot",{"h":(TEMP,"hot reservoir temperature"),"c":(TEMP,"cold reservoir temperature")},
    ("e",Q,"thermal efficiency|efficiency","(Th-Tc)/Th",lambda d:temperature_pair(d)/d["h"])),
model("reversible carnot refrigerator","refrigerator",{"h":(TEMP,"hot reservoir temperature"),"c":(TEMP,"cold reservoir temperature")},
    ("c",P,"coefficient of performance","Tc/(Th-Tc)",lambda d:d["c"]/temperature_pair(d))),
model("reversible carnot heat pump","heat_pump",{"h":(TEMP,"hot reservoir temperature"),"c":(TEMP,"cold reservoir temperature")},
    ("c",P,"coefficient of performance","Th/(Th-Tc)",lambda d:d["h"]/temperature_pair(d))),
model("cyclic heat engine with no other energy exchanges","heat_engine",{"i":(ENP,"heat input"),"o":(ENP,"heat rejected|heat output")},
    ("w",ENERGY,"net work output|work output","Qin-Qout",lambda d:check(d["i"]>=d["o"],d["i"]-d["o"])),
    ("e",Q,"thermal efficiency|efficiency","1-Qout/Qin",lambda d:1-fraction(d["o"],d["i"]))),
model("monochromatic photon in vacuum","photon_frequency",{"f":(FREQ,"frequency")},
    ("e",ENP,"photon energy|energy","h*f",lambda d:H*d["f"]),
    ("l",L,"wavelength","c/f",lambda d:C/d["f"])),
model("monochromatic photon in vacuum","photon_wavelength",{"l":(L,"wavelength")},
    ("e",ENP,"photon energy|energy","h*c/lambda",lambda d:H*C/d["l"]),
    ("p",MOM,"photon momentum|momentum magnitude","h/lambda",lambda d:H/d["l"])),
model("ideal linear capacitor","capacitor_energy",{"c":(CAP,"capacitance"),"u":(VOLT,"voltage|potential difference")},
    ("e",ENERGY,"stored electrical energy|stored energy","C*V^2/2",lambda d:d["c"]*d["u"]**2/2),
    ("q",CHRP,"charge magnitude","C*V",lambda d:d["c"]*d["u"])),
model("ideal lossless lc circuit","lc_frequency",{"l":(IND,"inductance"),"c":(CAP,"capacitance")},
    ("f",FREQ,"resonant frequency|oscillation frequency","1/(2*pi*sqrt(L*C))",lambda d:1/(2*math.pi*math.sqrt(d["l"]*d["c"])))),
model("two ideal resistors connected in parallel","parallel",{"a":(RES,"first resistance"),"b":(RES,"second resistance")},
    ("r",RES,"equivalent resistance|total resistance","R1*R2/(R1+R2)",lambda d:d["a"]*d["b"]/(d["a"]+d["b"]))),
model("two ideal capacitors connected in series","series_capacitors",{"a":(CAP,"first capacitance"),"b":(CAP,"second capacitance")},
    ("c",CAP,"equivalent capacitance|total capacitance","C1*C2/(C1+C2)",lambda d:d["a"]*d["b"]/(d["a"]+d["b"]))),
model("steady laminar incompressible flow in a cylindrical pipe","volume_flow",{"a":(AREA,"cross sectional area|cross-sectional area"),"v":(V,"mean flow speed|mean velocity magnitude")},
    ("q",FLOW,"volumetric flow rate|volume flow rate","A*v",lambda d:d["a"]*d["v"])),
model("ideal dilute solution of a nonelectrolyte","osmosis",{"c":(CONC,"solute molar concentration|solute concentration"),"t":(TEMP,"absolute temperature|temperature")},
    ("p",PRESS,"osmotic pressure","c*R*T",lambda d:d["c"]*RG*d["t"])),
model("ideal gas with fixed amount and absolute temperature","ideal_gas_p",{"n":(MOL,"amount of gas|amount"),"t":(TEMP,"absolute temperature|temperature"),"v":(VOL,"volume")},
    ("p",PRESS,"pressure","n*R*T/V",lambda d:d["n"]*RG*d["t"]/d["v"])),
model("ideal gas at a fixed absolute temperature","ideal_gas_n",{"p":(PRESS,"pressure"),"t":(TEMP,"absolute temperature|temperature"),"v":(VOL,"volume")},
    ("n",MOL,"amount of gas|amount","P*V/(R*T)",lambda d:d["p"]*d["v"]/(RG*d["t"]))),
model("reversible isothermal process","entropy_heat",{"q":(ENERGY,"heat absorbed"),"t":(TEMP,"absolute temperature|temperature")},
    ("s",ENTROPY,"entropy change","Qrev/T",lambda d:d["q"]/d["t"])),
model("ideal dilute monoprotic strong acid with negligible water autoionization","strong_acid_ph",{"c":(CONC,"acid molar concentration|acid concentration")},
    ("p",N,"ph","-log10(c/1000)",lambda d:check(0.01<=d["c"]<=100,-math.log10(d["c"]/1000)))),
model("single-step first-order process","half_life",{"k":(FREQ,"rate constant")},
    ("t",T,"half-life|half life","ln(2)/k",lambda d:math.log(2)/d["k"])),
model("single-step first-order process","decay_constant",{"t":(T,"half-life|half life")},
    ("k",FREQ,"rate constant|decay constant","ln(2)/t",lambda d:math.log(2)/d["t"])),
model("idealized michaelis menten saturation model","saturation",{"m":(RATE,"maximum rate"),"s":(CONC0,"substrate concentration"),"k":(CONC,"michaelis constant")},
    ("v",RATE,"initial rate|reaction rate","Vmax*S/(Km+S)",lambda d:check(d["s"]>0,d["m"]*d["s"]/(d["k"]+d["s"])))),
model("abstract closed population with no migration","population_growth",{"n":(CNT,"initial population size"),"b":(CNT,"births|birth count"),"d":(CNT,"deaths|death count")},
    ("n",CNT,"final population size","N+B-D",lambda d:check(d["n"]+d["b"]>=d["d"],d["n"]+d["b"]-d["d"]))),
model("abstract binary classification contingency table","sensitivity",{"a":(CNT,"true positives"),"b":(CNT,"false negatives")},
    ("s",Q,"sensitivity|true positive rate|recall","TP/(TP+FN)",lambda d:fraction(d["a"],d["a"]+d["b"]))),
model("abstract binary classification contingency table","specificity",{"a":(CNT,"true negatives"),"b":(CNT,"false positives")},
    ("s",Q,"specificity|true negative rate","TN/(TN+FP)",lambda d:fraction(d["a"],d["a"]+d["b"]))),
model("abstract binary classification contingency table","precision",{"a":(CNT,"true positives"),"b":(CNT,"false positives")},
    ("p",Q,"precision|positive predictive value","TP/(TP+FP)",lambda d:fraction(d["a"],d["a"]+d["b"]))),
model("abstract binary classification contingency table","accuracy",{"a":(CNT,"true positives"),"b":(CNT,"true negatives"),"c":(CNT,"false positives"),"d":(CNT,"false negatives")},
    ("a",Q,"accuracy","(TP+TN)/(TP+TN+FP+FN)",lambda d:fraction(d["a"]+d["b"],sum(d.values())))),
model("abstract two-event probability space","conditional_probability",{"j":(Q,"joint probability"),"b":(Q,"conditioning event probability")},
    ("p",Q,"conditional probability","P(A and B)/P(B)",lambda d:fraction(d["j"],d["b"]))),
model("abstract two mutually exclusive events","disjoint_union",{"a":(Q,"first event probability"),"b":(Q,"second event probability")},
    ("p",Q,"union probability|probability of either event","P(A)+P(B)",lambda d:check(d["a"]+d["b"]<=1,d["a"]+d["b"]))),
model("unbiased independent bernoulli trials","all_success",{"n":(CNT,"number of trials")},
    ("p",Q,"probability of all successes","2^(-n)",lambda d:check(d["n"]<=1023,2**(-d["n"])))),
)

def _body_views(body,domain):
    # The extra grammar permits separate, fully named observation clauses.
    # It never extracts a number while discarding surrounding conditions.
    yield body
    m=re.fullmatch(r"(?:a |an |the )?"+re.escape(domain)+r"[.;:]\s+(.+)",body,re.I)
    if m:
        rest=re.sub(r"\.\s+(?=[A-Za-z])","; ",m[1])
        yield domain+" has "+rest

def find_scientific_natural_r33(question,choices):
    if not isinstance(question,str) or not 12<=len(question)<=3200:
        return ()
    q=" ".join(question.replace("−","-").split()).rstrip(" .?!")
    hits={}
    for body,goal in _views(q):
        for domain,fields,m in MODELS:
            target=_target(goal,m)
            if target is None:
                continue
            for b in _body_views(body,domain):
                values=_roles(b,domain,fields)
                if values is None:
                    continue
                d,witness=values
                hits[(m.name,target[0],repr(target[1]),tuple(sorted(d.items())))]=(m,target,d,witness)
    if len(hits)!=1:
        return ()
    m,(key,display),d,witness=next(iter(hits.values()))
    role,law,operation=m.outputs[key]
    try:
        value=float(operation(d))
        if not math.isfinite(value) or (role.domain!="any" and not admissible(value,role.domain)):
            return ()
        i=_choice(choices,value,role,display)
    except (ArithmeticError,ValueError,TypeError):
        return ()
    if i is None:
        return ()
    trace=("complete named domain and typed observations",
           *(f"observed {k}={raw} = {v:.17g} {u}" for k,raw,v,u in witness),
           "law="+law,f"derived {key}={value:.17g} {role.si}")
    return ((i,"natural_r33:"+m.name+":"+key,value,role.si,trace),)
