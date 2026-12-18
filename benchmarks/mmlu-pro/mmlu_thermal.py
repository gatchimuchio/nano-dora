# SPDX-License-Identifier: Apache-2.0
"""Textbook thermal properties of closed systems, inert samples and water.

Kelvin for absolute temperatures; signed increments for calorimetry. Gas-law
quantities use litres, kPa, moles, grams and joules (1 kPa L = 1 J). Older
textbook problems using STP are interpreted at 1 atmosphere and 273.15 K.
A numerical answer must be supported by a complete reading of the task and
a unique choice in the requested dimension.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re


_R = 8.31446261815324
_ZERO = 273.15
_ATM = 101.325
_PSI = 6.894757293
_CUBIC_FOOT = 28.316846592
_POUND = 453.59237
_MASS = {"hydrogen": 2.016, "nitrogen": 28.014, "oxygen": 31.998, "argon": 39.948,
         "helium": 4.0026, "air": 28.965, "carbon dioxide": 44.01, "water vapor": 18.015,
         "neon": 20.18, "krypton": 83.798, "xenon": 131.29, "carbon monoxide": 28.01}
_GAS = "(?:" + "|".join(map(re.escape, _MASS)) + ")"
_SCALE = {
    "pressure": {"pa": .001, "kpa": 1, "megapa": 1000, "millipa": 1e-6, "atm": _ATM,
                 "bar": 100, "torr": _ATM/760, "mmhg": _ATM/760, "cmhg": _ATM/76,
                 "psia": _PSI, "lb/in^2": _PSI},
    "volume": {"l": 1, "dm^3": 1, "m^3": 1000, "cm^3": .001, "ml": .001, "ft^3": _CUBIC_FOOT},
    "mass": {"g": 1, "gm": 1, "kg": 1000, "lbm": _POUND, "lb": _POUND},
    "density": {"g/l": 1, "kg/m^3": 1, "g/ml": 1000, "g/cm^3": 1000},
    "amount": {"mol": 1},
    "molar": {"g/mol": 1, "g mol^-1": 1, "amu": 1},
    "energy": {"j": 1, "kj": 1000, "cal": 4.184, "kcal": 4184, "btu": 1055.056, "l atm": _ATM},
    "duration": {"s": 1, "sec": 1, "min": 60},
    "ratio": {"": 1, "%": .01},
}
_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
          "eight": 8, "nine": 9, "ten": 10}
_N = r"(?:\d{1,10}(?:\.\d{1,10})?|\.\d{1,10})"
_T = rf"([+-]?{_N} *(?:°[cfk]|k))"
_P = rf"({_N} *(?:kpa|megapa|millipa|pa|bar|mmhg|cmhg|torr|atm|psia|lb/in\^2))"
_V = rf"({_N} *-? *(?:l|ml|[dc]?m\^3|ft\^3))"
_M = rf"({_N} *(?:kg|gm|g|lbm|lb))"
_ALIASES = {
    "liter": "l", "liters": "l", "litre": "l", "litres": "l", "milliliter": "ml",
    "milliliters": "ml", "gram": "g", "grams": "g", "pounds": "lb", "pound": "lb",
    "second": "s", "seconds": "s", "minutes": "min", "moles": "mol", "mole": "mol",
    "atmosphere": "atm", "atmospheres": "atm", "bars": "bar", "joules": "j",
    "calories": "cal", "kilocalories": "kcal", "kelvin": "k",
}
_ALIAS = re.compile(r"(?<![a-z])(?:" + "|".join(_ALIASES) + r")(?![a-z])")


def _clean(s):
    s = s.replace("$", "").replace(r"^{\circ}", "°").replace(r"\times", "×")
    s = re.sub(r"\\mathrm\{~?([a-zA-Z]+)\}", r"\1", s)
    s = s.replace("MPa", "megapa").replace("mPa", "millipa")
    s = re.sub(r"(?<=\d) *Cal\b", " kcal", s)
    s = re.sub(r"(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])", lambda m: m[0].replace(",", ""), s)
    s = s.lower().replace("−", "-").replace("press-ure", "pressure").replace("pro-cess", "process")
    s = s.replace("atthat", "at that").replace("thison", "this on").replace("onthe ", "on the ")
    s = s.replace("boilingtemperature", "boiling temperature").replace("thecelsius", "the celsius")
    s = re.sub(r"(torr|atm|megapa|lbm)(?=occupied|pressure|would|and|of)", r"\1 ", s)
    s = re.sub(r"(mm|cm) (?:of )?hg|torr *hg", lambda m: m[1]+"hg" if m[1] else "torr", s)
    s = re.sub(r"\s*°\s*([cfk])\b", r"°\1", s)
    s = re.sub(r"([+-]) +(?=\d)", r"\1", s)
    s = re.sub(r" *([=^/]) *", r"\1", s)
    s = re.sub(r"\^\{(-?\d+)\}", r"^\1", s)
    s = re.sub(r" +([,?]|\.(?!\d))", r"\1", s)
    return " ".join(_ALIAS.sub(lambda m: _ALIASES[m[0]],s).split()).removesuffix(".").removesuffix("?").strip()


def _absolute(s):
    t = re.fullmatch(rf"([+-]?{_N}) *°?([cfk])", s)
    if not t:
        raise ValueError
    x = float(t[1])
    if t[2] == "c":
        x += _ZERO
    elif t[2] == "f":
        x = (x-32)/1.8+_ZERO
    if x < 0:
        raise ValueError
    return x


def _target_unit(temp, unit):
    if unit == "k":
        return temp
    return temp-_ZERO if unit == "c" else (temp-_ZERO)*1.8+32


def _parts(s):
    m = re.fullmatch(rf"([+-]?{_N})(?: *[×x] *10\^(-?\d{{1,2}}))? *([a-z0-9 /°%^.-]*)", s)
    if not m:
        raise ValueError
    scale = 10.**int(m[2] or "0")
    places = len(m[1].partition(".")[2])
    return float(m[1])*scale, m[3], scale*10.**(-places)


def _get(s, dim):
    n, unit, _ = _parts(re.sub(r"(?<=\d)-(?=[a-z])", "", s))
    if n <= 0 or unit not in _SCALE[dim]:
        raise ValueError
    return n*_SCALE[dim][unit]


def _pick(c, tag, proof, value, accept):
    hits = []
    for i, x in enumerate(c):
        try:
            if accept(x):
                hits.append(i)
        except (ValueError, ArithmeticError, KeyError):
            continue
    if len(hits) == 1:
        return hits[0], "thermal_"+tag, proof, str(value)


def _select(c, tag, proof, v, dim, *, tolerance=0, implicit=None):
    if not math.isfinite(v):
        return None
    def match(s):
        n, u, step = _parts(s)
        if not u and implicit is not None:
            u = implicit
        if dim == "molar" and u == "g" and implicit == "g/mol":
            u = "g/mol"
        if u not in _SCALE[dim]:
            return False
        true = v/_SCALE[dim][u]
        if math.isclose(n, true, rel_tol=1e-10, abs_tol=1e-14):
            return True
        # Guard coarse distractors. Require both displayed precision and
        # at most two percent error, or an explicit physical approximation.
        limit = max(abs(true)*tolerance, min(.5*step, .02*abs(true)))
        return abs(n-true) < limit
    return _pick(c, tag, proof+f" [{dim}, display precision, model tolerance {tolerance:g}]", v, match)


def _temp_match(s, kelvin, unit, implicit=False):
    value, u, step = _parts(s)
    permitted = {"°"+unit}
    if unit == "k":
        permitted.add("k")
    if implicit:
        permitted.add("°")
    return (u in permitted and kelvin>=0 and
            abs(_target_unit(kelvin,unit)-value) < step*.5+1e-10)


def _temperature(q, c):
    if m := re.fullmatch(rf"the temperature of a (?:given )?gas is {_T}\. what are the equivalent "
                         r"fahrenheit and absolute k (?:scales|scale readings)", q):
        t = _absolute(m[1])
        def both(s):
            a,b = s.split(" and ")
            return _temp_match(a,t,"f") and _temp_match(b,t,"k")
        return _pick(c,"fahrenheit_kelvin","F=1.8C+32; K=C+273.15",(_target_unit(t,"f"),t),both)
    if m := re.fullmatch(rf"body temperature on the average is {_T}\. what is this on \(a\) *the celsius "
                         r"scale and \(b\) the k scale",q):
        t = _absolute(m[1])
        def both(s):
            a,b = s.split(", ")
            return _temp_match(a,t,"c") and _temp_match(b,t,"k")
        return _pick(c,"celsius_kelvin","C=(F-32)/1.8; K=C+273.15",(t-_ZERO,t),both)
    if m := re.fullmatch(rf"a celsius thermometer indicates a temperature of {_T}\. what would a fahrenheit "
                         r"thermometer read at that temperature",q) or re.fullmatch(
                         rf"liquid [a-z]+ boils at {_T}\. what is the boiling temperature on the fahrenheit scale",q):
        t = _absolute(m[1])
        return _pick(c,"fahrenheit","F=1.8(K-273.15)+32",_target_unit(t,"f"),lambda s:_temp_match(s,t,"f",True))
    if m := re.fullmatch(rf"if the temperature of the air in a [a-z ]{{1,45}} is ambient \({_T}\), "
                         r"what is the equivalent scale in k", q):
        t = _absolute(m[1])
        return _pick(c,"kelvin","K=(F-32)/1.8+273.15",t,lambda s:_temp_match(s,t,"k"))
    if m := re.fullmatch(r"(?:most people use c°\(degree celsius\) to measure everyday temperatures\. "
                         r"astronomers prefer to use k \(k\) to measure temperatures\. )?"
                         rf"approximately how many k are (-?{_N}) c°", q):
        t = _absolute(m[1]+"°c")
        return _pick(c,"celsius_offset","K=C+273.15",t,lambda s:_temp_match(s,t,"k"))
    if m := re.fullmatch(rf"calculate the absolute pressure for a system, given a gauge pressure of {_P} "
                         rf"and a barometric pressure \(atmospheric pressure\) of {_P}",q):
        return _select(c,"absolute_pressure","absolute = gauge + atmosphere",
                       _get(m[1],"pressure")+_get(m[2],"pressure"),"pressure")
    if m := re.fullmatch(rf"the bar is a unit of pressure defined as ({_N}) × 10\^(-?\d+) dynes/cm\^2, or "
                         rf"({_N}) × 10\^(-?\d+) n/m\^2\. what is the equivalent of the bar in units of mmhg",q):
        if not (float(m[1])*10**int(m[2]) == 1e6 and float(m[3])*10**int(m[4]) == 1e5):
            return None
        return _pick(c,"bar","1 atm = 101325 Pa = 760 mmHg", 760*100/_ATM,
                     lambda s:_parts(s)[1]=="mmhg" and abs(_parts(s)[0]-760*100/_ATM)<.5*_parts(s)[2])


@dataclass(frozen=True)
class _State:
    """An ideal gas at strictly positive volume, pressure and temperature."""
    v: float
    p: float
    t: float

    def __post_init__(self):
        if not all(math.isfinite(x) and x > 0 for x in (self.v,self.p,self.t)):
            raise ValueError

    @property
    def moles(self):
        return self.p*self.v/(_R*self.t)

    def volume(self, p, t):
        if p <= 0 or t <= 0:
            raise ValueError
        return self.v*self.p/self.t * t/p

    def pressure(self, v, t):
        if v <= 0 or t <= 0:
            raise ValueError
        return self.p*self.v/self.t * t/v


def _changes(q,c):
    if m := re.fullmatch(rf"a sample of a gas exhibiting ideal behavior occupies a volume of {_V} at {_T} and {_P}\. "
                         rf"determine its volume at {_T} and {_P}", q) or re.fullmatch(
                         rf"a gas occupies a volume of {_V} at a temperature of {_T} and {_P} *pressure\. "
                         rf"calculate the volume of the gas if the temperature is changed to {_T} and the pressure to {_P}",q):
        s = _State(_get(m[1],"volume"),_get(m[3],"pressure"),_absolute(m[2]))
        return _select(c,"combined_volume","closed ideal gas P1 V1 / T1 = P2 V2 / T2",
                       s.volume(_get(m[5],"pressure"),_absolute(m[4])),"volume")
    if m := re.fullmatch(rf"{_V} of a gas at {_T} and {_P} would occupy what volume at stp",q):
        s = _State(_get(m[1],"volume"),_get(m[3],"pressure"),_absolute(m[2]))
        return _select(c,"stp_volume","closed ideal gas, STP=1 atm and 273.15 K",s.volume(_ATM,_ZERO),"volume",tolerance=.003)
    if m := re.fullmatch(rf"a certain quantity of a gas has a volume of {_V} at {_T}\. what is its volume at "
                         rf"{_T} if its pressure remains constant",q) or re.fullmatch(
                         rf"a sample of gaseous {_GAS}, maintained at constant pressure, is found to have a volume "
                         rf"of {_V} at {_T}\. if the system is heated to {_T}, what is the resulting volume",q):
        v,t1,t2 = _get(m[1],"volume"),_absolute(m[2]),_absolute(m[3])
        if t1 > 0 and t2 > 0:
            return _select(c,"isobaric","fixed ideal gas at constant pressure V2=V1*T2/T1",v*t2/t1,"volume")
    if m := re.fullmatch(rf"the air in a tank has a pressure of {_P} at {_T}\. when placed in sunlight the "
                         rf"temperature rose to {_T}\. what was the pressure in the tank",q) or re.fullmatch(
                         rf"a sealed glass bulb contained ({_GAS}) at a pressure of {_P} and {_T}\. the bulb was "
                         rf"packed in dry ice at {_T}\. what was the resultant pressure of the \1",q) or re.fullmatch(
                         rf"a constant-volume perfect gas thermometer indicates a pressure of {_P} at the triple "
                         rf"point temperature of water \({_T}\)\. what pressure indicates a temperature of {_T}",q):
        p,t1,t2 = m.groups()[-3:]
        if _absolute(t1) > 0 and _absolute(t2) > 0:
            return _select(c,"isochoric","fixed ideal gas in rigid container P2=P1*T2/T1",
                           _get(p,"pressure")*_absolute(t2)/_absolute(t1),"pressure")
    if m := re.fullmatch(rf"calculate the pressure required to compress {_V} of a gas at ({_N}) mm pressure "
                         rf"and {_T} into a container of {_V} capacity at a temperature of {_T}",q):
        s = _State(_get(m[1],"volume"),_get(m[2]+" mmhg","pressure"),_absolute(m[3]))
        target = s.pressure(_get(m[4],"volume"),_absolute(m[5]))
        return _select(tuple(re.sub("mm$", "mmhg", x) for x in c),"combined_pressure",
                       "closed ideal gas; mm pressure interpreted as mmHg",target,"pressure")
    if m := re.fullmatch(rf"{_V} of gas at {_P} *pressure and {_T} is heated until the volume of gas is {_V} "
                         rf"at a pressure of {_P}\. what is the final temperature of the gas",q):
        s = _State(_get(m[1],"volume"),_get(m[2],"pressure"),_absolute(m[3]))
        t = _get(m[4],"volume")*_get(m[5],"pressure")/(s.moles*_R)
        if t > s.t:
            return _pick(c,"gas_temperature","fixed ideal gas T2=T1*P2V2/P1V1, Kelvin",t,
                         lambda x:any(_temp_match(x,t,u) for u in "cfk"))
    if m := re.fullmatch(rf"a {_V} container holds {_M} of a gas when the pressure is {_P} and the temperature is "
                         rf"{_T}\. what will be the pressure if {_M} of this gas is confined in a {_V} container at {_T}",q):
        s = _State(_get(m[1],"volume"),_get(m[3],"pressure"),_absolute(m[4]))
        ratio = _get(m[5],"mass")/_get(m[2],"mass")
        p = ratio*s.pressure(_get(m[6],"volume"),_absolute(m[7]))
        return _select(c,"gas_mass_change","same gas PV/(mT) constant",p,"pressure")
    if m := re.fullmatch(rf"a gas at {_T} and {_P} has a molar volume ({_N}) (?:per cent|percent) "
                         r"(smaller|larger) than that calculated from the perfect gas law\. calculate the "
                         r"compression factor under these conditions",q):
        if _absolute(m[1])>0 and _get(m[2],"pressure")>0:
            ratio = 1 + float(m[3])*(-.01 if m[4]=="smaller" else .01)
            if ratio>0:
                return _select(c,"compressibility","Z=Vm/ideal Vm",ratio,"ratio")


def _state_law(q,c):
    if m := re.fullmatch(rf"a sample of an ideal gas at {_T} and {_P} occupied a volume of {_V}\. what was the "
                         rf"number of mol of gas in this sample\? \(r=({_N}) literatmmole\^-1 deg\^-1\)",q):
        s = _State(_get(m[3],"volume"),_get(m[2],"pressure"),_absolute(m[1]))
        return _select(c,"supplied_r","PV/RT with supplied R in L atm per mol K",
                       s.v*s.p/(_ATM*float(m[4])*s.t),"amount")
    if m := re.fullmatch(rf"how many mol of {_GAS} gas are present in a {_V} steel cylinder if the pressure is "
                         rf"{_P} and the temperature is {_T}\? r=({_N}) l-atm/mol *°k",q):
        s = _State(_get(m[1],"volume"),_get(m[2],"pressure"),_absolute(m[3]))
        return _select(c,"gas_amount","PV/RT with R as given in L atm per mol K",
                       s.v*s.p/(_ATM*float(m[4])*s.t),"amount")
    if m := re.fullmatch(rf"a cylinder contains ({_GAS}) at a pressure of {_P} and a temperature of {_T}\. "
                         rf"the volume of the cylinder is {_V}\. what is the mass of the \1",q):
        state = _State(_get(m[4],"volume"),_get(m[2],"pressure"),_absolute(m[3]))
        return _select(c,"gas_mass",f"ideal gas mass M PV/RT with M={_MASS[m[1]]} g/mol",
                       _MASS[m[1]]*state.moles,"mass",tolerance=.001)
    if m := re.fullmatch(rf"what is the mass of {_V} of ({_GAS}) \(([a-z0-9_]+)\) at standard temperature "
                         r"and pressure \(stp\)",q):
        formulas = {"carbon monoxide":"co","carbon dioxide":"co2","oxygen":"o2","hydrogen":"h2",
                    "nitrogen":"n2","argon":"ar","helium":"he","krypton":"kr","xenon":"xe","neon":"ne"}
        if formulas.get(m[2]) == m[3].replace("_",""):
            state = _State(_get(m[1],"volume"),_ATM,_ZERO)
            return _select(c,"stp_mass","ideal gas m=M PV/RT at 1 atm, 273.15 K",
                           _MASS[m[2]]*state.moles,"mass")
    if m := re.fullmatch(rf"(?:assuming ideal gas behavior, )?what is the molecular (?:mass|weight) of a gas "
                         rf"(?:with|that has) a density of ({_N} *g/l) at {_T} and {_P}",q):
        density,t,p = _get(m[1],"density"),_absolute(m[2]),_get(m[3],"pressure")
        return _select(c,"molar_mass","ideal gas M=density RT/P in g/mol",density*_R*t/p,
                       "molar",implicit="g/mol")
    if m := re.fullmatch(rf"determine the molecular weight of a gas if {_M} of it occupies {_V} at {_P} and "
                         rf"{_T}\. r=({_N}) l *- *atm/mol *- *°k",q):
        state = _State(_get(m[2],"volume"),_get(m[3],"pressure"),_absolute(m[4]))
        mw = _get(m[1],"mass")*float(m[5])*_ATM*state.t/(state.v*state.p)
        return _select(c,"molar_weight","ideal gas, measured mass divided by PV/RT",mw,"molar",implicit="g/mol")
    if m := re.fullmatch(rf"at standard conditions, it is found that {_M} of ({_GAS}) occupies {_V}\. "
                         rf"what is the density of \2 at {_T} and {_P}",q):
        s = _State(_get(m[3],"volume"),_ATM,_ZERO)
        vol = s.volume(_get(m[5],"pressure"),_absolute(m[4]))
        return _select(c,"density_stp","standard state 1 atm, 273.15 K; ideal density scales as P/T",
                       _get(m[1],"mass")/vol,"density",tolerance=.002)
    if m := re.fullmatch(rf"if {_M} of ({_GAS}) gas occupies {_V}, calculate the density of \2 gas in g per ml",q):
        return _select(c,"density","density=mass/volume",_get(m[1],"mass")/_get(m[3],"volume"),"density")
    if m := re.fullmatch(rf"the density of a gas is measured as ({_N} *g/l) at {_T} and {_P}\. what volume "
                         rf"will {_M} of this gas occupy under standard conditions",q):
        v = _get(m[4],"mass")/_get(m[1],"density")
        s = _State(v,_get(m[3],"pressure"),_absolute(m[2]))
        return _select(c,"stp_density","V1=m/density; ideal gas transferred to 1 atm and 273.15 K",
                       s.volume(_ATM,_ZERO),"volume",tolerance=.002)
    if m := re.fullmatch(rf"calculate the pressure exerted by ({_N}) mol (?:xe|he|ne|ar|kr|n_2|o_2) "
                         rf"when it is confined to {_V} at {_T}",q):
        p = float(m[1])*_R*_absolute(m[3])/_get(m[2],"volume")
        return _select(c,"gas_pressure","assume ideal gas P=nRT/V",p,"pressure")
    if m := re.fullmatch(rf"a vessel of volume {_V} contains ({_N}) mol (?:h_2|n_2|he|ar|ne|kr|xe) and "
                         rf"({_N}) mol (?:h_2|n_2|he|ar|ne|kr|xe) at {_T}\. calculate their total pressure",q):
        p = (float(m[2])+float(m[3]))*_R*_absolute(m[4])/_get(m[1],"volume")
        return _select(c,"total_pressure","nonreacting ideal gas mixture P=(n1+n2)RT/V",p,"pressure")
    if m := re.fullmatch(rf"a sealed, rigid container contains three gases: {_M} of ({_GAS}), {_M} of ({_GAS}), "
                         rf"and {_M} of ({_GAS})\. if the total pressure exerted by the gases is {_P}, "
                         rf"what is the partial pressure of the ({_GAS})",q):
        mols = {m[i+1]: _get(m[i],"mass")/_MASS[m[i+1]] for i in (1,3,5)}
        if len(mols)==3 and m[8] in mols:
            return _select(c,"partial_pressure","Dalton law, pressure multiplied by mole fraction",
                           _get(m[7],"pressure")*mols[m[8]]/sum(mols.values()),"pressure")
    if m := re.fullmatch(rf"a mixture of ({_GAS}) and ({_GAS}) gas is collected by displacement of water at "
                         rf"{_T} and {_P} pressure\. if the partial pressure of \1 is {_P}, what is the partial "
                         rf"pressure of \2\? \(vapor pressure of h_2o at \3={_P}\.\)",q):
        value = _get(m[4],"pressure")-_get(m[5],"pressure")-_get(m[6],"pressure")
        if len({m[1],m[2],"water vapor"})==3 and value>0:
            return _select(c,"wet_gas","Dalton law P2=Ptotal-P1-Pwater",value,"pressure")
    if m := re.fullmatch(rf"find the mass of air in a closed chamber measuring ({_N}) ft × ({_N}) ft × ({_N}) ft, "
                         rf"when the pressure is {_P} and the temperature is {_T}\. assume air to be an ideal gas",q):
        s = _State(math.prod(map(float,m.groups()[:3]))*_CUBIC_FOOT,_get(m[4],"pressure"),_absolute(m[5]))
        return _select(c,"room","dry ideal air at stated absolute pressure, M=28.965 g/mol",
                       s.moles*_MASS["air"],"mass",tolerance=.002)
    if m := re.fullmatch(rf"calculate the volume of a cylinder which contains {_M} of ({_GAS}) at {_T} and "
                         rf"({_N}) psig pressure\. assume atmospheric pressure to be ({_N}) *psia",q):
        p = (float(m[4])+float(m[5]))*_PSI
        value = _get(m[1],"mass")*_R*_absolute(m[3])/(_MASS[m[2]]*p)
        return _select(c,"gauge_volume","ideal gas V=mRT/(M Pabs); add gauge and atmospheric pressures",value,"volume")


def _calorimetry(q,c):
    if m := re.fullmatch(rf"(?:how many calories of heat are required to raise|how many btu are required to "
                         rf"raise the temperature of) {_M} of water from {_T} to {_T}",q):
        t1,t2 = _absolute(m[2]),_absolute(m[3])
        if _ZERO-1e-8 <= t1 < t2 <= _ZERO+100+1e-8:
            mass = _get(m[1],"mass")
            return _select(c,"water_heat","liquid water, specific heat 1 cal/(g K)",
                           4.184*mass*(t2-t1),"energy",tolerance=.001)
    if m := re.fullmatch(rf"how many cal of heat (?:must be added to|are required to raise) ({_N}) (g|l|kg) of "
                         rf"water (?:to raise the temperature of the water )?from {_T} to {_T}",q):
        t1,t2 = _absolute(m[3]),_absolute(m[4])
        if _ZERO <= t1 < t2 <= _ZERO+100:
            mass = float(m[1])*(1 if m[2]=="g" else 1000)
            return _select(c,"liquid_water","ρ=1 g/ml, c=1 cal/(g K)",4.184*mass*(t2-t1),"energy")
    if m := re.fullmatch(rf"calculate the quantity of heat required to raise the temperature of one gallon "
                         rf"of water \({_V}\) from ({_N})° to ({_N})°c",q):
        a,b = float(m[2]),float(m[3])
        if 0<=a<b<=100:
            return _select(c,"water_volume","ρ=1 kg/L, c=1 kcal/(kg K)",_get(m[1],"volume")*4184*(b-a),"energy")
    if m := re.fullmatch(rf"determine the quantity of heat required to convert {_M} of ice at 0°c to vapor at 100°c, "
                         rf"for water, heat of fusion=({_N}) cal/g, heat of vaporization=({_N}) cal/g, and "
                         rf"specific heat=({_N}) cal/g *-°c",q):
        latent,boil,heat = map(float,m.groups()[1:])
        return _select(c,"ice_vapor","sum fusion, sensible heat to boiling, and vaporization",
                       4.184*_get(m[1],"mass")*(latent+100*heat+boil),"energy")
    if m := re.fullmatch(rf"what weight of ice could be melted at 0°c by the heat liberated by condensing "
                         rf"{_M} of steam at 100°c to liquid\. heat of vaporization=({_N}) cal/g, heat of fusion=({_N}) cal/g",q):
        return _select(c,"latent","condensation only: m_ice=m_steam Lv/Lf",
                       _get(m[1],"mass")*float(m[2])/float(m[3]),"mass")
    if m := re.fullmatch(rf"{_M} of ice at 0°c is mixed with {_M} of water at ({_N})°c, what is the final "
                         rf"temperature after equilibrium has been established\? heat of fusion of h_2o=({_N}) "
                         rf"cal/g, specific heat=({_N}) cal/g-°c",q):
        ice,water = _get(m[1],"mass"),_get(m[2],"mass")
        t,latent,cp = map(float,m.groups()[2:])
        if t <= 100 and min(cp,latent)>0:
            final = max(0,(water*t-ice*latent/cp)/(ice+water))
            return _pick(c,"ice_mix","isolated mixture, residual ice pins final temperature at 0°C",final,
                         lambda x:_temp_match(x,_ZERO+final,"c"))
    if m := re.fullmatch(rf"{_M} of ice at 0°c is added to {_M} of water at ({_N})°c\. when the temperature of "
                         rf"the mixture is 0°c, what weight of ice is still present\? heat of fusion of h_2 *o=({_N}) *cal/g",q):
        ice,water = _get(m[1],"mass"),_get(m[2],"mass")
        remaining = ice-water*float(m[3])/float(m[4])
        if float(m[3])<=100 and remaining>=0:
            return _select(c,"ice_balance","liquid c=1 cal/(g K), remaining ice m-Q/Lf",remaining,"mass")
    if m := re.fullmatch(rf"{_M} of ([a-z]+) shot at a temperature of ({_N})°c are poured into a hole in a large "
                         rf"block of ice\. if the specific heat of \2 is ({_N}), how much ice is melted",q):
        melted = _get(m[1],"mass")*float(m[3])*float(m[4])/80
        return _select(c,"melting","assume ice at 0°C and Lf=80 cal/g; mcΔT/Lf",melted,"mass")
    if m := re.fullmatch(rf"([a-z]+|{_N}) kg of [a-z]+ \(c_v=({_N}) j/gm°k\.\) at {_T}\. are placed in "
                         rf"contact with ({_N}) kg of [a-z]+ \(c_v=({_N}) j/gm°k\.\) at {_T}\. if any transfer of "
                         r"energy to the surroundings is prevented, what will be the final temperature of the metals",q):
        a = (_WORDS[m[1]] if m[1].isalpha() else float(m[1]))*float(m[2])
        b = float(m[4])*float(m[5])
        if min(a,b)>0:
            t = (a*_absolute(m[3])+b*_absolute(m[6]))/(a+b)
            return _pick(c,"equilibrium","isolated metals, constant heat capacity weighted mean",t,
                         lambda s:_temp_match(s,t,"k"))
    if m := re.fullmatch(rf"calculate the heat transferred when ({_N} *(?:kj|j)) of work is done (on|by) a *system "
                         rf"consisting of {_N} mol of an ideal gas\. at constant temperature, \\deltae=0 for the "
                         r"expansion of an ideal gas",q):
        work = _get(m[1],"energy")
        return _select(c,"first_law","isothermal ideal gas ΔU=0, Q=-W_on",work*(-1 if m[2]=="on" else 1),"energy")
    if m := re.fullmatch(rf"determine the available energy that can be associated with a {_V} perfect vacuum and "
                         rf"its surroundings at a pressure of {_P} and at a temperature of {_T}",q):
        if _absolute(m[3])>0:
            value = _get(m[1],"volume")*_get(m[2],"pressure")
            return _select(c,"vacuum","empty rigid volume availability P0 V",value,"energy")


def infer(question: str, choices: tuple[str,...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question,str) or not 1<=len(question)<=450 or
            not isinstance(choices,tuple) or not 2<=len(choices)<=26 or
            not all(isinstance(x,str) and 1<=len(x)<=220 for x in choices)):
        return None
    if not re.search(r"gas|temperature|heat|pressure|thermometer|moles|\bice\b|water|kelvin|fahrenheit|boils|°",question,re.I):
        return None
    q = re.sub(r"^\d+\.\d+\([a-z]\) ", "", _clean(question))
    opts = tuple(map(_clean,choices))
    if not q or any(not x for x in opts):
        return None
    try:
        for solver in (_temperature,_changes,_state_law,_calorimetry):
            hit = solver(q,opts)
            if hit is not None:
                return hit
    except (ValueError, ArithmeticError, KeyError, IndexError):
        return None
    return None
