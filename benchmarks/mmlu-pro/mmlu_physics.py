"""Single-process textbook physics with dimensional and precision checks.

Only the declared question, not data source information, enters the rules.
Thermal models use Kelvin, joules and pascals. Work is positive *on* the
system. Each law records its operands and the assumptions it used.
"""
from __future__ import annotations

from math import cos, isclose, isfinite, log, pi, radians, sqrt
import re

_R = 8.31446261815324
_N = r"(?:[0-9]{1,10}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})"
_X = "(" + _N + ")"
_T = rf"(-?{_N}) *(K|°C)"
_P = _X + r" *(atm|bar|Torr|kPa|Pa)"
_V = _X + r" *(liters?|litres?|dm\^3|cm\^3|m\^3|mL|L)"
_M = _X + r" *(mol|moles?|mmol)"
_E = _X + r" *(J|kJ|MJ|cal)"
_MASS = {"hydrogen": 2.016, "helium": 4.003, "nitrogen": 28.014, "oxygen": 31.998,
         "neon": 20.180, "argon": 39.948, "carbon dioxide": 44.01}
_MONO = r"(?:helium|argon|neon|krypton|xenon|monatomic (?:ideal|perfect) gas)"
_PRE = re.compile(
    r"^Assume (?:that )?all gases are perfect (?:and that data refer to " + _N +
    r" K unless otherwise stated|unless stated otherwise)\. "
    r"(?:Note that 1 atm = 1\.013 25 bar\. )?"
    r"(?:Unless otherwise stated, thermo(?:chemical|dynamic) data are for " + _N + r" K\. )?"
    r"(?:[0-9]+\.[0-9]+(?:\([a-z]\))? )?")
_SCALES = {
    "atm": 101325, "bar": 100000, "Torr": 101325 / 760, "kPa": 1000, "Pa": 1,
    "liter": .001, "liters": .001, "litre": .001, "litres": .001,
    "L": .001, "mL": 1e-6, "dm^3": .001, "cm^3": 1e-6, "m^3": 1,
    "mol": 1, "mmol": .001, "mole": 1, "moles": 1,
    "J": 1, "kJ": 1000, "MJ": 1e6, "cal": 4.184, "kg": 1, "g": .001,
    "m": 1, "cm": .01, "mm": .001, "cm^2": 1e-4, "m^2": 1, "mm^2": 1e-6,
}
_ANSWERS = {
    "J": {"J": 1, "kJ": 1e3, "MJ": 1e6, "joules": 1, "Joules": 1, "ergs": 1e-7, "calories": 4.184},
    "J/K": {"JK^-1": 1, "J/K": 1, "kJK^-1": 1000, "kJ/K": 1000},
    "J/(mol K)": {"JK^-1mol^-1": 1, "Jmol^-1K^-1": 1, "J/(molK)": 1},
    "J/mol": {"Jmol^-1": 1, "J/mol": 1, "kJmol^-1": 1000, "kJ/mol": 1000},
    "K": {"K": 1}, "Pa": {u: _SCALES[u] for u in ("Pa", "kPa", "atm", "bar", "Torr")},
    "m^3": {u: _SCALES[u] for u in ("m^3", "L", "liters", "litres", "cm^3", "dm^3")},
    "g/mol": {"g/mol": 1, "gmol^-1": 1, "kgmol^-1": 1000, "g/mole": 1},
    "k": {"k": 1}, "ratio": {"": 1, "%": .01}, "V": {"volts": 1, "V": 1}, "W": {"W": 1, "hp": 746, "watts": 1, "kW": 1e3},
    "ohm": {"ohm": 1, "ohms": 1, "Ω": 1}, "A": {"amperes": 1, "amp": 1, "A": 1, "amps": 1},
    "F": {"F": 1, "µF": 1e-6, "microfarads": 1e-6}, "H": {"H": 1, "henry": 1, "henries": 1},
    "N": {"N": 1, "newtons": 1}, "Hz": {"Hz": 1, "cycles/sec": 1}, "s": {"s": 1, "sec": 1},
    "°C": {"°C": 1}, "C": {"C": 1, "mC": .001, "µC": 1e-6},
    "m": {"nm": 1e-9, "Å": 1e-10, "m": 1, "cm": .01, "meters": 1, "feet": .3048, "miles": 1609.344, "ft": .3048},
    "m/s": {"m/s": 1, "m/sec": 1, "ft/sec": .3048, "km/h": 1/3.6, "cm/s": .01},
    "m/s^2": {"m/s^2": 1, "m/sec^2": 1, "ftpersecpersec": .3048, "ft/sec^2": .3048},
}


def _normalize(s):
    s = s.replace("−", "-").replace("–", "-").replace("μ", "µ").replace("$", "")
    s = re.sub(r"\\(?:mathrm|operatorname|text)\s*\{~?([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", r"\1/\2", s)
    s = s.replace(r"\Delta", "Δ").replace(r"^{\circ}", "°").replace(r"\times", "×")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")").replace(r"\mu", "µ")
    s = re.sub(r"\^\{(-?\d+)\}", r"^\1", s)
    s = re.sub(r"(?<![\d,])(\d{1,3}),(\d{3})(?![,\d])", r"\1\2", s)
    return " ".join(s.split()).replace("° C", "°C").replace("°K", "K").replace("Δ ", "Δ")


def _si(m, i):
    x = float(m[i])
    if x <= 0:
        raise ValueError("nonpositive scale, magnitude or absolute state")
    return x * _SCALES[m[i+1]]


def _kelvin(m, i):
    t = float(m[i]) + (273.15 if m[i+1] == "°C" else 0)
    if t <= 0:
        raise ValueError("nonpositive absolute temperature")
    return t


