# SPDX-License-Identifier: Apache-2.0
"""Closed-form classroom atom counts, molecular averages and aqueous equilibria.

The scope is mathematical inference from a bounded, complete statement.
No procedural instructions, observed labels or external services enter it.
"""
from __future__ import annotations

from fractions import Fraction
from math import isclose, isfinite, log10, sqrt
import re


_AVOGADRO = 6.02214076e23
_R = 8.31446261815324
# Atomic numbers only for the supported isolated main-group atoms.
_ELEMENTS = dict(hydrogen=1, helium=2, boron=5, carbon=6, nitrogen=7, oxygen=8, neon=10,
                 sodium=11, magnesium=12, aluminum=13, aluminium=13, silicon=14, phosphorus=15,
                 sulfur=16, argon=18)
_SYMBOL = dict(h=1, he=2, b=5, c=6, n=7, o=8, ne=10, na=11, mg=12, al=13, si=14, s=16, ar=18)
_SYMBOL.update({"ca": 20, "cr": 24, "fe": 26})
# Only stable forms for isolated atom counting, not a nuclide lookup service.
_STABLE = dict(h=(1, 2), he=(3, 4), b=(10, 11), c=(12, 13), n=(14, 15), o=(16, 17, 18),
               ne=(20, 21, 22), na=(23,), mg=(24, 25, 26), al=(27,), si=(28, 29, 30),
               s=(32, 33, 34, 36), ar=(36, 38, 40), ca=(40, 42, 43, 44), cr=(50, 52, 53, 54),
               fe=(54, 56, 57, 58))
_ASK = r"(?:find|compute|calculate|determine|what is) (?:the )?"
_N = r"(?:\d{1,12}(?:\.\d{1,12})?|\.\d{1,12})(?:e[+-]?\d{1,2})?"
_C = r"(?:molar|mol(?:e)?/(?:l|liter|litre))"
_U = (r"(?:(?:kg|mg|g)/(?:mol(?:e)?|atom)|amu|(?:k|m|µ|μ)?mol(?:e)?s?|"
      r"kg|mg|g|hz|khz|ghz|megahz|millihz|j|" + _C + r")")
_DEC = re.compile(rf"({_N}) *({_U})?")
_SCALES = {
    "khz": ("hz", 1e3), "ghz": ("hz", 1e9), "megahz": ("hz", 1e6), "millihz": ("hz", .001),
    "mmol": ("mol", .001), "μmol": ("mol", 1e-6), "µmol": ("mol", 1e-6), "kmol": ("mol", 1e3),
    "kg/mol": ("g/mol", 1000.), "mg/mol": ("g/mol", .001),
    "kg/atom": ("g/atom", 1000.), "mg/atom": ("g/atom", .001),
}


def _clean(text):
    s = " ".join(text.split()).replace("$", "").replace("−", "-").replace(r"\times", "×")
    s = re.sub(r"\\mathrm\{~?([a-zA-Z]+)\}", r"\1", s)
    s = re.sub(r"(?<![0-9,])\d{1,3}(?:,\d{3})+(?![\d,])", lambda m: m[0].replace(",", ""), s)
    s = re.sub(r"(?<=\d) *M\b", " molar", s)
    s = s.replace("MHz", "megahz").replace("mHz", "millihz")
    s = re.sub(r" *([=/]) *", r"\1", s)
    s = re.sub(r" +([,;?]|\.(?!\d))", r"\1", s)
    s = re.sub(r"(?<=\d) *[×x] *10 *\^ *([+-]?\d{1,2})(?!\d)", r"e\1", s)
    s = re.sub(r"(?<![\w.])10\^([+-]?\d{1,2})(?!\d)", r"1e\1", s)
    return s.lower().removesuffix("?").removesuffix(".").strip()


def _match(c, tag, reason, value, accepts):
    picked = [i for i, choice in enumerate(c) if accepts(choice)]
    if len(picked) == 1:
        return picked[0], "atoms_" + tag, reason, str(value)
    return None


def _unit(unit):
    if not unit:
        return ""
    if re.fullmatch(_C, unit):
        return "M"
    return re.sub(r"mol(?:es?|s)$", "mol", unit)


def _near(x, expected, relative, absolute):
    return isclose(float(x), expected, rel_tol=relative, abs_tol=absolute)


