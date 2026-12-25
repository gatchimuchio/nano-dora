# SPDX-License-Identifier: Apache-2.0
"""Source-bound, dimension-checked closure of positive scalar quantity laws.

Each family declares its physical assumptions, named roles and equations.
The question alone supplies quantities and the requested role. A worklist
isolates one unknown at a time; independently derivable states must agree.
Only after the closure is validated is its value compared with candidates.
No benchmark material, candidate-dependent search or external facts are used.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction as F
import math
import re
from unicodedata import normalize

from .quantity_laws import (
    Unit, Role, _ASK, _QTY, _number, _unit_value, _isolate_power,
    _MASS, _LENGTH, _VOLUME, _TEMPERATURE, _AMOUNT, _CURRENT,
    _FREQUENCY, _PRESSURE, _ENERGY, _VOLTAGE, _RESISTANCE, _DENSITY,
    _SPEED, _ACCELERATION, _FORCE, _DIMLESS,
)


def dim(*v):
    return tuple(v)


_TIME=dim(0,0,1,0,0,0)
_AREA=dim(0,2,0,0,0,0)
_POWER=dim(1,2,-3,0,0,0)
_CHARGE=dim(0,0,1,0,0,1)
_CAPACITANCE=dim(-1,-2,4,0,0,2)
_INDUCTANCE=dim(1,2,-2,0,0,-2)
_MOMENTUM=dim(1,1,-1,0,0,0)
_SPECIFIC_HEAT=dim(0,2,-2,-1,0,0)
_HEAT_CAPACITY=dim(1,2,-2,-1,0,0)
_FLOW=dim(0,3,-1,0,0,0)
_MASS_FLOW=dim(1,0,-1,0,0,0)
_MOLAR_MASS=dim(1,0,0,0,-1,0)
_MOLARITY=dim(0,-3,0,0,1,0)
_MASS_CONC=_DENSITY
_FIELD=dim(1,1,-3,0,0,-1)

_UNITS={
    "W":Unit(_POWER,F(1)), "mW":Unit(_POWER,F("0.001")),
    "kW":Unit(_POWER,F(1000)), "MW":Unit(_POWER,F(1000000)),
    "C":Unit(_CHARGE,F(1)), "mC":Unit(_CHARGE,F("0.001")),
    "uC":Unit(_CHARGE,F("1e-6")), "µC":Unit(_CHARGE,F("1e-6")),
    "μC":Unit(_CHARGE,F("1e-6")), "nC":Unit(_CHARGE,F("1e-9")),
    "F":Unit(_CAPACITANCE,F(1)), "mF":Unit(_CAPACITANCE,F("0.001")),
    "uF":Unit(_CAPACITANCE,F("1e-6")), "µF":Unit(_CAPACITANCE,F("1e-6")),
    "μF":Unit(_CAPACITANCE,F("1e-6")), "nF":Unit(_CAPACITANCE,F("1e-9")),
    "pF":Unit(_CAPACITANCE,F("1e-12")),
    "H":Unit(_INDUCTANCE,F(1)), "mH":Unit(_INDUCTANCE,F("0.001")),
    "uH":Unit(_INDUCTANCE,F("1e-6")), "µH":Unit(_INDUCTANCE,F("1e-6")),
    "μH":Unit(_INDUCTANCE,F("1e-6")),
    "min":Unit(_TIME,F(60)), "h":Unit(_TIME,F(3600)),
    "day":Unit(_TIME,F(86400)), "ms":Unit(_TIME,F("0.001")),
    "us":Unit(_TIME,F("1e-6")), "µs":Unit(_TIME,F("1e-6")),
    "μs":Unit(_TIME,F("1e-6")), "ns":Unit(_TIME,F("1e-9")),
    "Bq":Unit(_FREQUENCY,F(1)), "kBq":Unit(_FREQUENCY,F(1000)),
    "MBq":Unit(_FREQUENCY,F(1000000)),
    "M":Unit(_MOLARITY,F(1000)), "mM":Unit(_MOLARITY,F(1)),
    "µM":Unit(_MOLARITY,F("0.001")), "μM":Unit(_MOLARITY,F("0.001")),
    "uM":Unit(_MOLARITY,F("0.001")), "1":Unit(_DIMLESS,F(1)),
}
_WORDS={
    "watt":"W","watts":"W","kilowatt":"kW","kilowatts":"kW",
    "coulomb":"C","coulombs":"C","farad":"F","farads":"F",
    "henry":"H","henries":"H","minute":"min","minutes":"min",
    "hour":"h","hours":"h","days":"day","becquerel":"Bq","becquerels":"Bq",
}
_SUPER=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")


_PREFIXES={"da":10,"k":1000,"M":1000000,"G":1000000000,
           "T":10**12,"d":"0.1","c":"0.01","m":"0.001",
           "u":"1e-6","µ":"1e-6","μ":"1e-6","n":"1e-9","p":"1e-12",
           "f":"1e-15"}
_PREFIXABLE={"g","m","s","A","K","mol","Pa","Hz","J","eV","V","N","Ω",
             "L","l","W","C","F","H","Bq"}


def _atom(symbol):
    if (unit:=_UNITS.get(symbol) or _unit_value(symbol)) is not None:
        return unit
    for prefix,multiplier in _PREFIXES.items():
        base=symbol[len(prefix):]
        if symbol.startswith(prefix) and base in _PREFIXABLE:
            unit=_UNITS.get(base) or _unit_value(base)
            if unit is not None and not unit.offset:
                return Unit(unit.dimensions,unit.scale*F(multiplier))
    return None


def parse_unit(raw):
    raw=re.sub(r"[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+",lambda m:"^"+m[0].translate(_SUPER),raw)
    raw=normalize("NFKC",raw).strip().replace("−","-").replace("·","*")
    if (old:=_unit_value(raw)) is not None:
        return old
    raw=_WORDS.get(raw.casefold(),raw)
    if (single:=_atom(raw)) is not None:
        return single
    raw=re.sub(r"\s*([*/])\s*",r"\1",raw)
    # The same unambiguous denominator convention as the original reader.
    if not raw or len(raw)>64 or ("/" in raw and "*" in raw):
        return None
    parts=re.split(r"([*/]|\s+)",raw)
    if len(parts)>15 or any(not p for p in parts):
        return None
    dimensions=[0]*6
    scale=F(1)
    side=1
    for i,p in enumerate(parts):
        if i%2:
            if p=="/":
                side=-1
            continue
        m=re.fullmatch(r"(1|[A-Za-zµμΩ°Å]+)(?:\^?([+-]?\d{1,2}))?",p)
        if not m:
            return None
        unit=_atom(m[1])
        power=side*int(m[2] or 1)
        if unit is None or unit.offset or abs(power)>8:
            return None
        dimensions=[a+power*b for a,b in zip(dimensions,unit.dimensions)]
        scale*=unit.scale**power
    return Unit(tuple(dimensions),scale)


def R(d,si,*names):
    return Role(d,names,si)


def E(name,coef,**powers):
    return name,F(coef),powers


@dataclass(frozen=True)
class Family:
    name: str
    headers: tuple[str,...]
    roles: dict[str,Role]
    equations: tuple


_V=R(_VOLTAGE,"V","potential difference","voltage drop","voltage","V")
_I=R(_CURRENT,"A","electric current","current","I")
_R=R(_RESISTANCE,"Ω","resistance","R")
_P=R(_POWER,"W","electric power","power dissipation","power","P")
_Q=R(_CHARGE,"C","charge magnitude","electric charge","charge","Q")
_CAP=R(_CAPACITANCE,"F","capacitance","C")
_EN=R(_ENERGY,"J","stored energy","energy","E")
_M=R(_MASS,"kg","mass","m")
_S=R(_SPEED,"m/s","speed","v")
_T=R(_TIME,"s","period","orbital period","T")
_F=R(_FREQUENCY,"Hz","frequency","f")
_RAD=R(_LENGTH,"m","orbital radius","radius","r")
_AREA_R=R(_AREA,"m^2","cross-sectional area","cross sectional area","area","A")
_VOL=R(_VOLUME,"m^3","volume","V")
_AMOUNT_R=R(_AMOUNT,"mol","amount of substance","solute amount","number of moles","amount","n")
_MM=R(_MOLAR_MASS,"kg/mol","molar mass","M")
_PI2=F("6.2831853071795864769252867665590057683943387987502")
_G=F("6.67430e-11")
_LN2=F("0.69314718055994530941723212145817656807550013436026")

_FAMILIES=(
    Family("ohmic steady circuit",("ideal resistor","ohmic resistor","resistor obeying ohm's law"),
        {"v":_V,"i":_I,"r":_R,"p":_P},
        (E("ohm_law",1,v=1,i=-1,r=-1),E("resistive_power",1,p=1,v=-1,i=-1),
         E("joule_power_current",1,p=1,i=-2,r=-1),E("joule_power_voltage",1,p=1,v=-2,r=1))),
    Family("linear ideal capacitor",("ideal capacitor","linear capacitor"),
        {"q":_Q,"c":_CAP,"v":_V,"e":_EN},
        (E("capacitor_charge",1,q=1,c=-1,v=-1),E("capacitor_energy",F(1,2),e=1,c=-1,v=-2),
         E("capacitor_energy_charge",F(1,2),e=1,q=-2,c=1))),
    Family("linear ideal inductor",("ideal inductor","linear inductor"),
        {"i":_I,"l":R(_INDUCTANCE,"H","inductance","L"),"e":_EN},
        (E("inductor_energy",F(1,2),e=1,l=-1,i=-2),)),
    Family("nonrelativistic translation",("nonrelativistic particle","nonrelativistic object","classical particle",
                                           "classical object","classical body","nonrelativistic body"),
        {"m":_M,"v":_S,"p":R(_MOMENTUM,"kg m/s","momentum magnitude","momentum","p"),
         "e":R(_ENERGY,"J","kinetic energy","translational kinetic energy","K")},
        (E("classical_momentum",1,p=1,m=-1,v=-1),E("translational_kinetic_energy",F(1,2),e=1,m=-1,v=-2),
         E("momentum_kinetic_energy",F(1,2),e=1,p=-2,m=1))),
    Family("uniform circular motion",("object in uniform circular motion","body in uniform circular motion",
                                       "particle in uniform circular motion"),
        {"m":_M,"v":_S,"r":_RAD,"t":_T,"f":_F,
         "a":R(_ACCELERATION,"m/s^2","centripetal acceleration","acceleration","a"),
         "force":R(_FORCE,"N","centripetal force","net force","force","F")},
        (E("uniform_circular_speed",_PI2,v=1,r=-1,t=1),E("reciprocal_period",1,t=1,f=1),
         E("centripetal_acceleration",1,a=1,r=1,v=-2),
         E("centripetal_force",1,force=1,m=-1,a=-1))),
    Family("Newtonian circular test-particle orbit",
           ("test particle in a newtonian circular orbit","newtonian circular test particle orbit"),
        {"mass":R(_MASS,"kg","central mass","central body mass","M"),"v":_S,"r":_RAD,"t":_T,"f":_F,
         "a":R(_ACCELERATION,"m/s^2","orbital acceleration","centripetal acceleration","a")},
        (E("newtonian_circular_orbit",_G,v=2,r=1,mass=-1),
         E("circular_orbit_period",_PI2,v=1,r=-1,t=1),
         E("reciprocal_orbital_period",1,t=1,f=1),
         E("newtonian_gravitational_acceleration",_G,a=1,r=2,mass=-1),
         E("kepler_third_law",_PI2*_PI2/_G,t=2,mass=1,r=-3))),
    Family("homogeneous material heating without phase change",
           ("homogeneous sample heated without phase change","sample heated without phase change",
            "sample at constant specific heat without phase change"),
        {"m":_M,"c":R(_SPECIFIC_HEAT,"J/kg/K","specific heat capacity","specific heat","c"),
         "heat":R(_ENERGY,"J","heat supplied","heat absorbed","heat","Q"),
         "dt":R(_TEMPERATURE,"K","temperature rise","temperature increase","temperature difference","delta T","ΔT"),
         "cap":R(_HEAT_CAPACITY,"J/K","heat capacity","C")},
        (E("sample_heat_capacity",1,cap=1,m=-1,c=-1),E("sensible_heating",1,heat=1,cap=-1,dt=-1))),
    Family("ideal gas with molar mass",("ideal gas","ideal gas sample"),
        {"p":R(_PRESSURE,"Pa","absolute pressure","pressure","P"),"v":_VOL,
         "n":_AMOUNT_R,"t":R(_TEMPERATURE,"K","absolute temperature","temperature","T"),
         "m":_M,"mm":R(_MOLAR_MASS,"kg/mol","molar mass"),"rho":R(_DENSITY,"kg/m^3","mass density","density","ρ")},
        (E("ideal_gas_equation","8.31446261815324",p=1,v=1,n=-1,t=-1),
         E("molar_mass_relation",1,m=1,n=-1,mm=-1),E("gas_density",1,rho=1,v=1,m=-1),
         E("ideal_gas_molar_density","8.31446261815324",p=1,mm=1,rho=-1,t=-1))),
    Family("steady uniform conduit flow",("steady uniform flow","uniform steady flow",
                                            "steady uniform fluid flow"),
        {"s":_S,"a":_AREA_R,"q":R(_FLOW,"m^3/s","volumetric flow rate","volume flow rate","Q"),
         "rho":R(_DENSITY,"kg/m^3","mass density","fluid density","density","ρ"),
         "mdot":R(_MASS_FLOW,"kg/s","mass flow rate")},
        (E("uniform_volume_flux",1,q=1,a=-1,s=-1),E("mass_flux",1,mdot=1,rho=-1,q=-1))),
    Family("homogeneous solution concentration",("homogeneous solution","uniform solution","solution",
                                                 "aqueous solution"),
        {"n":_AMOUNT_R,"v":_VOL,"m":R(_MASS,"kg","solute mass","mass of solute"),
         "mm":_MM,"c":R(_MOLARITY,"mol/m^3","solute molarity","molar concentration","molarity"),
         "c_mass":R(_MASS_CONC,"kg/m^3","solute mass concentration","mass concentration")},
        (E("molar_amount_concentration",1,c=1,v=1,n=-1),E("solute_molar_mass",1,m=1,n=-1,mm=-1),
         E("solute_mass_concentration",1,c_mass=1,v=1,m=-1),
         E("solute_mass_molarity",1,c_mass=1,c=-1,mm=-1))),
    Family("single-species radioactive decay",("single species radioactive sample","single-species radioactive sample",
                                                "radioactive sample of one isotope","single-isotope radioactive sample"),
        {"h":R(_TIME,"s","half-life","half life"),"l":R(_FREQUENCY,"1/s","decay constant","λ"),
         "n":R(_DIMLESS,"1","number of undecayed nuclei","number of nuclei","nuclei count","N"),
         "a":R(_FREQUENCY,"Bq","activity","A")},
        (E("radioactive_half_life",_LN2,h=1,l=1),E("radioactive_activity",1,a=1,l=-1,n=-1))),
    Family("monochromatic mechanical wave",("monochromatic sound wave","sinusoidal sound wave",
                                               "monochromatic wave","sinusoidal wave"),
        {"v":R(_SPEED,"m/s","phase speed","wave speed","speed","v"),"f":_F,"t":_T,
         "w":R(_LENGTH,"m","wavelength","λ")},
        (E("phase_speed",1,v=1,f=-1,w=-1),E("wave_period",1,t=1,f=1))),
    Family("electrostatic positive point-charge in vacuum",("positive point charge in vacuum",
                                                               "isolated positive point charge in vacuum"),
        {"q":_Q,"r":R(_LENGTH,"m","distance","radial distance","r"),
         "v":R(_VOLTAGE,"V","potential relative to infinity","electric potential","potential","V"),
         "field":R(_FIELD,"V/m","electric field magnitude","field magnitude","electric field","E")},
        (E("vacuum_coulomb_field","8.9875517923e9",field=1,q=-1,r=2),
         E("vacuum_point_potential","8.9875517923e9",v=1,q=-1,r=1))),
)


@dataclass(frozen=True)
class Observation:
    law: str
    value: F
    role: Role
    target_unit: Unit|None
    trace: tuple[str,...]


def _role(spelling,family):
    def same(name):
        # Physical symbols are case-sensitive; ordinary names are not.
        return spelling==name if len(name)==1 else spelling.casefold()==name.casefold()
    hits=[k for k,r in family.roles.items() if any(same(n) for n in r.names)]
    return hits[0] if len(hits)==1 else None


def _role_unit(unit,role):
    difference=any(n in {"temperature rise","temperature difference"} for n in role.names)
    return Unit(unit.dimensions,unit.scale) if difference and unit.offset else unit


def _positive_qty(raw,role,*,target=False):
    m=_QTY.fullmatch(raw.strip())
    if not m:
        return None
    unit=parse_unit(m["unit"]) if m["unit"] else (Unit(_DIMLESS,F(1)) if role.dimensions==_DIMLESS else None)
    if unit is None or unit.dimensions!=role.dimensions:
        return None
    # An absolute temperature may carry an affine unit; a temperature
    # difference cannot silently adopt the absolute offset.
    unit=_role_unit(unit,role)
    value,rounding=_number(m["number"])
    value=value*unit.scale+unit.offset
    if not target and value<=0:
        return None
    return value,rounding*unit.scale


def _parse(question,family):
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:
        return None
    ask=asks[0]
    givens=question[:ask.start()].strip().rstrip(" .?!;,:")
    request=question[ask.end():].strip(" .?!")
    headers="|".join(re.escape(h) for h in sorted(family.headers,key=len,reverse=True))
    h=re.match(rf"(?:(?:for|given)\s+)?(?:(?:an?|the)\s+)?(?:{headers})(?:\s+(?:has|with|whose|having|at|of|where)\s+|\s*[:,]\s*)",givens,re.I)
    if not h:
        return None
    target,sep,unit_name=re.sub(r"^(?:the|its)\s+","",request,flags=re.I).partition(" in ")
    wanted=_role(target,family)
    if wanted is None:
        return None
    target_unit=parse_unit(unit_name) if sep else None
    if sep and (target_unit is None or target_unit.dimensions!=family.roles[wanted].dimensions):
        return None
    roles="|".join(re.escape(n) for n in sorted({n for r in family.roles.values() for n in r.names},key=len,reverse=True))
    parts=re.split(r"\s*(?:,\s*(?:and\s+)?|;\s*|(?<=\S)\.\s+(?:its\s+)?|\s+and\s+)\s*",givens[h.end():],flags=re.I)
    vals={}
    sources={}
    if len(parts)<1 or len(parts)>len(family.roles):
        return None
    cursor=h.end()
    for part in parts:
        m=re.fullmatch(rf"(?:(?:a|an|the|its)\s+)?({roles})(?:\s*(?:=|:)\s*|\s+(?:(?:of|is|are)\s+)?)(.+)",part,re.I)
        if not m:
            return None
        key=_role(m[1],family)
        if key is None or key in vals or key==wanted:
            return None
        qty=_positive_qty(m[2],family.roles[key])
        if qty is None:
            return None
        vals[key]=qty[0]
        start=givens.find(part,cursor)
        if start<0:
            return None
        cursor=start+len(part)
        sources[key]=f"{key}={qty[0]} {family.roles[key].si}@{start}:{cursor}"
    return wanted,target_unit,vals,sources


def _root(value,power):
    if power in (-2,-1,1,2):
        return _isolate_power(value,power)[0]
    if power not in (-3,3) or value<=0:
        raise ValueError("unsupported exponent")
    with localcontext() as ctx:
        ctx.prec=60
        v=Decimal(value.numerator)/Decimal(value.denominator)
        return F(v**(Decimal(1)/Decimal(power)))


def _closure(family,values,sources):
    out=dict(values)
    traces=dict(sources)
    # Closure bounded by count of roles; no search of candidate values.
    for _ in range(len(family.roles)+1):
        added=False
        for name,coef,powers in family.equations:
            unknown=set(powers)-out.keys()
            if len(unknown)>1:
                continue
            known=F(1)
            for k,p in powers.items():
                if k in out:
                    known*=out[k]**p
            if not unknown:
                if abs(known/coef-1)>F(1,200):
                    return None
                continue
            k=next(iter(unknown))
            x=_root(coef/known,powers[k])
            if x<=0 or abs(known*x**powers[k]/coef-1)>F(1,10**40):
                continue
            # Each inferred quantity carries the causal derivation plus sources.
            deps=",".join(sorted(set(powers)-{k}))
            out[k]=x
            traces[k]=f"{k}={x} {family.roles[k].si} via {name}({deps}); inverse-substitution verified"
            added=True
        if not added:
            return out,traces
    return None


def observe_quantities(question):
    """Return a concluded physical value without seeing any answer choices."""
    if not isinstance(question,str) or not 1<=len(question)<=2200:
        return ()
    # Do not silently select one clause when directions, subjects or states
    # compete. Family premises must be fully within one explicit model.
    q=question.replace("’","'").replace("\n"," ").replace("\r"," ").replace("\u00a0"," ")
    if re.search(r"\b(?:not|except|unless|excluding|ignore|instead|initially|finally|before|after|respectively|revised|changed|approximately)\b",q,re.I):
        return ()
    found=[]
    try:
        for family in _FAMILIES:
            parsed=_parse(q,family)
            if not parsed:
                continue
            wanted,unit,givens,sources=parsed
            state=_closure(family,givens,sources)
            if state is None:
                continue
            vals,trace=state
            if wanted not in vals:
                continue
            if not math.isfinite(float(vals[wanted])):
                continue
            found.append(Observation("composed_quantity_law",vals[wanted],family.roles[wanted],unit,
                                     (f"explicit_model={family.name}",*(trace[k] for k in trace),f"solved={wanted}")))
    except (ValueError,ArithmeticError,re.error):
        return ()
    if not found or any(v.value!=found[0].value or v.role.dimensions!=found[0].role.dimensions for v in found):
        return ()
    return tuple(found)


def _match(observation,choices):
    matches=[]
    for i,choice in enumerate(choices):
        m=_QTY.fullmatch(choice.strip())
        if not m:
            return None
        unit=parse_unit(m["unit"]) if m["unit"] else observation.target_unit
        if unit is None:
            if observation.role.dimensions==_DIMLESS and not m["unit"]:
                unit=Unit(_DIMLESS,F(1))
            else:
                # An unparsed or unitless physical candidate could be an
                # ambiguous duplicate. Do not infer its representation.
                return None
        if unit.dimensions!=observation.role.dimensions:
            continue
        unit=_role_unit(unit,observation.role)
        number,rounding=_number(m["number"])
        value=number*unit.scale+unit.offset
        tolerance=min(rounding*unit.scale,abs(observation.value)/50)
        if abs(value-observation.value)<=max(tolerance,abs(observation.value)/10**8):
            matches.append(i)
    return matches[0] if len(matches)==1 else None


def find_composed_quantity_laws(question,choices):
    """ScientificCore adapter; proof row is invariant under choice reversal."""
    if not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>256 for c in choices):
        return ()
    try:
        found=[]
        for obs in observe_quantities(question):
            idx=_match(obs,choices)
            if idx is None:
                return ()
            found.append((idx,obs.law,float(obs.value),obs.role.si,obs.trace))
        return tuple(found)
    except (ValueError,ArithmeticError,re.error):
        return ()
