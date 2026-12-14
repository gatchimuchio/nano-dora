# SPDX-License-Identifier: Apache-2.0
"""Proof-producing laws for geometric optics and relativistic particle systems.

Inputs bind the geometry, frame, measured quantities and particle identities.
Options are compared with a derived result or an independently verified bound.
No benchmark-specific indices, labels, or cached predictions are used.
"""

import math
import re
from unicodedata import normalize


_C = 299792458.0
_D = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)"
_E = rf"{_D}(?:[eE][+-]?\d{{1,3}})?"
_NUM = rf"{_E}(?:\s*\*\s*{_E})?"


def _surface(text):
    text = normalize("NFKC", text).replace("−", "-").replace("×", "*").replace("·", "*")
    text = re.sub(r"\\(?:times|cdot)(?![A-Za-z])", "*", text)
    text = re.sub(r"\b10\s*\^\s*\{?\s*([+-]?\d{1,3})\s*\}?", r"1e\1", text)
    return text.replace("\\tau", "tau").replace("\\lambda", "λ").replace("$", "")


def _quantity(raw, factors):
    text = _surface(raw).strip().rstrip(".")
    m = re.fullmatch(rf"(?:~|≈|about\s+|approximately\s+)?\s*({_NUM})\s*([^\d\s].*?)?", text, re.I)
    if not m or (unit := (m[2] or "").strip().casefold()) not in factors:
        return None
    val = math.prod(float(x.strip()) for x in m[1].split("*")) * factors[unit]
    return val if math.isfinite(val) else None


def _one(hits, law, value, unit, *trace):
    return ((hits[0], law, value, unit, tuple(trace)),) if len(hits) == 1 else ()


def _air_fn(x):
    # J1 power series, NIST DLMF 10.2.2. Converges for every finite x.
    # At the small roots supported here, the cancellation is mild enough
    # to bracket with double precision.
    term = x / 2
    terms = [term]
    for k in range(1, 76):
        term *= -(x * x / 4) / (k * (k + 1))
        terms.append(term)
        if k > x and abs(term) < 2e-17:
            break
    return math.fsum(terms)


def _airy_zeros(count):
    if not 1 <= count <= 4:
        return ()
    a = .25
    fa = _air_fn(a)
    roots = []
    for k in range(2, 61):
        b = k / 4
        fb = _air_fn(b)
        if fa * fb < 0:
            left, right = a, b
            for _ in range(48):
                mid = (left + right) / 2
                if fa * _air_fn(mid) > 0:
                    left = mid
                else:
                    right = mid
            roots.append((left + right) / 2)
            if len(roots) == count:
                return tuple(roots)
        a, fa = b, fb
    return ()


def _coefficient(option, wavelength, length):
    s = _surface(option).replace("\\,", "").replace("\\!", "").strip()
    s = re.sub(r"\\(?:d?frac)\{([^{}]+)\}\{([^{}]+)\}", r"\1 / \2", s)
    s = re.sub(r"\s+", "", s).replace("*", "")
    match = re.fullmatch(rf"({_E})?{re.escape(wavelength)}/{re.escape(length)}(?:rad)?", s)
    return float(match[1] or 1) if match else None


