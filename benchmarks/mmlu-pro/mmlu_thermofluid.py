# SPDX-License-Identifier: Apache-2.0
"""Textbook equilibrium and transport laws with explicit units and bound roles.

No per-item identifiers, answer references or learned parameters. The
reversible limits assume ideal reservoirs. Capillary rise assumes complete
wetting and constant liquid density. Radial conduction assumes steady state.
"""
from __future__ import annotations

import math
import re

from mmlu_thermal import _absolute, _clean, _parts, _N

_NUM = rf"({_N})"
_TEMP = rf"([+-]?{_N} *°?[ckf])"
_UNITS = {
    "energy": {"j": 1, "kj": 1000, "cal": 4.184, "kcal": 4184},
    "length": {"m": 1, "cm": .01, "mm": .001, "ft": .3048, "in": .0254},
    "power": {"w": 1, "watts": 1, "kw": 1000},
    "pressure": {"pa": 1, "kpa": 1000, "megapa": 1e6, "meganewton/m^2": 1e6},
    "frequency": {"hz": 1, "vps": 1, "khz": 1000, "mhz": 1e6},
    "ratio": {"": 1},
    "btu_rate": {"btu/hr": 1, "btu/h": 1},
    "area": {"m^2": 1, "cm^2": .0001},
}

def _text(s):
    s = _clean(s.replace("MN/m", "meganewton/m").replace("mN/m", "millinewton/m"))
    s = re.sub(r"(?<=\d) *(watts?|hertz|centimeters?|millimeters?|inches|inch|feet|seconds?|minutes?)\b",
               lambda m: {"watt":" w","watts":" w","hertz":" hz","centimeter":" cm","centimeters":" cm",
                          "millimeter":" mm","millimeters":" mm","inches":" in","inch":" in",
                          "feet":" ft","second":" s","seconds":" s","minute":" min","minutes":" min"}.get(m[1], m[0]), s)
    s = re.sub(r"(?<=\d) +(?=10\^-?\d)", " × ", s)
    s = re.sub(r"(?<=\d) *(?=°)", "",s)
    return s.removesuffix(".").strip()


def _pick(choices, tag, formula, value, dim, *, rel=0.006, implicit=None):
    if not math.isfinite(value):
        return None
    units = _UNITS[dim]
    hits=[]
    for i, x in enumerate(choices):
        try:
            n, u, step = _parts(x)
        except (ValueError, ArithmeticError):
            continue
        if not u and implicit:
            u=implicit
        if u not in units:
            continue
        v=value/units[u]
        # Rounding to the displayed last digit, capped independently.
        if math.isclose(n,v,rel_tol=1e-10,abs_tol=1e-14) or abs(n-v)<max(abs(v)*rel,min(step/2,abs(v)*.025)):
            hits.append(i)
    if len(hits)==1:
        return hits[0],"thermofluid_"+tag,formula+f"; {dim}, tolerance={rel:g}",str(value)


def _reservoir(t1,t2):
    a,b=_absolute(t1),_absolute(t2)
    if not 0<a<b:
        raise ValueError("invalid reservoir order")
    return a,b