def _scalar(c, tag, reason, value, unit="", rel=0., tol=0.):
    if not isfinite(value):
        return None

    def agrees(text):
        m = _DEC.fullmatch(text)
        if not m:
            return False
        actual = _unit(m[2])
        dimension, factor = _SCALES.get(actual, (actual, 1.))
        return dimension == unit and _near(float(m[1])*factor, value, rel, tol)

    reason += f"; unit={unit or 'scalar'}, rel={rel:g}, abs={tol:g}"
    return _match(c, tag, reason, f"{value:.12g}", agrees)


def _atomic(q, c):
    # The same angular momentum gives (2l+1) magnetic sublevels or
    # 2(2l+1) states including electron spin.
    m = re.fullmatch(r"(?:a (?:single-electron )?atom has (?:the |an )?electron in the l=(\d+) state\. "
                     r"(?:what is )?the number of allowed values of (?:the quantum number )?m_?l(?: is)?"
                     r"|how many (orbitals|electrons) (?:are there|can there be) in a subshell with l=(\d+))", q)
    if m:
        ell = int(m[1] or m[3])
        spin = 2 if m[2] == "electrons" else 1
        if ell <= 20:
            return _scalar(c, "magnetic_states", f"m_l=-l..l; l={ell}; spin factor={spin}", (2*ell+1)*spin)
    m = re.fullmatch(_ASK + r"(?:value of the )?(?:orbital )?angular[- ]momentum quantum number,? l,? "
                     r"for an? ([a-z]) orbital", q)
    if m:
        # Spectroscopic letters omit j and do not reuse s or p.
        letters = "spdfghiklmnoqrtuvwxyz"
        if m[1] in letters:
            return _scalar(c, "angular", f"spectroscopic orbital label={m[1]}; s has l=0", letters.index(m[1]))
    spin = re.fullmatch(r"(?:which of the following gives|what is|find) the total spin quantum number of "
                        r"(?:the )?electrons in the ground state of neutral ([a-z]+)(?: \(z=(\d+)\))?", q)
    outer = re.fullmatch(_ASK + r"orbital angular momentum quantum number,? l,? of (?:the )?electron "
                         r"(?:that is )?most easily removed (?:from ground-state ([a-z]+)|when ground-state "
                         r"([a-z]+) is ionized)", q)
    if spin or outer:
        name = (spin[1] if spin else outer[1] or outer[2])
        if name not in _ELEMENTS:
            return None
        z = _ELEMENTS[name]
        if spin and spin[2] and z != int(spin[2]):
            return None
        remaining = z
        for n, ell in ((1, 0), (2, 0), (2, 1), (3, 0), (3, 1)):
            cap = 2*(2*ell+1)
            if remaining <= cap:
                reason = f"neutral Z={z}; filling n={n}, l={ell}, occupation={remaining}/{cap}"
                if outer:
                    return _scalar(c, "outer_l", reason, ell)
                expected = Fraction(min(remaining, cap-remaining), 2)

                def agrees(s):
                    if re.fullmatch(r"\d+ \d+/\d+", s):
                        return sum(map(Fraction, s.split())) == expected
                    return bool(re.fullmatch(r"\d+(?:/\d+|\.\d+)?", s) and Fraction(s) == expected)

                return _match(c, "spin", reason+"; Hund maximal spin", expected, agrees)
            remaining -= cap
    m = re.fullmatch(r"how many ((?:(?:electrons|neutrons|protons)(?:, |,? and )){2}"
                     r"(?:electrons|neutrons|protons)) are in an? (?:neutral )?atom of \^?(\d+) *([a-z]{1,2})", q)
    if m and len(set(re.split(r",? and |, ", m[1]))) == 3:
        a, element = int(m[2]), m[3]
        if a not in _STABLE.get(element, ()):
            return None
        z = _SYMBOL[element]
        expected = {"protons": z, "electrons": z, "neutrons": a-z}

        def counts(s):
            items = [re.fullmatch(r"(\d+) (electrons|neutrons|protons)", t)
                     for t in re.split(r",? and |, ", s)]
            return len(items) == 3 and all(items) and {t[2]: int(t[1]) for t in items} == expected

        return _match(c, "neutral", f"neutral {element}: Z={z}, A={a}; e=p=Z, n=A-Z", expected, counts)
    return None