def _valid(text, target, unit, implicit=False, rel_uncertainty=0, rounded_places=0):
    # Compare in the target dimension. Avoid 'closest choice wins' and
    # do not silently read a missing numerical entry as zero.
    options = _ANSWERS[unit]
    m = re.fullmatch(rf"([+-]?{_N})(?:(?: *× *10\^| 10\^|[eE])([+-]?\d{{1,2}}))? *(.*)", text.rstrip("."))
    if not m:
        return False
    suffix = m[3].replace(" ", "")
    scale = options.get(suffix)
    if scale is None:
        if suffix or (not implicit and float(m[1]) != 0):
            return False
        scale = 1
    scale *= 10.0**int(m[2] or 0)
    actual = float(m[1])*scale
    if not target:
        return actual == 0
    step = scale * 10**(-len(m[1].partition(".")[2]))
    # Integer trailing zeros need not be significant in textbook measurements.
    step *= 10**rounded_places
    return (isclose(actual, target, rel_tol=max(1e-12,rel_uncertainty))
            or abs(actual-target) <= min(abs(target)*.04, step*.50000001))


def _thermo(q):
    if m := re.fullmatch(
        rf"(?:Calculate|Find) the Carnot efficiency of (?:an? )?[a-z -]+? at {_T} and "
        rf"(?:discharges?|discharging|rejecting heat) at {_T}", q):
        h, c = _kelvin(m, 1), _kelvin(m, 3)
        if c <= h:
            return "carnot", f"1-{c}K/{h}K", 1-c/h, "ratio"
    if m := re.fullmatch(
        rf"Calculate (?:the change in entropy|ΔS) when {_E} of energy is transferred "
        rf"reversibly and isothermally as heat (to|from) a (?:large )?block of [a-z]+ at {_T}", q):
        heat = _si(m, 1)*(1 if m[3]=="to" else -1)
        t = _kelvin(m, 4)
        return "isothermal_heat", f"Qrev/T={heat}J/{t}K", heat/t, "J/K"
    if m := re.fullmatch(
        rf"The enthalpy of (vaporization|fusion) of ([a-z ]+?)(?: \([A-Za-z_0-9]+\))? is "
        rf"{_X} (k?J) mol\^-1 at its normal (boiling|melting) point of {_T}\. "
        rf"Calculate the entropy (change of the surroundings|of \1 of \2 at this temperature)", q):
        if (m[1]=="vaporization") == (m[5]=="boiling"):
            t = _kelvin(m, 6)
            heat = _si(m, 3)*(-1 if "surroundings" in m[8] else 1)
            return "phase_entropy", f"equilibrium, signed ΔH/T={heat}J/mol/{t}K", heat/t, "J/(mol K)"
    if m := re.fullmatch(
        rf"Calculate (ΔH|ΔS_tot) when two ([a-z]+) blocks, each of mass {_X} (kg|g), one at {_T}"
        rf" and the other at {_T}, are placed in contact in an isolated container\. "
        rf"The specific heat capacity of \2 is {_X} J K\^-1 g\^-1 and may be assumed constant "
        rf"over the temperature range involved", q):
        t1, t2, c = _kelvin(m, 5), _kelvin(m, 7), _si(m, 3)*1000*float(m[9])
        t = (t1+t2)/2
        if m[1]=="ΔH":
            return "thermal_contact", f"equal solid heat capacities, negligible pΔV, ΔH={c}*(2*{t}-{t1}-{t2})", 0, "J"
        return "thermal_entropy", f"C={c}J/K * ln({t}^2/({t1}*{t2}))", c*log(t*t/(t1*t2)), "J/K"
    if m := re.fullmatch(
        rf"The change in the Gibbs energy of a certain constant-pressure process was found to fit the expression "
        rf"ΔG / J=([+-]?{_N})([+-]{_N})\(T / K\)\. Calculate the value of (ΔS|ΔH) for the process", q):
        a, b = map(float,m.group(1,2))
        if m[3]=="ΔS":
            return "gibbs_slope", f"-dΔG/dT=-({b})", -b, "J/K"
        return "gibbs_intercept", f"ΔG-T*dΔG/dT={a}", a, "J"
    if m := re.fullmatch(
        rf"The fugacity coefficient of a (?:certain )?gas at {_T} and {_P} is {_X}\. "
        rf"Calculate the difference of its molar Gibbs energy from that of a perfect gas in the same state", q):
        t = _kelvin(m, 1)
        if _si(m, 3):
            return "fugacity", f"R*{t}K*ln({m[5]})", _R*t*log(float(m[5])), "J/mol"
    if m := re.fullmatch(
        rf"Calculate the change in (?:the molar Gibbs energy|chemical potential) of "
        rf"(?:a perfect gas|a[n]? ideal gas|[a-z]+ gas) when its pressure is (increased|decreased) "
        rf"isothermally from {_P} to {_P} at {_T}", q):
        p1, p2, t = _si(m, 2), _si(m, 4), _kelvin(m, 6)
        if (m[1]=="increased" and p2>p1) or (m[1]=="decreased" and p2<p1):
            return "isothermal_pressure", f"perfect gas, R*{t}K*ln({p2}Pa/{p1}Pa)", _R*t*log(p2/p1), "J/mol"
    if m := re.fullmatch(
        rf"(?:Calculate|Estimate) the change in (?:the )?Gibbs energy of "
        rf"(?:{_V} of (?:a liquid|water|ethanol|benzene)|{_X} g of [a-z]+ \(mass density {_X} g cm\^-3 ?\)) "
        rf"when the pressure(?: acting on it)? is increased(?: isothermally)? from {_P} to {_P}", q):
        v = _si(m,1) if m[1] else 1e-6*float(m[3])/float(m[4])
        p1, p2 = _si(m,5), _si(m,7)
        if p2>p1 and v:
            return "liquid_pressure", f"constant T,V: {v}m^3*({p2}-{p1})Pa", v*(p2-p1), "J"