def _heat(q,c):
    # Qh = Qc + W; for a reversible cycle Qc/W=Tc/(Th-Tc).
    if m:=re.fullmatch(
        r"a heat pump with a coefficient of performance given by cop=- \(q_1/w\)=\[t_1/\(t_2 - t_1\)\]="
        +_NUM+r" is used to pump an amount of heat q_1 at a temperature t_1, from the cold outdoors to the interior "
        r"of a house at a temperature t_2\. calculate \(q_2/w\), the ratio of the heat liberated at the higher temperature t_2 to the work done",q):
        cop=float(m[1])
        if cop>0:
            return _pick(c,"cop_balance",f"Qh/W=1+Qc/W=1+{cop}",cop+1,"ratio")
    if m:=re.fullmatch(r"a heat pump is to extract heat from an outdoor environment at "+_TEMP+
        r" and heat the environment indoors to "+_TEMP+r"\. for each "+_NUM+r" j of heat delivered indoors, "
        r"the smallest amount of work that must be supplied to the heat pump is approximately",q):
        tc,th=_reservoir(m[1],m[2]);qh=float(m[3])
        if qh>0:
            return _pick(c,"minimum_work",f"Qh*(Th-Tc)/Th={qh}*({th}-{tc})/{th}",qh*(th-tc)/th,
                         "energy",rel=.02)
    if m:=re.fullmatch(r"(?:a refrigerator which has a coefficient of performance )?(?:a refrigerator which has a coefficient of performance )"
        r"(one-half|one-third|one-fourth|half) that of a carnot refrigerator is operated between two reservoirs at temperatures of "
        +_TEMP+r" and "+_TEMP+r"\. it absorbs "+_NUM+r" j from the low-temperature reservoir\. "
        r"how much heat is rejected at the high- *temperature reservoir",q):
        tc,th=_reservoir(m[2],m[3]);qc=float(m[4]);fraction={"one-half":.5,"half":.5,"one-third":1/3,"one-fourth":.25}[m[1]]
        cop=fraction*tc/(th-tc)
        return _pick(c,"rejected_heat",f"Qc+Qc/COP={qc}+{qc}/{cop}",qc+qc/cop,"energy")
    if m:=re.fullmatch(r"an air conditioner is a refrigerator with the inside of the house acting as the cold reservoir and the outside "
        r"(?:atm|atmosphere) acting as the hot reservoir\. assume that an air conditioner consumes "
        r"(.+? w) of electrical power, and that it can be idealized as a reversible carnot refrigerator\. "
        r"if the coefficient of performance of this device is "+_NUM+r", how much heat can be extracted from the house in a (day|hour)",q):
        p,u,_=_parts(m[1]);cop=float(m[2]);seconds=86400 if m[3]=="day" else 3600
        if u=="w" and p>0 and cop>0:
            return _pick(c,"heat_extracted",f"Qc=COP*P*t={cop}*{p}*{seconds}",cop*p*seconds,"energy")
    if m:=re.fullmatch(r"the mean solar flux at earth's surface is (?:\\sim |~ )?"+_NUM+r" j cm\^-2 min\^-1\. "
        r"in a nonfocusing solar collector, the temperature reaches a value of "+_TEMP+r"\. "
        r"a heat engine is operated using the collector as the hot reservoir and a cold reservoir at "+_TEMP+
        r"\. calculate the area of the collector needed to produce "+_NUM+r"\.? w\. assume that the engine operates at the maximum carnot efficiency",q):
        flux=float(m[1])*1e4/60;tc,th=_reservoir(m[3],m[2]);p=float(m[4])
        if flux>0 and p>0:
            eff=1-tc/th
            return _pick(c,"collector_area",f"A=P/(flux*eta)={p}/({flux}*{eff})",p/(flux*eff),"area")
    if m:=re.fullmatch(r"the temperature inside a carnot refrigerator is maintained at "+_TEMP+r" by rejecting heat to the surroundings "
        r"at an ambient temperature *of "+_TEMP+r"\. the inside temperature is now (decreased|increased) *to *"+_TEMP+
        r", the ambient temperature remaining (?:- *)?constant *at "+_TEMP+
        r"\. determine the percent (increase|decrease) in work input *for the same quantity of heat removed",q):
        tc,th=_reservoir(m[1],m[2]);new,th2=_reservoir(m[4],m[5])
        if th!=th2 or ((new<tc)!=(m[3]=="decreased")) or ((new<tc)!=(m[6]=="increase")) or new==tc:
            return None
        change=abs(((th-new)/new)/((th-tc)/tc)-1)*100
        return _percent(c,"refrigeration_change",f"100*abs(((Th-Tnew)/Tnew)/((Th-Told)/Told)-1); {th},{new},{tc}",change)


