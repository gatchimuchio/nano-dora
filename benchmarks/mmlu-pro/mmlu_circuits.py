# SPDX-License-Identifier: Apache-2.0
"""Ideal lumped circuits and steady-state textbook electrical quantities.

Only explicit scalar measurements or complete ordered outputs are accepted.
All conversions use SI, preserving the distinction between milli and mega.
Assumptions (e.g. ideal elements or RMS currents) are recorded with the result.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction as F


_NUM = r"(?:[0-9]{1,12}(?:\.[0-9]{1,12})?|\.[0-9]{1,12})"
_VAL = rf"(?:{_NUM} ?\* ?10\^-?\d{{1,2}}|10\^-?\d{{1,2}}|{_NUM}|\(\d{{1,8}}/\d{{1,8}}\))"
_PREFIX = {"p": -12, "n": -9, "u": -6, "m": -3, "": 0, "k": 3, "mega": 6}
_UNITS = {"ohm": "ohm", "a": "a", "v": "v", "w": "w", "j": "j", "c": "c",
          "f": "f", "h": "h", "hz": "hz", "t": "t", "wb": "wb", "va": "va"}
_OTHER = {"sec": ("s", 1), "s": ("s", 1), "min": ("s", 60), "hr": ("s", 3600),
          "hp": ("w", 746), "cal": ("j", F("4.184")), "kw-hr": ("j", 3600000),
          "mm": ("m", F("0.001")), "cm": ("m", F("0.01")), "m": ("m", 1),
          "cents": ("dollar", F("0.01")), "dollar": ("dollar", 1),
          "rpm": ("rpm", 1), "percent": ("ratio", F("0.01")), "%": ("ratio", F("0.01"))}
_SYMBOL = r"(?:mega|[pnumk])?(?:ohm|va|hz|wb|[avwjcfht])"
_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
          "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12}
_MULT = {"doubled": F(2), "tripled": F(3), "halved": F(1, 2), "quadrupled": F(4)}
_SPELLING = {
    "ohms": "ohm", "volt": "v", "volts": "v", "amp": "a", "amps": "a",
    "ampere": "a", "amperes": "a", "joules": "j", "joule": "j", "watt": "w",
    "watts": "w", "microfarad": "uf", "microfarads": "uf", "henry": "h",
    "henries": "h", "farads": "f", "farad": "f", "megahertz": "megahz",
    "seconds": "sec", "minutes": "min", "hours": "hr", "hour": "hr",
    "coulomb": "c", "coulombs": "c", "coul": "c", "millicoulombs": "mc",
    "kilowatt-hour": "kw-hr", "kilowatt-hours": "kw-hr",
}
_ALIAS = re.compile(r"(?<![a-z])(?:" + "|".join(map(re.escape, _SPELLING)) + r")(?![a-z])")


def _clean(s):
    s = re.sub(r"\\mathrm\{~?([a-zA-Z]+)\}", r"\1", s)
    s = s.replace(r"\Omega", "Ω").replace("Ω", "Ω")
    s = re.sub(r"(?<![a-zA-Z])M(?=Hz|W\b|V(?:A)?\b|A\b|Ω|ohms?\b|F\b|H\b)", "mega", s)
    s = s.replace(r"\times", "*").replace("×", "*").replace("Ω", "ohm")
    s = s.replace(r"\mu", "u").replace("μ", "u").replace("µ", "u").replace("−", "-").replace("–", "-")
    s = re.sub(r"\^\{(-?\d+)\}", r"^\1", s)
    s = re.sub(r"(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])", lambda m: m[0].replace(",", ""), s)
    s = s.lower().replace("$", "").replace("re-sistor", "resistor")
    s = s.replace("henryis ", "henry is ").replace("mhat ", "mh at ").replace("ufcapacitor", "uf capacitor")
    s = s.replace("ofthe ", "of the ").replace("thecoil", "the coil").replace("magneticflux", "magnetic flux")
    s = re.sub(r"\s*=\s*", "=", s)
    return " ".join(_ALIAS.sub(lambda m: _SPELLING[m[0]], s).split()).removesuffix("?").removesuffix(".").strip()


def _scalar(s):
    s = s.replace(" ", "")
    if not re.fullmatch(_VAL, s):
        raise ValueError
    if "^" in s:
        a, _, b = s.partition("10^")
        return F(a.removesuffix("*") or 1)*F(10)**int(b)
    return F(s.removeprefix("(").removesuffix(")"))


def _unit(s):
    if s in _OTHER:
        return _OTHER[s]
    m = re.fullmatch(r"(mega|[pnumk]?)(ohm|va|hz|wb|[avwjcfht])", s)
    if not m:
        raise ValueError
    return _UNITS[m[2]], F(10)**_PREFIX[m[1]]


def _quantity(s, dimension):
    m = re.fullmatch(rf"({_VAL}) *-? *([a-z%-]+)", s)
    if not m:
        raise ValueError
    kind, scale = _unit(m[2])
    if kind != dimension:
        raise ValueError
    return _scalar(m[1])*scale


def _same(got, expected, tolerance):
    if isinstance(expected, tuple):
        return (isinstance(got, tuple) and len(got) == len(expected)
                and all(_same(x, y, tolerance) for x, y in zip(got, expected)))
    if tolerance:
        return math.isclose(got, expected, rel_tol=tolerance, abs_tol=0)
    return got == expected


def _choose(c, tag, trace, value, measure, tolerance=0):
    positions = []
    for i, s in enumerate(c):
        try:
            v = _quantity(s, measure) if isinstance(measure, str) else measure(s)
            if _same(v, value, tolerance):
                positions.append(i)
        except (ValueError, ArithmeticError):
            continue
    if len(positions) == 1:
        note = f"; relative tolerance {tolerance:g}" if tolerance else ""
        return positions[0], "circuits_" + tag, trace + note, str(value)


def _literal_count(s):
    return int(s) if s.isdecimal() else _WORDS[s]


def _direct(q, c):
    # All element values in each bank are read and counted before combining.
    if m := re.fullmatch(r"([a-z]+|\d+) (resistances|resistors|capacitors|inductors) of ([0-9., ]+(?:and [0-9.]+)?) "
                         rf"({_SYMBOL}) are connected in (parallel|series)\. (?:find|calculate|determine) "
                         r"the (?:equivalent|joint|total) (resistance|capacitance|inductance)", q):
        n = _literal_count(m[1])
        kind = {"resistances": "ohm", "resistors": "ohm", "capacitors": "f", "inductors": "h"}[m[2]]
        want = {"resistance": "ohm", "capacitance": "f", "inductance": "h"}[m[6]]
        xs = [_quantity(v+" "+m[4], kind) for v in re.split(r", (?:and )?| and ", m[3])]
        if not (kind == want and 2 <= n == len(xs) <= 30 and min(xs) > 0):
            return None
        reciprocal = (m[5] == "parallel") != (kind == "f")
        ans = 1/sum(1/x for x in xs) if reciprocal else sum(xs)
        trace = "reciprocal sum" if reciprocal else "sum"
        return _choose(c, "bank", f"{n} ideal uncoupled {m[2]} in {m[5]}: {trace}", ans, kind, .002)
    if m := re.fullmatch(rf"find the current through (?:the filament of a light bulb|a resistor|a lamp) with a "
                         rf"resistance of ({_VAL}) ohm when a voltage of ({_VAL}) v is applied to the (?:lamp|resistor|bulb)", q):
        r, u = map(_scalar, m.groups())
        return _choose(c, "ohm", f"constant resistance I={u}/{r} A", u/r, "a")
    if m := re.fullmatch(rf"a ({_VAL}-? *{_SYMBOL}) resistor carries ({_VAL} *{_SYMBOL})\. the voltage across the resistor is", q):
        r, i = _quantity(m[1], "ohm"), _quantity(m[2], "a")
        return _choose(c, "voltage", f"V=IR={i}*{r} V", r*i, "v")
    if m := re.fullmatch(rf"the difference of potential v_1 between the terminals of a resistor is ({_VAL}) v when "
                         rf"there is a current i_1 of ({_VAL}) a in the resistor\. what current will be maintained "
                         rf"in the resistor if the difference of potential is (increased|decreased) to ({_VAL}) v", q):
        v, i, w = (_scalar(m[j]) for j in (1,2,4))
        if v != w and (v < w) == (m[3] == "increased"):
            return _choose(c, "fixed_r", f"fixed R; I2=I1*V2/V1={i}*{w}/{v}", i*w/v, "a")
    if m := re.fullmatch(rf"a resistor in a circuit dissipates energy at a rate of ({_VAL}) w\. if the (voltage "
                         r"across|current through) the resistor is ([a-z]+), what will be the new rate of energy dissipation", q):
        k = _MULT[m[3]]
        return _choose(c, "square", f"fixed R; P=V²/R=I²R scales by {k}²", _scalar(m[1])*k*k, "w")
    if m := re.fullmatch(r"the resistance of a conductor of diameter d and length l is r ohm\. if the diameter of "
                         r"the conductor is ([a-z]+) and its length is ([a-z]+), the resistance will be", q):
        def multiple(s):
            t = re.fullmatch(r"(\d+(?:/\d+)?)?r(?:/(\d+))? ohm", s)
            if not t or (t[1] and "/" in t[1]):
                raise ValueError
            return F(t[1] or 1)/int(t[2] or 1)
        return _choose(c, "geometry", "uniform resistivity, R proportional to length divided by diameter²",
                       _MULT[m[2]]/_MULT[m[1]]**2, multiple)
    if m := re.fullmatch(rf"how many a will a ({_VAL})-w (?:electric )?(?:iron|heater|lamp) take from a "
                         rf"({_VAL})-v line", q):
        p, u = map(_scalar, m.groups())
        return _choose(c, "power", f"resistive load I=P/V={p}/{u}", p/u, "a")
    if m := re.fullmatch(rf"a car battery supplies a current ?i? of ({_VAL}) a to the starter motor\. how much "
                         rf"charge passes through the starter in ({_VAL} (?:s|sec|min|hr))", q):
        i, t = _scalar(m[1]), _quantity(m[2], "s")
        return _choose(c, "charge", f"constant current Q=It={i}*{t} C", i*t, "c")
    if m := re.fullmatch(rf"a bell circuit consists of {_VAL} feet of no\. \d+ wire which has a resistance of "
                         rf"({_VAL}) ohm, a bell which has a resistance of ({_VAL}) ohm, and a battery of ([a-z]+|\d+) "
                         rf"dry cells, each having an emf of ({_VAL}) v\. what is the current through the circuit, "
                         r"assuming that the resistance of the battery is negligible", q):
        a, b, u = (_scalar(m[j]) for j in (1,2,4))
        n = _literal_count(m[3])
        return _choose(c, "loop", f"series cells, single loop I={n}*{u}/({a}+{b})", n*u/(a+b), "a")
    if m := re.fullmatch(rf"how many calories are developed in ({_VAL} (?:s|sec|min|hr)) in an electric heater "
                         rf"which draws ({_VAL}) a when connected to a ({_VAL})-v line", q):
        t, i, u = _quantity(m[1], "s"), _scalar(m[2]), _scalar(m[3])
        return _choose(c, "heat", f"resistive heater VIt={u}*{i}*{t} J; 4.184 J/cal", u*i*t, "j", .005)
    if m := re.fullmatch(rf"if the cost of electricity is ({_VAL}) cents per kw-hr, what does it cost to run "
                         rf"a (motor|lamp|heater) ({_VAL}) hr if the \2 draws ({_VAL}) a from a ({_VAL})-v line", q):
        price, t, i, u = (_scalar(m[j]) for j in (1,3,4,5))
        return _choose(c, "energy_cost", "assuming unity power factor, cents/kWh times VIt/1000",
                       price*t*i*u/100000, "dollar")
    if m := re.fullmatch(rf"what is the cost of operating for ({_VAL}) hr a lamp requiring *({_VAL}) a on a "
                         rf"({_VAL})-v line if the cost of electric energy is ({_VAL})/kw-hr", q):
        t, i, u, price = map(_scalar, m.groups())
        return _choose(c, "lamp_cost", "resistive lamp, energy in kWh times unit price", price*t*i*u/1000, _scalar)


def _storage(q, c):
    if m := re.fullmatch(rf"a ({_VAL}-? *{_SYMBOL}) capacitor is connected in (series|parallel) with a "
                         rf"({_VAL}-? *{_SYMBOL}) capacitor\. when a ({_VAL})-v potential difference is applied "
                         r"across this combination, the total energy stored in the two capacitors is", q):
        a, b, u = _quantity(m[1],"f"), _quantity(m[3],"f"), _scalar(m[4])
        if min(a,b) > 0:
            cap = a+b if m[2] == "parallel" else a*b/(a+b)
            return _choose(c, "capacitors", f"ideal {m[2]} capacitance {cap} F; energy CV²/2", cap*u*u/2, "j")
    if m := re.fullmatch(rf"a ({_VAL} *{_SYMBOL}) capacitor has ({_VAL} *{_SYMBOL}) of charge on each plate\. "
                         r"the energy stored in the capacitor is(?: most nearly)?", q):
        cap, charge = _quantity(m[1], "f"), _quantity(m[2], "c")
        return _choose(c, "charge_energy", "ideal capacitor Q²/(2C)", charge**2/(2*cap), "j", .001)
    if m := re.fullmatch(rf"if a series circuit has a capacitor of c=({_VAL} *{_SYMBOL}) and an inductor of "
                         rf"l=({_VAL} *{_SYMBOL}), find the resistance r so that the circuit is critically damped", q):
        cap, ind = _quantity(m[1], "f"), _quantity(m[2], "h")
        if min(cap, ind) > 0:
            return _choose(c, "critical", "repeated real roots for series RLC: R=2 sqrt(L/C)",
                           2*math.sqrt(ind/cap), "ohm", .001)
    if m := re.fullmatch(rf"what inductance is required to resonate at ({_VAL} *{_SYMBOL}) with a capacitance "
                         rf"of ({_VAL} *{_SYMBOL})", q):
        freq, cap = _quantity(m[1],"hz"), _quantity(m[2],"f")
        return _choose(c, "lc_inductance", "ideal LC resonance, L=1/(4π²f²C)", 1/((2*math.pi*freq)**2*cap), "h", .002)
    if m := re.fullmatch(rf"how much capacitance is required to resonate a coil of ({_VAL} *{_SYMBOL}) at "
                         rf"a frequency of ({_VAL} *{_SYMBOL})", q):
        ind, freq = _quantity(m[1],"h"), _quantity(m[2],"hz")
        return _choose(c, "lc_capacitance", "ideal LC resonance, C=1/(4π²f²L)", 1/((2*math.pi*freq)**2*ind), "f", .001)
    if m := re.fullmatch(rf"what is the impedance of a ({_VAL}-? *{_SYMBOL}) (capacitor|inductor) at angular "
                         rf"frequencies of ({_VAL}), ({_VAL}) and ({_VAL}) *rad/sec", q):
        is_cap = m[2] == "capacitor"
        x = _quantity(m[1], "f" if is_cap else "h")
        w = tuple(map(_scalar, m.groups()[2:]))
        if min(w) > 0 and x > 0:
            values = tuple(1/(k*x) if is_cap else k*x for k in w)
            return _choose(c, "reactance", "ordered impedance magnitudes |Z| at stated ω in rad/s", values,
                           lambda s: tuple(_quantity(part,"ohm") for part in s.split(", ")))
    if m := re.fullmatch(rf"the current through an inductor with inductance l=({_VAL} *h) is given as i_l *\(t\)="
                         rf"({_VAL}) sin ({_VAL})t\. find the voltage *(?:v|\\nu)_l\(t\) across this inductor", q):
        ind, amp, omega = _quantity(m[1],"h"), _scalar(m[2]), _scalar(m[3])
        def cosine(s):
            z = re.fullmatch(rf"({_VAL}) *cos *({_VAL})t(?: v)?", s)
            if z:
                return tuple(map(_scalar, z.groups()))
        return _choose(c, "inductor", "passive sign convention V=L dI/dt, sinusoid differentiated",
                       (ind*amp*omega, omega), cosine)


def _induction(q, c):
    if m := re.fullmatch(rf"a magnetic field is directed perpendicular to the plane of a circular coil of area "
                         rf"({_VAL}) m\^2 and (\d+) turns\. if the magnetic field is (increased|decreased) from "
                         rf"({_VAL} *{_SYMBOL}) to ({_VAL} *{_SYMBOL}) during a time interval of ({_VAL} *(?:sec|s)), "
                         r"the average induced emf in the coil is", q):
        a, n = _scalar(m[1]), int(m[2])
        b0, b1, t = _quantity(m[4], "t"), _quantity(m[5], "t"), _quantity(m[6], "s")
        if n > 0 and a > 0 and b1 != b0 and (b1 > b0) == (m[3] == "increased"):
            return _choose(c, "faraday", "mean emf magnitude N A |ΔB|/Δt", n*a*abs(b1-b0)/t, "v")
    if m := re.fullmatch(rf"a circular coil of diameter ({_VAL} *(?:mm|cm|m)) is mounted with the plane of the "
                         rf"coil perpendicular to the direction of a uniform magnetic flux density of "
                         rf"({_VAL} *{_SYMBOL})\. find the total flux threading the coil", q):
        d, b = _quantity(m[1], "m"), _quantity(m[2], "t")
        return _choose(c, "flux", "flux through circular aperture B π d²/4", math.pi*b*d*d/4, "wb", .002)
    if m := re.fullmatch(rf"assuming constant field excitation, calculate the no-load voltage of a separately "
                         rf"excited generator whose armature voltage is ({_VAL}) v at a speed of ({_VAL}) rpm, "
                         rf"when \(a\) the speed is increased to ({_VAL}) rpm\. \(b\) the speed is reduced to ({_VAL}) rpm", q):
        u, n, high, low = map(_scalar, m.groups())
        if low < n < high:
            return _choose(c, "speed", "fixed flux, no-load emf proportional to rotational speed",
                           (u*high/n, u*low/n), lambda s: tuple(_quantity(z,"v") for z in s.split(" and ")), .001)
    if m := re.fullmatch(r"a ([a-z]+|\d+)-pole generator has (\d+) conductors on the armature\. if the generator "
                         rf"is running at ({_VAL}) rpm, find the average voltage generated between brushes for "
                         rf"\(a\) a lap winding, \(b\) a wave winding\. the total flux per pole is ({_VAL}) lines", q):
        poles, z = _literal_count(m[1]), int(m[2])
        rpm, flux = _scalar(m[3]), _scalar(m[4])*F(1, 10**8)
        if poles >= 2 and poles % 2 == 0 and z > 0:
            def windings(s):
                a,b = s.split(", ")
                if a.startswith("(a) ") and b.startswith("(b) "):
                    return _quantity(a[4:],"v"), _quantity(b[4:],"v")
            lap = z*flux*rpm/60
            return _choose(c, "windings", "simplex E=PΦZN/(60A); paths A=P,2; line=1e-8 Wb",
                           (lap, lap*poles/2), windings)
    if m := re.fullmatch(rf"in a motor the armature resistance is ({_VAL}) ohm\. when connected across ({_VAL})-v "
                         rf"mains the armature takes ({_VAL}) a, and its speed is ({_VAL}) rpm\. determine its speed "
                         rf"when the armature takes ({_VAL}) a from the same mains, with the field (increased|decreased) "
                         rf"({_VAL}) percent", q):
        r,v,i,n,j = map(_scalar,m.groups()[:5])
        change = _scalar(m[7])/100
        ratio = 1 + (change if m[6] == "increased" else -change)
        if ratio > 0 and v > max(i,j)*r:
            return _choose(c,"back_emf","speed ∝ (V-IR)/flux, neglect brush drops", n*(v-j*r)/(v-i*r)/ratio, "rpm", .001)


def _ac(q, c):
    if m := re.fullmatch(rf"an antenna radiates a power of ({_VAL} *{_SYMBOL}) *and draws a current of "
                         rf"({_VAL} *{_SYMBOL})\. calculate its radiation resistance", q):
        p, i = _quantity(m[1],"w"), _quantity(m[2],"a")
        return _choose(c, "radiation", "radiated real power divided by squared RMS current", p/i**2, "ohm")
    if m := re.fullmatch(rf"given a lossless medium with *\\epsilon_r=({_VAL}) and u_r=({_VAL}) find its impedance", q):
        e, u = map(_scalar, m.groups())
        if min(e,u)>0:
            return _choose(c, "wave", "intrinsic impedance Z0 sqrt(μr/εr), Z0≈376.73 ohm",
                           376.73*math.sqrt(u/e), "ohm", .002)
    if m := re.fullmatch(rf"find the input impedance of a ({_VAL})[- ]ohm line terminated in ([+-]) *j({_VAL}) "
                         r"ohm, for a line length such that *\\beta[ld]=(?:\\pi|\(\\pi/1\)) radian", q):
        def imag(s):
            z = re.fullmatch(rf"([+-]?) *(?:j({_VAL})|({_VAL})j) ohm", s)
            if z:
                return _scalar(z[2] or z[3])*(-1 if z[1] == "-" else 1)
        if _scalar(m[1]) > 0:
            return _choose(c, "halfwave", "ideal lossless half-wave line repeats load impedance",
                           _scalar(m[3])*(-1 if m[2] == "-" else 1), imag)
    if m := re.fullmatch(rf"what is the impedance of a circuit if ({_VAL})(?:\\angle|∠)(-?{_NUM})° v causes a "
                         rf"current *({_VAL}) *([+-]) *j({_VAL}) a", q):
        v, angle, real = map(_scalar, m.groups()[:3])
        im = _scalar(m[5])*(-1 if m[4] == "-" else 1)
        if abs(angle) > 360:
            return None
        theta = math.radians(angle)
        z = v*complex(math.cos(theta), math.sin(theta))/complex(real, im)
        def phasor(s):
            p = re.fullmatch(rf"({_VAL}) *([+-]) *j({_VAL}) ohm",s)
            if p:
                return _scalar(p[1]), _scalar(p[3])*(-1 if p[2] == "-" else 1)
        return _choose(c, "phasor", "Z=V/I, voltage in degrees, passive convention", (z.real,z.imag), phasor, .001)
    if m := re.fullmatch(rf"a voltage source ({_VAL}) *cos *({_VAL})t v is in series with a ({_VAL}-? *{_SYMBOL}) "
                         rf"resistor and a ({_VAL} *-? *{_SYMBOL}) capacitor\. find *i_forced", q):
        v, w = _scalar(m[1]), _scalar(m[2])
        r, cap = _quantity(m[3], "ohm"), _quantity(m[4], "f")
        x = 1/(w*cap)
        k = v/(r*r+x*x)
        def coefficients(s):
            t = re.fullmatch(rf"i_forced=({_VAL}) *cos *({_VAL})t *([+-]) *({_VAL}) *sin *\2t *(ma|a)", s)
            if t:
                return (_quantity(t[1]+t[5],"a"), _quantity(t[4]+t[5],"a")*(-1 if t[3] == "-" else 1), _scalar(t[2]))
        return _choose(c, "rc_drive", "forced response Re[V exp(jωt)/(R-j/(ωC))]", (r*k,-x*k,w), coefficients)
    if m := re.fullmatch(rf"the current through a resistor of ({_VAL} *ohm) is given by i\(t\)=(cos|sin)\^"
                         rf"([1-9]) *\\pit\. find the energy dissipated in the resistor from t_0=(\d+) to t_1=(\d+) sec", q):
        r, n, a, b = _quantity(m[1],"ohm"), int(m[3]), int(m[4]), int(m[5])
        if a < b:
            return _choose(c, "periodic", f"integral of RI² over {b-a} periods of {m[2]}^{2*n}(πt)",
                           r*(b-a)*F(math.comb(2*n, n), 4**n), "j")
    if m := re.fullmatch(rf"a linear time-invariant resistor of ({_VAL} *ohm) has a current through it given by *"
                         r"i\(t\)=(?:sin|cos) *\\pit\. if e\(0\)=0, find the energy dissipated in the resistor at "
                         r"t=([\d, ]+) sec", q):
        r = _quantity(m[1], "ohm")
        times = tuple(map(int, m[2].split(", ")))
        def energies(s):
            vals = []
            for item in s.split(", "):
                t = re.fullmatch(r"e\((\d+)\)=(.+)", item)
                if not t:
                    raise ValueError
                vals.append((int(t[1]), _quantity(t[2],"j")))
            return tuple(vals)
        return _choose(c, "periodic_list", "integrate RI² over full periods, E(t)=Rt/2 joule",
                       tuple((t,r*t/2) for t in times), energies)
    if m := re.fullmatch(rf"([a-z]+|\d+) identical alternators each are rated for ({_VAL} *megava), "
                         rf"({_VAL} *kv) having a subtransient reactance of ({_VAL})% are working in parallel\. "
                         r"the short circuit level at the busbar is", q):
        n, rating = _literal_count(m[1]), _quantity(m[2], "va")
        if n > 0 and _quantity(m[3],"v")>0:
            return _choose(c, "parallel_va", "nominal voltage, no line impedance, sum of MVA divided by X per unit",
                           n*rating*100/_scalar(m[4]), "va")


def infer(question: str, choices: tuple[str, ...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 420 or
            not isinstance(choices, tuple) or not 2 <= len(choices) <= 26 or
            not all(isinstance(s, str) and 1 <= len(s) <= 350 for s in choices)):
        return None
    if not re.search(r"lamp|volt|electri|ohm|resist|current|capacitan|induct|coil|impedance|alternator|generator|"
                     r"capacitor|emf|Ω|\\Omega", question, re.I):
        return None
    q = _clean(question)
    c = tuple(map(_clean, choices))
    if not q or any(not s for s in c):
        return None
    try:
        for solve in (_direct, _storage, _induction, _ac):
            hit = solve(q, c)
            if hit is not None:
                return hit
    except (ValueError, ArithmeticError, KeyError, IndexError):
        return None
    return None