def _gas(q):
    if m := re.fullmatch(
        rf"(?:Calculate|Find|What is) the (pressure|volume|temperature) of {_M} of (?:an )?ideal gas "
        rf"at (?:{_T} and (?:{_P}|{_V})|{_P} and {_V})",q):
        n = _si(m,2)
        if m[1]=="pressure" and m[8]:
            t, v = _kelvin(m,4), _si(m,8)
            return "ideal_pressure", f"p={n}*R*{t}/{v}", n*_R*t/v, "Pa"
        if m[1]=="volume" and m[6]:
            t, p = _kelvin(m,4), _si(m,6)
            return "ideal_volume", f"V={n}*R*{t}/{p}", n*_R*t/p, "m^3"
        if m[1]=="temperature" and m[10]:
            p, v = _si(m,10), _si(m,12)
            return "ideal_temperature", f"T={p}*{v}/({n}*R)", p*v/(n*_R), "K"
    if m := re.fullmatch(
        rf"Given that the average speed of an? ([A-Z_0-9]+) molecule is {_X} km/h at {_T}, what would you expect "
        rf"the average speed of an? ([A-Z_0-9]+) molecule to be at the same temperature",q):
        masses = {"O_2":32, "CO_2":44, "H_2":2, "N_2":28, "CH_4":16}
        if m[1] in masses and m[5] in masses and _kelvin(m,3):
            a, b, v = masses[m[1]], masses[m[5]], float(m[2])/3.6
            return "thermal_speed", f"fixed T: {v}m/s*sqrt({a}/{b})", v*sqrt(a/b), "m/s"
    if m := re.fullmatch(
        rf"The root mean square \(rms\) speed of ([a-z]+) \(([A-Za-z_0-9]+)\) at a fixed temperature, T, is "
        rf"{_X} m/sec\. What is the *rms *speed of ([a-z]+) \(([A-Za-z_0-9]+)\) at the same temperature",q):
        gases = {"oxygen":("O_2",32),"nitrogen":("N_2",28),"hydrogen":("H_2",2),"helium":("He",4)}
        if (m[1] in gases and m[4] in gases and m[2]==gases[m[1]][0] and m[5]==gases[m[4]][0]):
            a, b = gases[m[1]][1],gases[m[4]][1]
            return "thermal_speed", f"fixed T, integer molar masses: {m[3]}m/s*sqrt({a}/{b})", float(m[3])*sqrt(a/b), "m/s"

    if m := re.fullmatch(
        rf"What pressure is required to compress {_V} of (?:an? )?(?:ideal )?gas at {_P}"
        rf"(?:\.? pressure)? to {_V} at (?:a )?constant temperature", q):
        v1, p, v2 = _si(m,1), _si(m,3), _si(m,5)
        if v2<v1:
            return "boyle", f"fixed n,T: P2={p}Pa*{v1}/{v2}", p*v1/v2, "Pa"
    if m := re.fullmatch(
        rf"Under what conditions will a pure sample of an ideal gas not only exhibit a pressure of {_P} "
        rf"but also a concentration of {_M} liter\^-1", q):
        p, c = _si(m,1), _si(m,3)*1000
        return "gas_concentration", f"T={p}Pa/(R*{c}mol/m^3)", p/(_R*c), "K"
    if m := re.fullmatch(
        rf"The density of a gaseous compound was found to be {_X} kg m\^-3 at {_T} and {_P}\. "
        rf"What is the molar mass of the compound", q):
        d, t, p = float(m[1]), _kelvin(m,2), _si(m,4)
        if d:
            return "gas_density", f"ideal gas: 1000*{d}kg/m^3*R*{t}K/{p}Pa", 1000*d*_R*t/p, "g/mol"
    if m := re.fullmatch(
        rf"A sample consisting of {_M} of (?:diatomic |monatomic )?(?:perfect|ideal) gas "
        rf"(?:molecules|atoms) at {_T} is (compressed|expanded) reversibly and adiabatically "
        rf"until its temperature reaches {_T}\. Given that C_\{{V, m\}}={_X} J K\^-1 mol\^-1, "
        rf"calculate (ΔS|ΔH|ΔU|w|q)", q):
        n, t1, t2, cv, target = _si(m,1), _kelvin(m,3), _kelvin(m,6), float(m[8]), m[9]
        if not cv or t1==t2 or (t2>t1) != (m[5]=="compressed"):
            return None
        if target in ("q","ΔS"):
            return "isentropic", f"reversible adiabatic: {target}=0", 0, "J/K" if target=="ΔS" else "J"
        capacity = cv + (_R if target=="ΔH" else 0)
        return "adiabatic_energy", f"{target}={n}*{capacity}*({t2}-{t1})", n*capacity*(t2-t1), "J"
    if m := re.fullmatch(
        rf"Calculate the total change in entropy,? when a sample of ([a-z ]+) gas of mass {_X} (g|kg) "
        rf"at {_T} and {_P} (doubles|triples) its volume in an (isothermal|adiabatic) "
        rf"(reversible expansion|irreversible expansion against p_\{{ex\}}=0)", q):
        if _kelvin(m,4) and _si(m,6):
            if m[10]=="reversible expansion":
                return "reversible_total", "ΔS(system + surroundings)=0 for reversible process", 0, "J/K"
            if m[1] in _MASS:
                n, factor = _si(m,2)*1000/_MASS[m[1]], 2 if m[8]=="doubles" else 3
                return "free_expansion", f"perfect gas, p_ext=0: {n}mol*R*ln({factor})", n*_R*log(factor), "J/K"
    if m := re.fullmatch(
        rf"Consider a system consisting of {_M} [A-Za-z_0-9]+\(g\), initially at {_T} and {_P} and confined "
        rf"to a cylinder of cross-section {_X} (cm\^2|m\^2|mm\^2)\. It is allowed to expand adiabatically "
        rf"against an external pressure of {_P} until the piston has moved outwards through {_X} (cm|m|mm)\. "
        rf"Assume that [a-z ]+ may be considered a perfect gas with C_\{{V, m\}}={_X} J K\^-1 mol\^-1 "
        rf"and calculate (ΔU|ΔH|ΔT|ΔS|w|q)", q):
        n, t, p1, p2 = _si(m,1), _kelvin(m,3), _si(m,5), _si(m,9)
        dv, cv, key = _si(m,7)*_si(m,11), float(m[13]), m[14]
        work = -p2*dv
        dt, vol = work/(n*cv), n*_R*t/p1
        if t+dt<=0 or p2>=p1:
            return None
        ds = n*(cv*log((t+dt)/t) + _R*log((vol+dv)/vol))
        if ds < -1e-9:
            return None
        value, unit, relation = {
            "q": (0, "J", "adiabatic q=0"), "w": (work, "J", "w=-p_ext*ΔV"),
            "ΔU": (work, "J", "ΔU=w"), "ΔT": (dt, "K", "ΔT=w/(n*Cv)"),
            "ΔH": (n*(cv+_R)*dt, "J", "ΔH=n*(Cv+R)*ΔT"),
            "ΔS": (ds, "J/K", "ΔS=n*(Cv*ln(T2/T1)+R*ln(V2/V1))"),
        }[key]
        return "piston", (f"adiabatic, n={n},Cv={cv},T1={t},V1={vol},ΔV={dv},p_ext={p2}Pa,"
                          f"w={work},ΔT={dt}, {relation}"), value, unit
    if m := re.fullmatch(
        rf"Calculate ΔS \(for the system\) when the state of {_M} of perfect gas (?:atoms|molecules), "
        rf"for which C_\{{p, m\}}={_X}/{_X} R, is changed from {_T} and {_P} to {_T} and {_P}"
        rf"(?:\. How do you rationalize the sign of ΔS)?", q):
        n, cp = _si(m,1), _R*float(m[3])/float(m[4])
        tr, pr = _kelvin(m,9)/_kelvin(m,5), _si(m,11)/_si(m,7)
        if cp>_R:
            return "state_entropy", f"{n}*({cp}*ln({tr})-R*ln({pr}))", n*(cp*log(tr)-_R*log(pr)), "J/K"
    if m := re.fullmatch(
        rf"Calculate the molar entropy of a constant-(volume|pressure) sample of {_MONO} at {_T} "
        rf"given that it is {_X} J K\^-1 mol\^-1 at {_T}", q):
        c = _R*(1.5 if m[1]=="volume" else 2.5)
        s, tr = float(m[4]), _kelvin(m,2)/_kelvin(m,5)
        return "molar_entropy", f"ideal monatomic: {s}+{c}*ln({tr})", s+c*log(tr), "J/(mol K)"
    if m := re.fullmatch(
        rf"Calculate the final temperature of a sample of {_MONO} of mass {_X} (g|kg) that is "
        rf"(expanded|compressed) reversibly and adiabatically from {_V} at {_T} to {_V}", q):
        ratio, t = _si(m,4)/_si(m,8), _kelvin(m,6)
        if _si(m,1) and (ratio<1)==(m[3]=="expanded") and ratio!=1:
            return "adiabatic_volume", f"ideal monatomic, T2={t}*({ratio})^(2/3)", t*ratio**(2/3), "K"
    if m := re.fullmatch(
        rf"(?:One mole|{_N} moles?) of (?:an )?ideal gas at {_T} is (expanded|compressed) "
        rf"adiabatically and reversibly from {_X} to {_P}\. What is the final temperature of the gas, "
        rf"assuming C_V = \({_X}/{_X}\) R per mole", q):
        ratio, t = float(m[5])/float(m[4]), _kelvin(m,1)
        power = 1/(1+float(m[7])/float(m[8]))
        if (ratio<1)==(m[3]=="expanded") and ratio>0 and ratio!=1 and power<1:
            return "adiabatic_pressure", f"T2={t}*({ratio})^{power}", t*ratio**power, "K"
    if m := re.fullmatch(
        rf"When {_E} of energy is supplied as heat to {_M} [A-Za-z_0-9]+\(g\) at constant (pressure|volume), "
        rf"the temperature of the sample increases by {_X} K\. Calculate the molar heat capacit(?:ies|y) "
        rf"at constant (pressure|volume)(?: of the gas)?", q):
        heat, n, dt = _si(m,1), _si(m,3), float(m[6])
        delta = (int(m[7]=="pressure") - int(m[5]=="pressure"))*_R
        c = heat/(n*dt)+delta
        # Monatomic ideal gases without internal excitations independently
        # fix both capacities. A conflicting calorimetric measurement cannot
        # determine them without specifying losses or additional work.
        if re.search(r"\b(?:He|Ne|Ar|Kr|Xe)\(g\)",q):
            expected = (2.5 if m[7]=="pressure" else 1.5)*_R
            if not isclose(c,expected,rel_tol=.03):
                return None
        if c>0:
            return "molar_heat", f"ideal gas: {heat}/({n}*{dt})+({delta})", c, "J/(mol K)"
    if m := re.fullmatch(
        rf"A sample consisting of {_M} ([A-Za-z_0-9]+) occupies a fixed volume of {_V} at {_T}\. "
        rf"When it is supplied with {_E} of energy as heat its temperature increases to {_T}\. "
        rf"Assume that \3 is described by the van der Waals equation of state, and calculate (ΔU|w)", q):
        if _si(m,1) and _si(m,4) and _kelvin(m,10)>_kelvin(m,6):
            heat = _si(m,8)
            return "isochoric", f"only pV work, ΔV=0, w=0, ΔU={heat}J, target={m[12]}", heat if m[12]=="ΔU" else 0, "J"
    if m := re.fullmatch(
        rf"A sample of {_X} (?:kg|g) of [a-z]+ occupies {_V} at {_T}\. Calculate the work done when the gas "
        rf"expands isothermally against a constant external pressure of {_P} until its volume has increased by {_V}", q):
        if _si(m,2) and _kelvin(m,4):
            p, v = _si(m,6), _si(m,8)
            return "isobaric_work", f"work on gas=-{p}Pa*{v}m^3", -p*v, "J"
    if m := re.fullmatch(
        rf"Suppose that {_M} [A-Za-z_0-9]+ ?\(g\) occupies {_V} at {_T} and expands (?:isothermally )?to {_V}"
        rf"\. Calculate ΔG for the process", q):
        n, t, ratio = _si(m,1), _kelvin(m,5), _si(m,3)/_si(m,7)
        if ratio<1:
            return "isothermal_volume", f"assume perfect gas at fixed T: {n}*R*{t}*ln({ratio})", n*_R*t*log(ratio), "J"