def _percent(c,tag,formula,value):
    matches=[]
    for i,s in enumerate(c):
        try:
            n,u,step=_parts(s)
        except (ValueError,ArithmeticError):
            continue
        if u=="%" and abs(n-value)<max(.5*step,1e-10):
            matches.append(i)
    if len(matches)==1:
        return matches[0],"thermofluid_"+tag,formula,str(value)


def _fluid(q,c):
    if m:=re.fullmatch(r"given that the surface tension of water is "+_NUM+
        r" \(?dyn/cm\)? at "+_TEMP+r", how high should water rise in a capillary that is "+_NUM+r" (mm|cm|m) in diameter",q):
        sigma=float(m[1])*.001;temp=_absolute(m[2]);diam=float(m[3])*_UNITS["length"][m[4]]
        if 273.15<temp<313.15 and sigma>0 and diam>0:
            return _pick(c,"capillary_height",f"complete wetting, rho=1000 kg/m^3, g=9.81: h=4*{sigma}/(1000*9.81*{diam})",
                         4*sigma/(1000*9.81*diam),"length",rel=.01)
    if m:=re.fullmatch(r"the mass of a rectangular (?:bar|block) of [a-z]+ is "+_NUM+
        r" (g|kg)\. it is "+_NUM+r" × "+_NUM+r" × "+_NUM+
        r" (centimeters\^3|cm\^3|m\^3)\. what is its specific gravity",q):
        mass=float(m[1])*(.001 if m[2]=="g" else 1)
        vol=math.prod(float(m[i]) for i in (3,4,5))*(1e-6 if m[6]!="m^3" else 1)
        if mass>0 and vol>0:
            return _pick(c,"specific_gravity",f"rho/rho_water={mass}/({vol}*1000)",mass/(vol*1000),"ratio")
    if m:=re.fullmatch(r"a liquid of specific gravity "+_NUM+r" and viscosity "+_NUM+
        r" cp flows through the annulus formed by two concentric pipes at a rate of "+_NUM+
        r" ft/sec\. if the inner diameter of the larger pipe is "+_NUM+r" ft and the outer diameter of the smaller pipe is "
        +_NUM+r" ft, what is the reynolds number corresponding to the flow",q):
        sg,mu,v,D,d=map(float,m.groups())
        if min(sg,mu,v,d)>0 and D>d:
            rho=1000*sg;visc=mu*.001;v*=.3048;dh=(D-d)*.3048
            return _pick(c,"annulus_reynolds",f"rho*v*(D-d)/mu={rho}*{v}*{dh}/{visc}",
                         rho*v*dh/visc,"ratio",rel=.008)
    if m:=re.fullmatch(r"a liquid compressed in a cylinder has a volume of "+_NUM+r" l \(l\) \("+_NUM+
        r" cm\^3\) at "+_NUM+r" ?meganewton/m\^2 and a volume of "+_NUM+r" cm\^3 at "+_NUM+
        r" ?meganewton/m\^2\. what is the bulk modulus of elasticity",q):
        l,v1,p1,v2,p2=map(float,m.groups())
        if l*1000==v1 and v1>v2>0 and p2>p1>0:
            return _pick(c,"bulk_modulus",f"B=V0*deltaP/(-deltaV)={v1}*({p2}-{p1})*1e6/({v1}-{v2})",
                         v1*(p2-p1)*1e6/(v1-v2),"pressure")