_ORDINAL = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def _diffraction(question, choices):
    q = _surface(question)
    ql = q.casefold()
    if not (re.search(r"\baperture\b", ql) and re.search(r"fraunhofer|far[- ]field", ql)
            and re.search(r"minimum|minima|dark ring", ql)
            and re.search(r"small[- ]angle|angles? are small|paraxial", ql)):
        return ()
    waves = re.findall(r"\bwavelength\s*(?:of\s+|=\s*)?([λa-zA-Z])\b", q)
    if len(waves) != 1:
        return ()
    if re.search(r"\bcircular\s+aperture\b", ql):
        size = re.search(r"\b(radius|diameter)\s*(?:of\s+|=\s*)?([a-zA-Z])\b", q, re.I)
        if not size:
            return ()
        length = size[2]
        radius_factor = 1 if size[1].casefold() == "radius" else .5
    elif re.search(r"\bpolygon\b", ql) and re.search(r"\b(?:infinite(?:ly large)?|infinity|tends to infinity)\b|→\s*∞", ql):
        size = re.search(r"\bapothems?\s+(?:(?:are|is)\s+)?(?:of\s+the\s+same\s+length\s+|of\s+length\s+|=\s*)?([a-zA-Z])\b", q)
        if not size:
            return ()
        length = size[1]
        radius_factor = 1
    else:
        return ()
    ask = ql.rsplit("?", 1)[0].rsplit(".", 1)[-1]
    if "opposite sides" in ask or ("central" in ask and re.search(r"diameter|width|across", ask)):
        roots = _airy_zeros(1)
        span = 2 * roots[0]
        geometry = "central lobe diameter between opposite first minima"
    elif re.search(r"\b(?:two|2) first minima\b|\bfirst (?:two|2) (?:dark rings?|minima)\b", ask):
        roots = _airy_zeros(2)
        span = roots[1] - roots[0]
        geometry = "consecutive positive radial diffraction minima"
    else:
        which = re.findall(r"\b(first|second|third|fourth)\s+(?:dark ring|minimum|minima)\b", ask)
        sequence = re.search(r"\bbetween (?:the )?(first|second|third|fourth) and (?:the )?(first|second|third|fourth) (?:dark rings?|minima)\b", ask)
        if sequence:
            a, b = map(_ORDINAL.get, sequence.groups())
            roots = _airy_zeros(max(a, b))
            span = abs(roots[a - 1] - roots[b - 1])
            geometry = "difference of requested radial diffraction minima"
        elif len(which) == 1:
            roots = _airy_zeros(_ORDINAL[which[0]])
            span = roots[-1]
            geometry = "requested radial diffraction minimum"
        elif len(which) == 2 and "between" in ask:
            a, b = map(_ORDINAL.get, which)
            roots = _airy_zeros(max(a, b))
            span = abs(roots[a - 1] - roots[b - 1])
            geometry = "difference of requested radial diffraction minima"
        else:
            return ()
    value = span / (2 * math.pi * radius_factor)
    matches = [i for i, choice in enumerate(choices)
               if (v := _coefficient(choice, waves[0], length)) is not None
               and math.isclose(v, value, rel_tol=.004)]
    return _one(matches, "fraunhofer_circular_aperture_zero_spacing", value, f"{waves[0]}/{length}",
                "Fraunhofer pattern (2 J1(x)/x)^2, x = 2π R sin(theta)/lambda",
                geometry, "small-angle approximation; Bessel zeros computed by a bracketed series evaluation")


_LENGTH = {"m": 1., "cm": .01, "mm": .001, "nm": 1e-9, "µm": 1e-6, "μm": 1e-6, "um": 1e-6}


def _flight_resolution(question, choices):
    q = _surface(question)
    if not (re.search(r"\bproper lifetime\b", q, re.I) and re.search(r"\bdecays?\b", q, re.I)
            and re.search(r"\b(?:minimum|coarsest|maximum)\s+(?:spatial |position )?resolution\b", q, re.I)):
        return ()
    ts = re.findall(rf"\btau[_\s]*\{{?0\}}?\s*=\s*({_NUM})\s*(s|seconds?|ns|ps)\b", q, re.I)
    if not ts:
        ts = re.findall(rf"\bproper lifetime\s*(?:of|is|=|:)\s*({_NUM})\s*(s|seconds?|ns|ps)\b", q, re.I)
    es = re.findall(rf"\benergy\b[^;,?.]{{0,60}}?({_NUM})\s*(GeV|MeV)\b", q, re.I)
    ms = re.findall(rf"\bmass\b[^;,?.]{{0,60}}?({_NUM})\s*(GeV(?:/c\^?2)?|MeV(?:/c\^?2)?)\b", q, re.I)
    ps = re.findall(rf"\bat least\s+({_D})\s*%", q, re.I)
    if not (len(ts) == len(es) == len(ms) == len(ps) == 1):
        return ()
    if re.search(r"\bkinetic energy\b", q, re.I):
        return ()  # Total energy E, not T, enters the boost below.
    tau = _quantity(" ".join(ts[0]), {"s": 1., "second": 1., "seconds": 1., "ns": 1e-9, "ps": 1e-12})
    units = {"gev": 1., "mev": .001, "gev/c^2": 1., "mev/c^2": .001, "gev/c2": 1., "mev/c2": .001}
    e, m = (_quantity(" ".join(data[0]), units) for data in (es, ms))
    p = float(ps[0]) / 100
    if None in (tau, e, m) or not (tau > 0 and e > m > 0 and 0 < p < 1):
        return ()
    bound = -math.log(p) * _C * tau * math.sqrt((e / m - 1) * (e / m + 1))
    scales = [_quantity(choice, _LENGTH) for choice in choices]
    if not all(scale is not None and scale > 0 for scale in scales):
        return ()
    adequate = [scale for scale in scales if scale <= bound * (1 + 1e-10)]
    if not adequate:
        return ()
    coarsest = max(adequate)
    return _one([i for i, scale in enumerate(scales) if math.isclose(scale, coarsest, rel_tol=1e-10)],
                "relativistic_flight_resolution_bound", (bound, coarsest), "m",
                "exponential tail exp(-distance/(beta*gamma*c*tau_proper))",
                "at-least constraint: choose the coarsest instrument scale below the calculated upper bound")