def _circuits(q):
    if m := re.fullmatch(
        rf"The plates of a capacitor are charged to a potential difference of {_X} V\. "
        rf"If the capacitance is {_X} (F|mF|µF|nF), what is the charge on the (positive|negative) plate",q):
        c = float(m[2])*{"F":1,"mF":.001,"µF":1e-6,"nF":1e-9}[m[3]]
        v = float(m[1])*(1 if m[4]=="positive" else -1)
        return "stored_charge", f"Q={c}F*({v})V", c*v, "C"
    if m := re.fullmatch(
        rf"The electric flux through a (?:spherical|closed) surface is {_X} *× *10\^(-?[0-9]{{1,2}}) N "
        rf"\\cdot m\^2/C\. What is the net charge enclosed by the surface",q):
        flux = float(m[1])*10**int(m[2])
        return "gauss", f"Q=ε0*Φ, Φ={flux} N m²/C", 8.8541878128e-12*flux, "C"
    if m := re.fullmatch(
        rf"The magnitude of the electrostatic force between two identical ions that are separated by a distance "
        rf"of {_X} × 10\^(-?[0-9]{{1,2}}) m is {_X} × 10\^(-?[0-9]{{1,2}}) N\. What is the charge of each ion",q):
        d, f = float(m[1])*10**int(m[2]), float(m[3])*10**int(m[4])
        return "coulomb", f"vacuum, magnitude only: {d}*sqrt({f}/k_e)", d*sqrt(f/8.9875517923e9), "C"
    if m := re.fullmatch(
        rf"A certain precision {_X}-µF capacitor has very high resistance material used between its conducting "
        rf"surfaces\. The capacitor is charged to {_X} *V at t = 0 and disconnected from the source\. It is found "
        rf"that the vol-?tage drops to {_X} *V in {_X} hr\. Find the insulation resistance",q):
        c, v1, v2, h = map(float,m.groups())
        if v1>v2>0 and h>0:
            return "leakage", f"RC discharge: {h}*3600/({c}e-6*ln({v1}/{v2}))", h*3600/(c*1e-6*log(v1/v2)), "ohm"
    if m := re.fullmatch(
        rf"A {_X}-volt, {_X}-hertz, {_X}-hp, single-phase induction motor operates at an efficiency of {_X}% "
        rf"and a power factor of {_X}%\. What capacity should be placed in parallel with the motor so that "
        rf"the feeder supplying the motor will operate at unity power factor",q):
        v, f, hp, efficiency, pf = map(float,m.groups())
        if 0<efficiency<=100 and 0<pf<=100:
            qvar = 746*hp*100/efficiency*sqrt((100/pf)**2-1)
            return "power_compensation", f"lagging: Q={qvar}, C=Q/(2π*{f}*{v}²)", qvar/(2*pi*f*v*v), "F"
    if m := re.fullmatch(
        rf"A [a-z]+ wire has a resistance of {_X} ohms at {_X}°C and a temperature coefficient of resistance of "
        rf"{_X}/C° ?\. To what temperature must the wire be raised to (double|triple) the resistance",q):
        if float(m[1])>0:
            t, a, diff = float(m[2]),float(m[3]),1 if m[4]=="double" else 2
            return "resistance_temperature", f"linear T={t}+{diff}/{a}", t+diff/a,"°C"
    if m := re.fullmatch(
        rf"How much heat is produced in {_X} minutes by an electric (?:iron|heater) which draws {_X} amperes "
        rf"from a {_X}-volt line",q):
        minutes, i, v = map(float,m.groups())
        return "joule_heating", f"resistive: {i}A*{v}V*{minutes}min*60", i*v*minutes*60,"J"

    if m := re.fullmatch(
        rf"(?:An electric (?:iron|heater|toaster) with a resistance of {_X} ohms is connected to a {_X}[- ]volt line\. "
        rf"What power is being used|The field winding of a [a-z ]+ motor has a resistance of {_X} ohms, and the "
        rf"voltage applied to it is {_X} volts\. What is the amount of power expended in the field excitation)",q):
        r, v = (float(x) for x in m.groups() if x)
        return "resistive_power", f"resistive load P={v}^2/{r}", v*v/r, "W"
    if m := re.fullmatch(
        rf"What is the resistance of an electric [a-z]+ if it takes a current of {_X} amperes when connected to "
        rf"a {_X} *-? *volt circuit",q):
        i, v = map(float, m.groups())
        return "ohmic_resistance", f"R={v}V/{i}A", v/i, "ohm"
    if m := re.fullmatch(
        rf"What voltage will send a current of {_X} amperes through a [a-z ]+ circuit if the resistance "
        rf"of the circuit is {_X} ohms",q):
        i, r = map(float, m.groups())
        return "ohmic_voltage", f"V={i}A*{r}Ω", i*r, "V"
    if m := re.fullmatch(rf"A {_X} (kilo)?watt generator delivers {_X} amperes\. "
                         r"At what potential difference does the generator operate", q):
        p, i = float(m[1])*(1000 if m[2] else 1), float(m[3])
        return "generator", f"unity power factor: V={p}W/{i}A", p/i, "V"
    if m := re.fullmatch(
        rf"A coil of {_X} ohms (?:inductive|capacitive) reactance in series with a resistance of {_X} ohms "
        rf"is connected to an (?:a-c|AC) line of {_X} volts\. What will be the current through the circuit", q):
        x, r, v = map(float, m.groups())
        return "impedance", f"I={v}/sqrt({r}^2+{x}^2)", v/sqrt(x*x+r*r), "A"
    if m := re.fullmatch(
        rf"Calculate the self-inductance of a coil if a rate of change of current of {_X} amperes per second "
        rf"produces a back *emf *of {_X} volts", q):
        di, emf = map(float, m.groups())
        return "inductance", f"L=abs(emf)/(dI/dt)={emf}/{di}", emf/di, "H"
    if m := re.fullmatch(
        rf"A capacitor is found to offer {_X} ohms of capacitive reactance when connected in a {_X}[- ]"
        rf"(?:cps|Hz) circuit\. What is its capacitance", q):
        x, f = map(float, m.groups())
        return "capacitance", f"C=1/(2π*{f}Hz*{x}Ω)", 1/(2*pi*f*x), "F"
    if m := re.fullmatch(
        rf"What is the inductive reactance of a coil of {_X} *(milli)?henries inductance when it is "
        rf"connected to a {_X} (?:cycle|Hz) line",q):
        l, f = float(m[1])*(.001 if m[2] else 1), float(m[3])
        return "reactance", f"X=2π*{f}Hz*{l}H", 2*pi*f*l, "ohm"
    if m := re.fullmatch(
        rf"How much work is required to charge a {_X} *(µF|F|mF|nF) capacitor to a potential difference of {_X} V",q):
        c = float(m[1])*{"F":1,"µF":1e-6,"mF":1e-3,"nF":1e-9}[m[2]]
        v = float(m[3])
        return "capacitor_work", f"initially empty: {c}F*({v}V)^2/2", c*v*v/2, "J"
    if m := re.fullmatch(
        rf"What is the power factor of a circuit if the following meter readings prevail\? Ammeter reads {_X} amperes, "
        rf"volt-?meter reads {_X} volts, and wattmeter reads {_X} watts",q):
        i, v, p = map(float,m.groups())
        if p<=v*i:
            return "power_factor", f"RMS: {p}W/({v}V*{i}A)", p/(v*i), "ratio"
    if m := re.fullmatch(
        rf"A ([a-z]+) (?:coil|wire) has a resistance of {_X} ohms at {_X}°C\. What is its resistance at {_X}°C "
        rf"if the temperature coefficient of resistivity for \1 is {_X} ohm per ohm per degree centigrade",q):
        r, t, u, a = map(float,m.group(2,3,4,5))
        return "temperature_resistance", f"linear: R={r}*(1+{a}*({u}-{t}))", r*(1+a*(u-t)), "ohm"
    if m := re.fullmatch(
        rf"(?:A {_X}-hp motor takes {_X} kilowatts at full load|A dc motor requires {_X} kilowatts to enable it to "
        rf"supply its full capacity of {_X} horsepower to its pulley)\. What is its (?:full-load )?efficiency",q):
        output, inp = float(m[1] or m[4])*746, float(m[2] or m[3])*1000
        if output<=inp:
            return "motor_efficiency", f"1 hp≈746W, {output}W/{inp}W", output/inp, "ratio"
    if m := re.fullmatch(rf"A step (up|down) chopper has input voltage {_X} V and output voltage {_X} V\. "
                         rf"The value of duty cycle is",q):
        vi, vo = float(m[2]), float(m[3])
        boost = m[1]=="up"
        duty = 1-vi/vo if boost else vo/vi
        if 0<=duty<=1:
            return "duty_cycle", f"ideal continuous {m[1]} converter: Vi={vi}V,Vo={vo}V", duty, "ratio"
    if m := re.fullmatch(
        rf"([A-Za-z]+|[1-9][0-9]?) resistances of ((?:{_N}, ){{1,18}}{_N},? and {_N}) ohms are connected "
        rf"in (series|parallel)\. Calculate the (?:joint|total|equivalent) resistance",q):
        count = "zero one two three four five six seven eight nine ten".split()
        n = int(m[1]) if m[1].isdigit() else count.index(m[1].lower())
        values = [float(x) for x in re.findall(_N,m[2])]
        if min(values)>0 and n==len(values):
            val = sum(values) if m[3]=="series" else 1/sum(1/x for x in values)
            return "resistors", f"{m[3]} resistors, ohms={values}", val, "ohm"