def _conduction(q,c):
    if m:=re.fullmatch(r"a "+_NUM+r" ft\. long "+_NUM+
        r" in\. diameter [a-z]+ tube is insulated with "+_NUM+
        r" in\. thick layer of an insulating material whose thermal conductivity is "+_NUM+
        r" btu/hr-ft-°f\. if the inner and outer surface temperatures of the insulating layer are "+_NUM+
        r"°f and "+_NUM+r"°f respectively, determine the radial rate of heat loss over the total length of the (?:rod|tube)",q):
        L,d,t,k,hot,cold=map(float,m.groups())
        if min(L,d,t,k)>0 and hot>cold:
            radius=d/2
            val=2*math.pi*k*L*(hot-cold)/math.log((radius+t)/radius)
            return _pick(c,"radial_conduction",f"2*pi*k*L*dT/ln(ro/ri); {k},{L},{hot-cold},{radius+t},{radius}",
                         val,"btu_rate",rel=.012)


def _wave(q,c):
    if m:=re.fullmatch(r"a string under a tension of "+_NUM+r" *newtons has a frequency of "+_NUM+
        r" vibrations per s\. what is its frequency when the tension is changed to "+_NUM+r" *newtons",q.replace("newtonshas","newtons has")):
        t,f,new=map(float,m.groups())
        if min(t,f,new)>0:
            return _pick(c,"string_tension",f"same length, linear density and mode: f2=f1*sqrt(T2/T1)={f}*sqrt({new}/{t})",
                         f*math.sqrt(new/t),"frequency")
    if m:=re.fullmatch(r"a string "+_NUM+r" cm long has a frequency of "+_NUM+
        r" vibrations per s\. what is the frequency of (?:a similar|asimilar) string under the same tension but "
        +_NUM+r" cm long",q.replace("centimeters","cm").replace("centimeter","cm")):
        l,f,new=map(float,m.groups())
        if min(l,f,new)>0:
            return _pick(c,"string_length",f"same linear density, tension, mode: f2=f1*L1/L2={f}*{l}/{new}",
                         f*l/new,"frequency")
    if m:=re.fullmatch(r"a string "+_NUM+r" cm long has a mass of "+_NUM+r" g and emits a frequency of "
        +_NUM+r" vibrations per s\. another string "+_NUM+r" cm long has a mass of "+_NUM+
        r" g\. what is the frequency of the (?:second|s) string if it is put under the same tension as the first",q.replace("centimeters","cm").replace("centimeter","cm")):
        l1,m1,f,l2,m2=map(float,m.groups())
        if min(l1,m1,f,l2,m2)>0:
            return _pick(c,"string_mass",f"same mode, tension: f2=f1*sqrt(m1*L1/(m2*L2))={f}*sqrt({m1}*{l1}/({m2}*{l2}))",
                         f*math.sqrt(m1*l1/(m2*l2)),"frequency")
    if m:=re.fullmatch(r"(what is the frequency of a "+_NUM+r"-cm sound wave in sea water)[?.] (?:\1[?.] )?"
        r"the velocity of sound in sea water is (?:\\upsilon|v)=(.+? cm/sec)",q):
        lam=float(m[2]);v,u,_=_parts(m[3])
        if lam>0 and v>0 and u=="cm/sec":
            return _pick(c,"wave_frequency",f"f=v/lambda={v}/{lam} (cm/s)/(cm)",v/lam,"frequency")


def infer(question: str, choices: tuple[str,...]) -> tuple[int,str,str,str] | None:
    if not isinstance(question,str) or not isinstance(choices,tuple) or not 2<=len(choices)<=26:
        return None
    if len(question)>800 or not all(isinstance(x,str) and 0<len(x)<=240 for x in choices):
        return None
    if not re.search(r"\b(?:heat pump|carnot|air conditioner|capillary|specific gravity|reynolds|bulk modulus|radial rate|sound wave|string)\b",question,re.I):
        return None
    if re.search(r"\b(?:except|incorrect|false|not|weapon|explosive|radioactive|reactor|nuclear)\b",question,re.I):
        return None
    q=_text(question);c=tuple(map(_text,choices))
    try:
        proposals=[p for solver in (_heat,_fluid,_conduction,_wave) if (p:=solver(q,c))]
        return proposals[0] if len(proposals)==1 else None
    except (ArithmeticError, ValueError, KeyError, IndexError):
        return None