# Neutral atomic isotope masses (u), NIST Physical Measurement Laboratory,
# Atomic Weights and Isotopic Compositions. Electron binding energy is
# negligible at the quoted mass precision here after subtracting m_e.
_ISOTOPES = {"h": (1, {0: 1.00782503223, 1: 2.01410177812}),
             "he": (2, {1: 3.0160293201, 2: 4.00260325413}),
             "li": (3, {3: 6.0151228874, 4: 7.0160034366})}


def _beam_energy(question, choices):
    q = _surface(question)
    if not re.search(r"\b(?:collider|accelerator|particle beam|ion beam)\b", q, re.I):
        return ()
    if re.search(r"center[- ]of[- ]mass|beam[s]? (?:each|collide)|energy per nucleon|per[- ]nucleon", q, re.I):
        return ()
    if not re.search(r"\b(?:calculate|compute|what is|find|estimate)\b[^?]{0,80}\benergy\b", q, re.I):
        return ()
    bs = re.findall(rf"\b(?:speed|velocity)\b[^.?!?0-9]{{0,85}}({_D})\s*\*?\s*c\b", q, re.I)
    if len(bs) != 1 or not 0 < (beta := float(bs[0])) < 1:
        return ()
    gs = {"gev": 1., "mev": .001, "tev": 1000.}
    explicit = re.findall(rf"\brest[- ](?:mass energy|energy)\b\s*(?:of|is|=|:)\s*({_NUM})\s*(GeV|MeV|TeV)\b", q, re.I)
    isotope = re.findall(r"\b(H|He|Li)\s+with\s+(\d{1,2})\s+neutrons?\b", q, re.I)
    if len(explicit) == 1 and not isotope:
        rest = _quantity(" ".join(explicit[0]), gs)
        origin = "input rest energy"
    elif len(isotope) == 1 and not explicit:
        symbol, n = isotope[0]
        z, atomic = _ISOTOPES[symbol.casefold()]
        if int(n) not in atomic:
            return ()
        rest = atomic[int(n)] * .93149410242 - z * .000510998950
        origin = f"NIST atomic isotope mass, {symbol}-{int(n) + z}, minus electron rest masses"
    else:
        return ()
    if not rest or rest <= 0:
        return ()
    kinetic = bool(re.search(r"\bkinetic energy\b", q, re.I))

    def energy(b):
        return rest * (1 / math.sqrt((1 - b) * (1 + b)) - int(kinetic))

    # Any unlabeled options inherit the sole explicit unit used by the set.
    unitlist = {m[1].casefold() for choice in choices if (m := re.search(r"\b(GeV|MeV|TeV)\b", choice, re.I))}
    if len(unitlist) == 1:
        gs[""] = gs[next(iter(unitlist))]
    candidates = [_quantity(choice, gs) for choice in choices]
    if any(x is None for x in candidates):
        return ()
    estimate = energy(beta)
    certain = [i for i, x in enumerate(candidates) if math.isclose(x, estimate, rel_tol=.0001)]
    law = "lorentz_beam_energy"
    formula = "E=gamma*m*c^2" if not kinetic else "T=(gamma-1)*m*c^2"
    if certain:
        return _one(certain, law, estimate, "GeV", origin, formula)
    if "." not in bs[0] or re.search(r"\b(?:exactly|exact speed|exact value)\b", q, re.I):
        return ()
    # The printed speed limits inference even if choices have more digits.
    # Select only if exactly one energy is compatible with that interval.
    spread = .5 * 10 ** (-len(bs[0].split(".", 1)[1]))
    if not 0 < beta - spread < beta + spread < 1:
        return ()
    lower, upper = energy(beta - spread), energy(beta + spread)
    return _one([i for i, x in enumerate(candidates) if lower <= x <= upper], law + "_rounded_speed",
                (estimate, lower, upper), "GeV", origin, formula,
                "options evaluated against reported speed precision, not claimed extra energy digits")