def _motion(q):
    if m := re.fullmatch(
        rf"Suppose that {_X} J of work is needed to stretch a spring from its natural length of {_X} cm to a length "
        rf"of {_X} cm\. How far beyond its natural length will a force of {_X} N keep the spring stretched",q):
        work, l0, l1, force = map(float,m.groups())
        if l1>l0:
            k = 2*work/((l1-l0)/100)**2
            return "spring_displacement", f"Hooke: x={force}N/({k}N/m)", force/k, "m"
    if m := re.fullmatch(
        r"A spring of force constant k is stretched a certain distance\. It takes (twice|three times|four times) "
        r"as much work to stretch a second spring by (half|twice|three times) this distance\. "
        r"The force constant of the second spring is",q):
        scale = {"half":.5,"twice":2,"three times":3,"four times":4}
        p, x = scale[m[1]], scale[m[2]]
        return "spring_ratio",f"k2/k1=(W2/W1)/(x2/x1)^2={p}/{x}^2",p/x**2,"k"
    if m := re.fullmatch(
        rf"How much work is done in joules when a mass of {_X} kilograms is raised a height of {_X} meters", q):
        mass, h = map(float,m.groups())
        return "lifting",f"g=9.8m/s²: {mass}kg*9.8*{h}m", mass*9.8*h, "J"
    if m := re.fullmatch(
        rf"How much work in joules is done when a mass of {_X} kilograms is dragged a distance of {_X} meters "
        rf"if the coefficient of sliding friction is {_X}",q):
        mass, d, mu = map(float,m.groups())
        return "sliding",f"horizontal constant speed: {mass}kg*9.8*{mu}*{d}m",mass*9.8*mu*d,"J"
    if m := re.fullmatch(
        rf"The force required to start a mass of {_X} kilograms moving over a rough surface is {_X} (?:Nt|N)\. "
        rf"What is the coefficient of starting friction",q):
        mass, f = map(float,m.groups())
        return "starting_friction", f"horizontal: {f}N/({mass}kg*9.8)",f/(9.8*mass),"ratio"
    if m := re.fullmatch(
        rf"A flywheel has a mass of {_X} kg and a radius of gyration of {_X} m\. If it turns at a rate of "
        rf"{_X} rev/sec, what is *its rotational kinetic energy",q):
        mass, r, f = map(float,m.groups())
        return "rotation",f"0.5*{mass}kg*({r}m*2π*{f}Hz)^2",.5*mass*(r*2*pi*f)**2,"J"
    if m := re.fullmatch(
        rf"A robotic lander with an earth weight of {_N} N is sent to [A-Za-z]+, which has radius R_[A-Za-z]="
        rf"{_X} × 10\^([0-9]{{1,2}}) m and mass m_[A-Za-z]={_X} × 10\^([0-9]{{1,2}}) kg\. "
        rf"Find the acceleration there due to gravity\. \(Unit: m/s\^2\)",q):
        r, mass = float(m[1])*10**int(m[2]), float(m[3])*10**int(m[4])
        return "surface_gravity", f"spherical planet, G*{mass}kg/({r}m)^2",6.67430e-11*mass/r**2,"m/s^2"
    if m := re.fullmatch(
        r"A newly discovered planet has (twice|half|three times) the density of the earth, but the acceleration "
        r"due to gravity on its surface is exactly the same as on the surface of the earth\. What is its radius",q):
        factor = {"twice":2, "half":.5,"three times":3}[m[1]]
        return "surface_density",f"g proportional to mean density * R, R_eq≈6378km/{factor}",6378000/factor,"m"
    if m := re.fullmatch(
        r"At what distance from the center of the earth does the acceleration due to gravity have "
        r"one (half|third|quarter) of the value that it has on the surface of the earth",q):
        factor = {"half":2, "third":3,"quarter":4}[m[1]]
        return "earth_orbit",f"outside spherical Earth: R_eq≈6378km*sqrt({factor})",6378000*sqrt(factor),"m"
    if m := re.fullmatch(
        rf"Compute the speed of sound in the ([a-z]+) rails of a rail road track\. The weight density of \1 is "
        rf"{_X} lb/ft\^3, and Young's modulus for \1 is {_X} (?:x|×) 10\^([0-9]) lb/in\^2", q):
        weight, E = float(m[2]),float(m[3])*10**int(m[4])
        return "elastic_speed",f"rod: sqrt({E}*144*32.174/{weight}) ft/s",sqrt(E*144*32.174/weight)*.3048,"m/s"

    if m := re.fullmatch(
        rf"What is the gravitational force on a person whose mass is {_X} kg when (?:he|she) is sitting in "
        rf"an automobile that accelerates at {_N} m/s\^2",q):
        return "weight", f"actual weight at g≈9.8: {m[1]}*9.8", float(m[1])*9.8, "N"
    if m := re.fullmatch(
        rf'It has been suggested that the time required for light to travel {_X} (m|mm|cm) be used as a unit of '
        rf'time called the "jiffy"\. How many seconds correspond to one jiffy\? The speed of light is about '
        rf'{_X} × 10\^([0-9]{{1,2}}) m/sec',q):
        d, speed = _si(m,1), float(m[3])*10**int(m[4])
        return "light_time", f"1 jiffy={d}m/{speed}m/s", d/speed, "s"
    if m := re.fullmatch(
        rf"(?:What is|Determine) the de Broglie wavelength of an electron (?:\(mass = {_X} × 10\^(-?[0-9]{{1,2}}) g\) "
        rf"having|with) a kinetic *energy of {_X} *eV",q):
        mass = float(m[1])*10**(int(m[2])-3) if m[1] else 9.1093837e-31
        e = float(m[3])*1.602176634e-19
        if 0<e<.001*mass*299792458**2:
            return "electron_wave", f"nonrelativistic h/sqrt(2*{mass}*{e})",6.62607015e-34/sqrt(2*mass*e),"m"
    if m := re.fullmatch(
        rf"Calculate the de Broglie wavelength of an electron moving at 1/{_X}th the speed of light\. "
        rf"\(At this speed, the relativistic correction to the mass is negligible\.\)",q):
        v = 299792458/float(m[1])
        if v<1e7:
            return "electron_wave", f"nonrelativistic h/(m_e*{v})",6.62607015e-34/(9.1093837e-31*v),"m"

    if m := re.fullmatch(
        rf"Calculate the work needed for a {_X} kg (?:person|hiker|climber) to climb through {_X} m on "
        rf"the surface of the (Moon|Earth)(?: \(g={_X} m s\^-2\))?",q):
        mass, h = float(m[1]),float(m[2])
        g = float(m[4]) if m[4] else {"Earth":9.81,"Moon":1.62}[m[3]]
        return "gravitational_work", f"constant g: {mass}kg*{g}m/s²*{h}m", mass*g*h, "J"
    if m := re.fullmatch(
        rf"A force of {_X} N is required to maintain a spring stretched from its natural length of {_X} cm to a "
        rf"length of {_X} cm\. How much work is done in stretching the spring from {_X} cm to {_X} cm",q):
        f, x, x1, a, b = map(float,m.groups())
        if x1>x and b>a>=x:
            k = f*100/(x1-x)
            return "spring", f"Hooke: k={k}N/m, x1={(a-x)/100},x2={(b-x)/100}", k*((b-x)**2-(a-x)**2)/20000, "J"
    if m := re.fullmatch(
        rf"What is the resultant force on a body of mass {_X} kg when its ac-?celeration is {_X} m/s(?:ec)?\^2",q):
        mass, a = map(float,m.groups())
        return "net_force", f"Fnet={mass}kg*{a}m/s²", mass*a, "N"
    if m := re.fullmatch(
        rf"A {_X}[- ]N force at an angle {_X}° (?:above|below) the horizontal has a (horizontal|vertical) component of about",q):
        f, theta = float(m[1]),float(m[2])
        if 0<=theta<=90 and m[3]=="horizontal":
            return "force_component", f"{f}N*cos({theta}°)", f*cos(radians(theta)), "N"
    if m := re.fullmatch(
        rf"A horizontal force of {_X} N is required to maintain a velocity of {_X} m/s(?:ec)? for a box of mass "
        rf"{_N} kg sliding over a certain rough surface\. How much work is done by the force in {_X} (min|s)",q):
        force, speed, t = float(m[1]), float(m[2]), float(m[3])*(60 if m[4]=="min" else 1)
        return "force_work", f"parallel: {force}N*{speed}m/s*{t}s", force*speed*t, "J"
    if m := re.fullmatch(
        rf"If a [a-z ]+ travels at a speed of {_X} (miles per hour|km/h|m/s) for {_X} (hours?|seconds?), "
        rf"how far will it travel",q):
        speed = float(m[1])*{"miles per hour":.44704,"km/h":1/3.6,"m/s":1}[m[2]]
        time = float(m[3])*(3600 if m[4].startswith("hour") else 1)
        return "travel", f"constant speed: {speed}m/s*{time}s", time*speed, "m"
    if m := re.fullmatch(
        rf"A ([a-z]+) starts from rest and uniformly accelerates to a final speed of {_X} m/s in a time of {_X} s\. "
        rf"How far does the \1 travel during this time",q):
        v, t = float(m[2]),float(m[3])
        if t:
            return "uniform_distance", f"average speed: ({v}m/s+0)*{t}s/2", v*t/2, "m"
    if m := re.fullmatch(
        rf"A [a-z]+ starts from rest and reaches a speed of {_X} (miles per hour|m/s) in {_X} seconds\. "
        rf"What is its (?:average )?acceleration",q):
        v = float(m[1])*(.44704 if m[2]=="miles per hour" else 1)
        t = float(m[3])
        return "average_acceleration", f"average Δv/Δt={v}m/s/{t}s", v/t, "m/s^2"
    if m := re.fullmatch(
        rf"A ([a-z]+) is thrown horizontally with an initial speed of {_X} m/s from a bridge\. "
        rf"(?:Find the \1's total speed when it enters the water {_X} seconds later, assuming that air resistance is negligible"
        rf"|Assuming that air resistance is negligible, how long would it take the \1 to strike the water {_X} m below the bridge)",q):
        if m[3]:
            v, t = float(m[2]),float(m[3])
            return "horizontal_speed", f"g≈9.81: sqrt({v}²+(9.81*{t})²)", sqrt(v*v+(9.81*t)**2), "m/s"
        return "vertical_fall", f"g≈9.81: sqrt(2*{m[4]}/9.81)", sqrt(2*float(m[4])/9.81), "s"
    if m := re.fullmatch(
        rf"If we project a body upward with speed {_X} (cm/s|m/s), how high will it rise",q):
        v = float(m[1])*(.01 if m[2]=="cm/s" else 1)
        return "upward_height", f"no drag: {v}²/(2*9.81)", v*v/(2*9.81), "m"
    if m := re.fullmatch(
        rf"If the frequency of an oscillating source [a-z ]+ is {_X} Hz, what is the speed of the wave "
        rf"if the wavelength is (?:observed to be )?{_X} m",q):
        f, wavelength = map(float,m.groups())
        return "wave", f"v={f}Hz*{wavelength}m", f*wavelength, "m/s"
    if m := re.fullmatch(
        rf"An organ pipe, closed at one end and open at the other, is designed to have a fundamental frequency of "
        rf"[A-G] \({_X} Hz\)\. What is the frequency of the next higher harmonic for this pipe",q):
        return "pipe", f"odd modes: 3*{m[1]}Hz", 3*float(m[1]), "Hz"
    if m := re.fullmatch(
        rf"Calculate the de Broglie [Ww]avelength of a [a-z ]+ of mass {_X} (g|kg) traveling {_X} m/s in meters",q):
        mass, v = _si(m,1),float(m[3])
        if v<1e6:
            return "matter_wave", f"nonrelativistic: h/({mass}kg*{v}m/s)", 6.62607015e-34/(mass*v), "m"