def _mass(q, c):
    if m := re.fullmatch(rf"how many moles (?:are there |are )?in (one|{_N}) (?:atoms?|molecules?|particles?)", q):
        count = 1.0 if m[1] == "one" else float(m[1])
        if count.is_integer() and count > 0:
            return _scalar(c, "amount", f"n=N/NA; N={count:.12g}", count/_AVOGADRO, "mol", .005)
    if m := re.fullmatch(rf"(?:find the number of|how many) (?:atoms|molecules|particles) "
                         rf"(?:are there |are )?in ({_N}) *(mol(?:e)?s?|mmol|kmol)", q):
        count = float(m[1]) * _SCALES.get(m[2], ("mol", 1))[1]
        if count > 0:
            return _scalar(c, "count", f"N=n*NA; n={count:.12g} mol", count*_AVOGADRO, rel=.005)
    if m := re.fullmatch(rf"the mass of an? (electron|atom|particle) is ({_N}) g\. "
                         r"(?:what is|find) the (?:atomic weight|molar mass) of \1s", q):
        g = float(m[2])
        if g > 0:
            return _scalar(c, "molar_mass", f"g per particle={g:g}; multiply by NA", g*_AVOGADRO, "g/mol", .005)
    if m := re.fullmatch(r"(?:if|lf) the atomic (?:weight|mass) of (carbon|oxygen|nitrogen) (\d+) "
                         rf"is (?:exactly )?({_N}) *amu, {_ASK}mass of a single \1-\2 atom", q):
        name = {"carbon": "c", "oxygen": "o", "nitrogen": "n"}[m[1]]
        mass = float(m[3])
        if int(m[2]) in _STABLE[name] and abs(mass-int(m[2])) < .1:
            return _scalar(c, "atom_mass", f"individual mass = {mass:g}/NA", mass/_AVOGADRO, "g/atom", .01)
    if m := re.fullmatch(_ASK + r"reduced mass of a (nitrogen|diatomic) molecule in which both "
                         rf"(?:\1 )?atoms have an atomic mass of ({_N})(?: amu)?", q):
        mass = float(m[2])
        if mass > 0:
            return _scalar(c, "reduced_mass", f"m1=m2={mass:g}; reduced mass=m1*m2/(m1+m2)", mass/2)
    if m := re.fullmatch(rf"(?:a sample of )?(?:a )?polymer contains ({_N}) mole fraction with molecular "
                         rf"weight ({_N}) and ({_N}) mole fraction with molecular weight ({_N})\. {_ASK}"
                         r"(?:\(a\) the )?number average molecular weight, m_n and (?:\(b\) the )?"
                         r"weight average molecular weight, m_w", q):
        x, a, y, b = map(float, m.groups())
        if min(x, a, y, b) <= 0 or abs(x+y-1) > 1e-12:
            return None
        number = x*a+y*b
        weight = (x*a*a+y*b*b)/number

        def averages(s):
            pair = re.fullmatch(rf"m_n=({_N}) *g/mol(?:e)?, m_w=({_N}) *g/mol(?:e)?", s)
            return pair and _near(pair[1], number, .0025, 0) and _near(pair[2], weight, .0025, 0)

        return _match(c, "averages", f"mole weights={x},{y}; masses={a},{b}; E[M], E[M²]/E[M]; rel=0.0025",
                      (number, weight), averages)
    return None


def _physical(q, c):
    if m := re.fullmatch(r"([a-z]+) exists in (two|three|four|five) isotopic forms\. "
                         r"the atomic masses and percent occurrences of these isotopes are listed in "
                         r"the following table: isotopic mass \(amu\) percent occurrence (.+?)\.? "
                         + _ASK + r"average atomic mass of \1", q):
        element = {"carbon": "c", "boron": "b", "chromium": "cr", "iron": "fe",
                   "magnesium": "mg", "oxygen": "o", "neon": "ne", "sulfur": "s"}.get(m[1])
        if not element:
            return None
        count = ("two", "three", "four", "five").index(m[2])+2
        data = m[3].split()
        if (len(data) != count*2 or not all(re.fullmatch(_N, t) for t in data[::2])
                or not all(re.fullmatch(_N + r"%", t) for t in data[1::2])):
            return None
        masses = list(map(float, data[::2]))
        shares = [float(x[:-1]) for x in data[1::2]]
        if (len(set(map(round, masses))) != count or abs(sum(shares)-100) > 1e-7
                or not all(round(mass) in _STABLE[element] for mass in masses)):
            return None
        value = sum(x*p for x, p in zip(masses, shares))/100
        return _scalar(c, "weighted", f"sum(mass*fraction); rows={tuple(zip(masses, shares))}", value, "amu",
                       tol=.00051)
    if m := re.fullmatch(_ASK + r"frequency of (?:the )?hydrogen transition n=(\d+) *(?:\\rightarrow|→|->) "
                         r"*n=(\d+)(?:, where n represents the principal quantum number)?", q):
        a, b = map(int, m.groups())
        if a != b and 1 <= min(a,b) <= max(a,b) <= 1000:
            freq = 3.28805e15*abs(a**-2-b**-2)
            return _scalar(c, "spectrum", f"atomic hydrogen Rydberg frequency, levels={a},{b}", freq, "hz", .01)
    if m := re.fullmatch(_ASK + rf"mean translational kinetic energy of (a|one|{_N}) mole(?:s)? of "
                         rf"(?:an )?ideal gas in j,? (?:both )?at (?:room temperature )?({_N}) k", q):
        amount = 1 if m[1] in {"a", "one"} else float(m[1])
        temp = float(m[2])
        if amount > 0 and temp > 0:
            return _scalar(c, "equipartition", f"translational energy in J=3*n*R*T/2; n={amount}, K={temp}",
                           1.5*amount*_R*temp, rel=.003)
    return None