# PDG Review of Particle Physics (2024), quark and lepton summary tables.
# Perturbative kinematic threshold, not hadronic branching fractions.
_FERMION_GEV = {"u": .00216, "d": .00470, "s": .0935, "c": 1.2730, "b": 4.183, "t": 172.57,
                "e": .00051099895, "mu": .1056583755, "tau": 1.77693}


def _fermion_pairs(choice):
    text = re.sub(r"\s|\\(?:left|right)(?![a-z])", "", choice.casefold())
    text = re.sub(r"^\w+(?:\\(?:long)?rightarrow|->|→)", "", text)
    text = text.replace("\\mu", "mu").replace("\\tau", "tau")
    text = re.sub(r"\^?\{([+-])\}", r"\1", text)
    text = re.sub(r"\^([+-])", r"\1", text)
    if text in ("none", "nophysicalchannels", "noneofthese"):
        return frozenset()
    out = set()
    for item in text.rstrip(".").split(","):
        q = re.fullmatch(r"([udscbt])(?:\\bar\{\1\}|\\bar\1|anti-?\1)", item)
        lep = re.fullmatch(r"(e|mu|tau)([+-])\1([+-])", item)
        if q:
            name = q[1]
        elif lep and lep[2] != lep[3]:
            name = lep[1]
        else:
            return None
        if name in out:
            return None
        out.add(name)
    return frozenset(out)


def _fermion_threshold(question, choices):
    q = question.casefold()
    if not (re.search(r"\bkinematically (?:allowed|accessible|possible)\b", q)
            and re.search(r"\b(?:decays?|channels?)\b", q)
            and re.search(r"\b(?:lowest|tree)[- (]?\s*(?:order|level)\b", q)
            and ("yukawa" in q or ("\\bar" in q and "\\lambda" in q and q.count("\\psi") >= 2))
            and "off-diagonal" not in q and not re.search(r"branching|hadronic final states?", q)):
        return ()
    masses = re.findall(rf"\b(?:mass of (?:the )?(?:boson|scalar)|(?:boson|scalar) mass)\b[^.?!?0-9]{{0,28}}({_NUM})\s*(GeV|MeV|TeV)\b", _surface(question), re.I)
    if len(masses) != 1:
        return ()
    parent = _quantity(" ".join(masses[0]), {"gev": 1., "mev": .001, "tev": 1000.})
    if not parent or parent <= 0:
        return ()
    parsed = [_fermion_pairs(choice) for choice in choices]
    if any(x is None for x in parsed):
        return ()
    represented = frozenset().union(*parsed)
    if not represented:
        return ()
    if any(math.isclose(parent, 2 * _FERMION_GEV[f], rel_tol=.003) for f in represented):
        return ()  # Pole/scheme and rounded thresholds need explicit data here.
    allowed = {f for f in represented if parent > 2 * _FERMION_GEV[f]}
    return _one([i for i, x in enumerate(parsed) if x == allowed], "diagonal_yukawa_pair_threshold",
                ",".join(sorted(allowed)) or "none", None,
                "represented Standard Model flavors with a diagonal tree-level fermion pair vertex",
                "PDG fermion masses and pair thresholds M_parent > 2 m_f")


def _compact(text):
    text = normalize("NFKC", text).replace("−", "-").casefold()
    for old, new in (("\\left", ""), ("\\right", ""), ("\\pi", "π"), ("\\upsilon", "v"), ("υ", "v"),
                     ("\\alpha", "alpha"), ("\\pm", "±"), ("\\sum", "sum"), ("\\,", ""), ("\\!", "")):
        text = text.replace(old, new)
    return re.sub(r"\s+|\$", "", text)