def _paired(q):
    if m := re.fullmatch(
        rf"Calculate the kinetic energy of an automobile weighing {_X} pounds and moving at a speed of "
        rf"{_X} miles per hour\. Record your answer in \(a\) Joules and \(b\) ergs",q):
        mass, v = float(m[1])*.45359237, float(m[2])*.44704
        e = mass*v*v/2
        return "kinetic_energy",f"E={mass}kg*({v}m/s)^2/2",e,"J",e,"J"
    if m := re.fullmatch(
        rf"A mass of {_X} kilograms is pushed along the floor at a constant rate of {_X} m/sec\. If the "
        rf"coefficient of sliding friction is {_X}, at what rate is work being done in watts, in horsepower",q):
        mass, v, mu = map(float,m.groups())
        p = mass*9.8*v*mu
        return "sliding_power",f"horizontal P={mass}kg*9.8*{mu}*{v}m/s",p,"W",p,"W"
    if m := re.fullmatch(
        rf"\(a\) Find the value of an inductor which carries {_X} A\.? of current and in which {_X} J of energy "
        rf"is stored\. \(b\) Find the value of a capacitor with {_X} volts across it, in which {_X} J of energy is stored",q):
        i, e1, v, e2 = map(float,m.groups())
        return "stored_energy",f"L=2*{e1}/{i}²,C=2*{e2}/{v}²",2*e1/i**2,"H",2*e2/v**2,"F"


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    """Resolve one physical law and a unique dimensionally correct value."""
    if (not isinstance(question,str) or len(question)>900 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or any(not isinstance(s,str) or not s.strip() or len(s)>140 for s in choices)):
        return None
    if not re.search(r"[0-9]", question) and not question.startswith((
            "A spring of force constant ", "A newly discovered planet ", "At what distance from the center ")):
        return None
    q = _PRE.sub("",_normalize(question)).rstrip("?. ")
    try:
        if pair := _paired(q):
            law, derivation, x, u, y, v = pair
            pairs = [_normalize(s).partition(",") for s in choices]
            def valid_pair(a,b):
                if law=="kinetic_energy" and not (a.endswith("Joules") and b.endswith("ergs")):
                    return False
                if law=="sliding_power" and not (a.endswith("watts") and b.endswith("hp")):
                    return False
                return _valid(a,x,u) and _valid(b,y,v)
            hits = [k for k,(a,sep,b) in enumerate(pairs) if sep and valid_pair(a.strip(),b.strip())]
            if len(hits)==1:
                return hits[0],"physics_"+law,derivation,f"{x} {u}, {y} {v}"
            return None
        laws = [x for fn in (_thermo,_gas,_circuits,_motion) if (x:=fn(q)) is not None]
        if len(laws)!=1:
            return None
        name, derivation, answer, unit = laws[0]
        if not isfinite(answer):
            return None
        # Small variations in rounded constants are allowed only within the
        # stated bounds, and never resolve ties between admissible values.
        strings = [_normalize(s) for s in choices]
        if name=="light_time":
            strings = [s.removeprefix("1 jiffy = ") for s in strings]
        uncertainty = {"resistance_temperature":.003, "thermal_entropy":.002,
                       "electron_wave":.001,
                       "thermal_speed":.003}.get(name,0)
        integer_places = [re.fullmatch(r"[+-]?(\d+) *(?:[A-Za-z ]+|%)?(?:/s)?", s) for s in strings]
        rounded_places = 0
        if all(integer_places):
            rounded_places = min((len(m[1])-len(m[1].rstrip("0")) for m in integer_places if int(m[1])), default=0)
        hits = [i for i,s in enumerate(strings)
                if _valid(s, answer, unit, name in {"matter_wave","gauss","surface_gravity"}, uncertainty,rounded_places)]
        if len(hits)==1:
            return hits[0],"physics_"+name,derivation,f"{answer:.12g} {unit}"
    except (ValueError,ArithmeticError):
        return None
    return None