def _ion(c, value, expression, concentration=False):
    if 0 < value < 1:
        if concentration:
            return _scalar(c, "hydronium", expression, value, "M", .025)
        return _scalar(c, "ph", expression+"; pH=-log10[H+]", -log10(value), tol=.0051)
    return None


def _aqueous(q, c):
    # Classroom concentrations stand in for activities. No reagent
    # operations or solution-preparation instructions are modelled.
    h = r"(?:hydrogen|hydronium) ion concentration"
    if m := re.fullmatch(_ASK + rf"ph of (?:a|the) solution (?:whose {h} is |with a {h} of |"
                         rf"in which \[(?:h|h_?3o)\^?\+\]=)({_N}) *{_C}", q):
        return _ion(c, float(m[1]), f"ideal [H+]={m[1]} mol/L")
    if m := re.fullmatch(rf"a (?:household cleaning |water |aqueous )?solution has a {h} of ({_N}) *{_C}\. "
                         r"what is the ph of the solution\? is the solution acidic or basic", q):
        concentration = float(m[1])
        if not 0 < concentration <= 1:
            return None
        ph = -log10(concentration)
        term = "neutral" if ph == 7 else "acidic" if ph < 7 else "basic"
        return _match(c, "ph_class", f"ideal [H+]={concentration} M; assume 25 C, pKw=14; tol=.005",
                      (ph, term), lambda s: (s.endswith(", "+term) and re.fullmatch(_N, s.partition(",")[0])
                                            and abs(float(s.partition(",")[0])-ph) <= .005))
    if m := re.fullmatch(_ASK + rf"ph of a neutral solution at ({_N})°c[?.] pk_?w=({_N}) at ({_N})°c", q):
        t, pkw, reported = map(float, m.groups())
        if t == reported and 0 <= t <= 100 and 0 < pkw < 25:
            return _scalar(c, "neutral_ph", f"pH=pOH at {t} C, pKw={pkw}", pkw/2, tol=.00051)
    if m := re.fullmatch(rf"a\) {_ASK}ph of a solution with a {h} of ({_N})(?: *{_C})?\. "
                         rf"b\) if a solution has a ph of ({_N}), what is the {h}", q):
        hydrogen, ph = map(float, m.groups())
        if not 0 < hydrogen < 1 or not 0 <= ph <= 14:
            return None

        def pair(text):
            values = re.fullmatch(rf"a\) ({_N}), b\) ({_N}) *{_C}", text)
            return values and _near(values[1], -log10(hydrogen), 0, .0051) and _near(values[2], 10**-ph, .01, 0)

        return _match(c, "inverse_ph", f"ideal [H+]={hydrogen} mol/L, pH={ph}; pH tol=.0051, [H+] rel=.01",
                      (-log10(hydrogen), 10**-ph), pair)
    if m := re.fullmatch(_ASK + r"ionization constant, k_?a, for a weak monoprotic acid "
                         rf"if a ({_N}) *{_C} solution has a ph of ({_N})", q):
        total, ph = map(float, m.groups())
        if 0 < ph <= 5 and 10**-ph < total <= 1:
            x = 10**-ph
            return _scalar(c, "ka", f"single ideal weak acid; Ka=[H+]²/(C-[H+]); C={total}, pH={ph}",
                           x*x/(total-x), rel=.005)
    if m := re.fullmatch(_ASK + rf"(ph|{h}) of (?:a )?(?:solution of )?({_N}) *{_C} "
                         r"(?:solution of )?(?:acetic acid|hoac \(acetic acid\)|(?:a )?weak monoprotic acid)"
                         rf"(?: solution)?\. (?:assume )?(?:a )?k_?a(?: value of |=)({_N})(?: for acetic acid)?", q):
        total, ka = map(float, m.groups()[1:])
        if 0 < total <= .5 and 0 < ka < .01:
            x = 2*ka*total / (ka+sqrt(ka*ka+4*ka*total))
            if m[1] == "ph" and x >= 1e-5 and x/total <= .05:
                # Some classroom answers neglect the fractional depletion
                # of HA. Refuse if this convention creates a second answer.
                exact, approx = -log10(x), -log10(sqrt(ka*total))
                why = (f"C={total}, Ka={ka}; x²=Ka(C-x); depletion={x/total:.6g} <= 5%; "
                       f"also check x²=Ka*C, pH={approx:.9g}; abs=.005")
                return _match(c, "weak_ph", why, exact,
                              lambda s: re.fullmatch(_N, s) and
                              min(abs(float(s)-v) for v in (exact, approx)) <= .005)
            if x >= 1e-5:
                return _ion(c, x, f"ideal weak acid x²=Ka(C-x); C={total}, Ka={ka}", m[1] != "ph")
    if m := re.fullmatch(_ASK + rf"ph of a ({_N}) *{_C} solution of (?:the strong electrolyte )?"
                         r"sodium acetate(?:, naoac)?[.?] the (?:equilibrium constant for the dissociation"
                         rf"|dissociation constant) of acetic acid is (?:k_?a=)?({_N})(?: *{_C})?", q):
        total, ka = map(float, m.groups())
        if not 0 < total <= 1 or not 0 < ka < .01:
            return None
        kb = 1e-14/ka
        x = 2*kb*total / (kb+sqrt(kb*kb+4*kb*total))
        if x >= 1e-6:
            return _scalar(c, "conjugate_ph", f"ideal salt; assume pKw=14; [OH-]²=Kb(C-[OH-]); C={total}, Ka={ka}",
                           14+log10(x), tol=.051)
    if m := re.fullmatch(_ASK + r"k_?b and pk_?b for the acetate ion ch_?3coo\^?-, "
                         rf"the ionization constant of ch_?3cooh is k_?a=({_N}); *k_?w=({_N})", q):
        ka, kw = map(float, m.groups())
        if not 0 < kw < ka < 1:
            return None
        kb = kw/ka

        def conjugates(text):
            values = re.fullmatch(rf"k_?b=({_N}), pk_?b=({_N})", text)
            return values and _near(values[1], kb, .001, 0) and _near(values[2], -log10(kb), 0, .002)

        return _match(c, "conjugates", f"Kb=Kw/Ka; Ka={ka}, Kw={kw}; Kb rel=.001; pKb tol=.002",
                      (kb, -log10(kb)), conjugates)
    if m := re.fullmatch(_ASK + rf"ph at ({_N})°c of a solution containing ({_N}) *{_C} sodium acetate "
                         rf"and ({_N}) *{_C} acetic acid\. the apparent *pk(?:_?a)? *for acetic acid "
                         rf"at this ionic strength is ({_N})", q):
        temp, base, acid, pka = map(float, m.groups())
        if 0 <= temp <= 100 and 0 < pka < 14 and .001 <= min(base, acid) <= max(base, acid) <= .5:
            return _scalar(c, "buffer", f"apparent pKa={pka}; pH=pKa+log10({base}/{acid}) at {temp} C",
                           pka+log10(base/acid), tol=.0051)
    return None


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    """Return one uniquely supported calculation or defer the complete item."""
    if not isinstance(question, str) or not 8 <= len(question) <= 600:
        return None
    if not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26:
        return None
    if not all(isinstance(s, str) and s.strip() and len(s) <= 200 for s in choices):
        return None
    if not re.search(r"electron|atom|subshell|orbital|hydrogen|mol|polymer|ideal gas|ph\b|k_?a|hydronium", question, re.I):
        return None
    try:
        q = _clean(question)
        q = re.sub(r"\bthe *(hydronium|hydrogen) *ion\b", r"the \1 ion", q)
        q = re.sub(r"and *(pk_?b) *for", r"and \1 for", q)
        c = tuple(_clean(text) for text in choices)
        return _atomic(q, c) or _mass(q, c) or _physical(q, c) or _aqueous(q, c)
    except (ValueError, ArithmeticError):
        return None