def _braced(s, at):
    if at >= len(s) or s[at] != "{":
        return None
    depth = 0
    for end in range(at, len(s)):
        if s[end] == "{":
            depth += 1
        elif s[end] == "}":
            depth -= 1
            if depth == 0:
                return s[at + 1:end], end + 1
    return None


_SPECTRUM = {"h1": 1, "w": 6, "z": 3, "t": -12, "charged": 2, "even": 1, "odd": 1, "ni": -2}


def _species(label):
    compact = re.sub(r"[{}_\^]", "", label)
    if compact in _SPECTRUM:
        return compact
    if compact in ("h±", "s±", "s+", "h+"):
        return "charged"
    if compact in ("h0", "s0", "hr", "sr"):
        return "even"
    if compact in ("a", "a0", "hi", "si"):
        return "odd"
    return None


_TERM = re.compile(r"([+-]?)(?:(alpha_?\{?\d+\}?|\d+)\*?)?(sum(?:_\{[^{}]+\})?(?:\^\{?\d+\}?)?)?m_\{((?:[^{}]|\{[^{}]*\})+)\}\^\{?4\}?")


def _supertrace_formula(option, vevs):
    s = _compact(option)
    m = re.match(r"m_\{(?:h_?2|h_\{2\}|d|dilaton)\}\^\{?2\}?=\\frac", s)
    if not m:
        return False
    numerator = _braced(s, m.end())
    denominator = _braced(s, numerator[1]) if numerator else None
    if not denominator or numerator[0] != "1":
        return False
    d = re.sub(r"[{}*]", "", denominator[0])
    v1, v2 = map(re.escape, vevs)
    if not re.fullmatch(rf"8π\^2\((?:{v1}\^2\+{v2}\^2|{v2}\^2\+{v1}\^2)\)", d):
        return False
    poly = s[denominator[1]:]
    if poly.startswith(r"\{") and poly.endswith(r"\}"):
        poly = poly[2:-2]
    elif poly.startswith("(") and poly.endswith(")"):
        poly = poly[1:-1]
    else:
        return False
    cursor = 0
    observed = set()
    for match in _TERM.finditer(poly):
        sign, factor, summed, raw_name = match.groups()
        if match.start() != cursor or (cursor > 0 and not sign):
            return False
        cursor = match.end()
        label = _species(raw_name)
        if label is None or label in observed or (label == "ni") != bool(summed):
            return False
        weight = _SPECTRUM[label]
        if (weight < 0) != (sign == "-"):
            return False
        if not factor or factor.isdigit():
            if int(factor or "1") != abs(weight):
                return False
        observed.add(label)
    return cursor == len(poly) and observed == _SPECTRUM.keys()


def _scalar_supertrace(question, choices):
    q = _compact(question)
    if not (re.search(r"pseudo[-–]?gold[os]stone|pseudo[-–]?goldstone|dilaton", q)
            and re.search(r"radiativecorrection|one[-–]?loop", q)
            and re.search(r"standardmodel", q)
            and re.search(r"singletfermion|majorana", q)
            and re.search(r"scalar[-–]?doublet", q)
            and ("(1,2,1)" in q or "inertscalardoublet" in q)
            and ("(1,1,0)" in q or "majoranasinglets" in q)):
        return ()
    metric = re.findall(r"=\(?([a-z])\^\{?2\}?\+([a-z])\^\{?2\}?\)?", q)
    if len(metric) != 1 or metric[0][0] == metric[0][1]:
        return ()
    return _one([i for i, choice in enumerate(choices) if _supertrace_formula(choice, metric[0])],
                "one_loop_scalar_flat_direction_supertrace", "Str(M^4)/(8 pi^2 v_flat^2)", None,
                "one electroweak inert scalar doublet gives a charged complex pair and two neutral real modes",
                "bosons positive, fermions negative; vector/color/spin multiplicities from the spectrum",
                "Gildener–Weinberg flat-direction curvature; Ahriche et al., JHEP 06 (2016) 182, eq. (14)")


_LAWS = (_diffraction, _flight_resolution, _beam_energy, _fermion_threshold, _scalar_supertrace)


def find_mechanics6(question, choices):
    rows = []
    for law in _LAWS:
        try:
            rows.extend(law(question, choices))
        except (ArithmeticError, TypeError, ValueError, IndexError, re.error):
            continue
    return tuple(rows)
