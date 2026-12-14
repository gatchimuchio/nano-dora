# SPDX-License-Identifier: Apache-2.0
"""Parameter-bound astronomy and classical wave/geometry modules.

The adapter only emits a result when exactly one offered choice is compatible
with an applicable derived relation.  Astronomical model choices and empirical
parameters have explicit sources rather than depending on answer formatting.
"""

from __future__ import annotations

import ast
import math
import re
from unicodedata import normalize


_DEC = r"(?:\d+(?:\.\d+)?|\.\d+)"
_NUM = rf"[+-]?{_DEC}(?:\s*(?:[eE]\s*[+-]?\d+|(?:[x×*]\s*)?10\s*\^\s*\(?[+-]?\d+\)?))?"
_LIGHT = 299792458.0
_PLANCK = 6.62607015e-34
_KB = 1.380649e-23
_EV = 1.602176634e-19
_LY_ALPHA_NM = 121.567
_EARTH_RHO = 5.513  # g/cm³, NASA NSSDC Earth Fact Sheet.
_SITES = {
    "paranal": -24.6276,     # https://www.eso.org/sci/facilities/paranal/astroclimate/site.html
    "la silla": -29.25,      # https://www.eso.org/sci/facilities/lasilla/site/aboutls.html
    "keck": 19.8266,         # https://legacy.ifa.hawaii.edu/mko-coordinates/coordinates.shtml
    "mauna kea": 19.8266,
}


def _text(text):
    text = re.sub(r"[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^"+m[0].translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹", "-+0123456789")), text)
    text = normalize("NFKC", text).replace("−", "-").replace("–", "-").replace("—", "-").replace("’", "'")
    text = text.replace("\\left", "").replace("\\right", "").replace("\\,", " ").replace("\\!", "").replace("$", "")
    text = text.replace(r"\(", "").replace(r"\)", "").replace(r"\times", "×").replace(r"\cdot", "*")
    text = re.sub(r"\^\s*\{\s*([+-]?\d+)\s*\}", r"^\1", text)
    return text


def _num(raw):
    clean = re.sub(r"\s+", "", raw).replace("(", "").replace(")", "")
    clean = re.sub(r"[x×*]?10\^", "e", clean, flags=re.I)
    if clean.startswith("e"):
        clean = "1" + clean
    value = float(clean)
    if not math.isfinite(value):
        raise ValueError("non-finite astronomical parameter")
    return value


def _numbers(pattern, text):
    return [_num(value) for value in re.findall(pattern, text, flags=re.I)]


def _only_number(pattern, text):
    data = _numbers(pattern, text)
    return data[0] if len(data) == 1 else None


_UNIT_EXPECTED = {
    "Gpc": {"": 1.0, "gpc": 1.0, "gigaparsec": 1.0, "gigaparsecs": 1.0,
            "mpc": .001, "megaparsec": .001, "megaparsecs": .001, "pc": 1e-9,
            "billion light years": 1/3.26156, "billion light-years": 1/3.26156, "gly": 1/3.26156},
    "g/cm³": {"g/cm^3": 1.0, "g cm^-3": 1.0, "kg/m^3": .001, "kg m^-3": .001},
    "mag": {"": 1.0, "mag": 1.0, "magnitude": 1.0, "magnitudes": 1.0},
    None: {"": 1.0, "x": 1.0, "times": 1.0, "fold": 1.0, "-fold": 1.0},
}


def _scaled_number(choice, unit):
    choice = _text(choice).strip().casefold().rstrip(".")
    choice = re.sub(r"^(?:(?:more|less) than|[~≈≃=]|about|roughly|approximately|around|by (?:a )?factor of|(?:d|m|ratio|factor|area|n)\s*[:=])\s*", "", choice).lstrip()
    match = re.fullmatch(rf"({_NUM})\s*([a-z/0-9 ^-]*)", choice)
    if not match:
        return None
    fac = _UNIT_EXPECTED.get(unit, {}).get(match[2].strip())
    return _num(match[1]) * fac if fac is not None else None


def _numeric_choice(choices, value, unit=None, *, tol=.045, exact=False):
    def compatible(choice):
        read = _scaled_number(choice, unit)
        if read is not None:
            return read == value if exact else math.isclose(read, value, rel_tol=tol, abs_tol=1e-8)
        if unit == "Gpc":
            val = _text(choice).strip().casefold().rstrip(".")
            m = re.fullmatch(rf"(?:between\s+)?({_NUM})\s*(gpc|mpc|gigaparsecs?|megaparsecs?)?\s*(?:to|-|and)\s*({_NUM})\s*(gpc|mpc|gigaparsecs?|megaparsecs?)", val)
            if m:
                a = _num(m[1])*_UNIT_EXPECTED[unit][m[2] or m[4]]
                b = _num(m[3])*_UNIT_EXPECTED[unit][m[4]]
                return a < value < b
            m = re.fullmatch(rf"(?:(?:d(?:_c)?\s*)?([<>≤≥])|(greater than|less than|larger than|smaller than))\s*({_NUM})\s*(gpc|mpc|gigaparsecs?|megaparsecs?)", val)
            if m:
                cmp = m[1] or {"greater than":">", "larger than":">", "less than":"<", "smaller than":"<"}[m[2]]
                edge = _num(m[3])*_UNIT_EXPECTED[unit][m[4]]
                return value > edge if cmp == ">" else value >= edge if cmp == "≥" else value < edge if cmp == "<" else value <= edge
        return False
    return _unique(choices, compatible)


def _unique(choices, predicate):
    matches = [i for i, choice in enumerate(choices) if predicate(choice)]
    return matches[0] if len(matches) == 1 else None


def _answer(index, law, value, unit, trace):
    return None if index is None else (index, law, value, unit, tuple(trace))


def _wavelengths(pattern, text):
    factors = {"nm":1.0, "nanometer":1.0, "nanometers":1.0, "nanometres":1.0,
               "µm":1000.0, "μm":1000.0, "um":1000.0, "angstrom":.1, "angstroms":.1, "å":.1}
    return [_num(a)*factors[b.casefold()] for a,b in re.findall(pattern+rf"({_NUM})\s*(nm|nanometers?|nanometres?|µm|μm|um|angstroms?|å)\b", text, re.I)]


def _lte(q, choices):
    s = q.casefold()
    if not re.search(r"\b(?:lte|local thermodynamic equilibrium|boltzmann (?:law|distribution))\b", s):
        return None
    if not (re.search(r"\b(?:level|state)s?\b", s) and re.search(r"\b(?:population|atoms?|occupancy|occupation)s?\b", s) and re.search(r"\b(?:factor|ratio)\b", s)):
        return None
    if re.search(r"ionization|ionisation|degeneracy (?:changes|varies)|nonequilibrium|non-lte", s):
        return None
    temps = _numbers(rf"(?<![\w.])({_NUM})\s*(?:K\b|kelvins?\b)", q)
    if len(temps) != 2 or min(temps) <= 0 or temps[0] == temps[1]:
        return None
    nat = r"(?:transition\b[^.;!?]{0,125}\bwavelength|photons?\b[^.;!?]{0,45}\bwavelength|\bwavelength(?:\s+of)?)(?:\s*(?:is|=|:|of|approximately|about|at))*\s+"
    wavelengths = _wavelengths(nat, q)
    energy = _only_number(rf"(?:energy\s+(?:gap|difference))\s*(?:is|=|of|:)?\s*({_NUM})\s*(?:J\b|joules?\b)", q)
    energyev = _only_number(rf"(?:energy\s+(?:gap|difference))\s*(?:is|=|of|:)?\s*({_NUM})\s*eV\b", q)
    gains = [e for e in (energy, (energyev*_EV if energyev is not None else None),
                        (_PLANCK*_LIGHT/(wavelengths[0]*1e-9) if len(wavelengths)==1 and wavelengths[0]>0 else None)) if e is not None]
    if len(gains) != 1 or gains[0] <= 0:
        return None
    # Infer a numerator only from a requested order or an explicit hotter/colder comparison.
    asks = re.split(r"(?i)(?:what|calculate|determine|find|how many|by which)\s+", q)
    ask = " ".join(asks[1:]).casefold()
    if not ask:
        return None
    explicit = re.search(rf"({_NUM})\s*k\s+(?:relative to|compared (?:with|to)|divided by|over|to)\s+(?:that at\s+)?({_NUM})\s*k\b", ask)
    if explicit and {_num(explicit[1]), _num(explicit[2])} == set(temps):
        t1, t2 = _num(explicit[1]), _num(explicit[2])
    elif re.search(r"(?:hotter|warm(?:er)?|higher.temperature|unspotted|without spots|not have spots|uncovered)\b[^?]{0,120}(?:compared (?:with|to)|relative to|divided by|over)[^?]{0,120}(?:cold(?:er)?|cool(?:er)?|lower.temperature|(?:has|with|covered by) (?:dark )?spots|spotted)", ask):
        t1, t2 = max(temps), min(temps)
    elif re.search(r"(?:cold(?:er)?|cool(?:er)?|lower.temperature|spotted|with spots)\b[^?]{0,120}(?:compared (?:with|to)|relative to|divided by|over)[^?]{0,120}(?:hotter|warm(?:er)?|higher.temperature|unspotted|without spots|not have spots)", ask):
        t1, t2 = min(temps), max(temps)
    else:
        return None
    if not (re.search(r"upper|higher energy|excited", s) or ("spots" in s and re.search(r"ratio decreases (?:when|with)", s))):
        return None
    ans = math.exp(gains[0]/_KB*(1/t2-1/t1))
    return _answer(_numeric_choice(choices, ans), "lte_boltzmann_temperature_ratio", ans, None,
                   ("upper/lower level population ratio ∝ exp(-ΔE/(kT))", f"ΔE={gains[0]:.9g} J", f"T numerator={t1:g} K, denominator={t2:g} K"))


def _cosmology(q, choices):
    s = q.casefold()
    if not re.search(r"\bcomoving distance\b", s) or not re.search(r"\bflat\b", s):
        return None
    if not re.search(r"(?:lambda|λ)[\s-]*cdm|\bflat flrw|\bflat cosmolog", s):
        return None
    if re.search(r"radiation density|evolv(?:ing|es) dark energy|not flat|not a cosmological constant", s):
        return None
    hubble = _only_number(rf"(?:hubble constant|h_?0)\s*(?:is|=|of|:)?\s*({_NUM})\s*km(?:\s*/\s*s|\s+s(?:\^?-?1)?)(?:\s*/\s*mpc|\s+mpc(?:\^?-?1)?)", q)
    matter = _only_number(rf"(?:matter density(?: parameter)?|omega[_ ]?m|Ω[_ ]?m)\s*(?:is|=|of|:)?\s*({_NUM})", q)
    dark = _only_number(rf"(?:dark energy density(?: parameter)?|cosmological constant density(?: parameter)?|omega[_ ]?(?:lambda|Λ)|Ω[_ ]?Λ)\s*(?:is|=|of|:)?\s*({_NUM})", q)
    if hubble is None or matter is None or dark is None or not (hubble>0 and 0<matter<=1 and 0<=dark<1 and math.isclose(matter+dark,1,abs_tol=.002)):
        return None
    redshift = _only_number(rf"\b(?:redshift|z)\s*(?:is|=|of|:)\s*({_NUM})\b", q)
    if redshift is None:
        observed = _wavelengths(r"\b(?:observed(?: wavelength)?|peak at wavelength|break at wavelength|observed at|dropout at)(?:\s+(?:is|at|of|about|approximately)|\s*[:=])*\s+", q)
        rest = _wavelengths(r"\b(?:rest|emitted|laboratory)[ -]*(?:frame[ -]*)?wavelength(?:\s+(?:is|of|about)|\s*[:=])*\s+", q)
        if len(rest)==1:
            lambda0 = rest[0]
        elif not rest and "lyman limit" in s:
            lambda0 = 91.176
        elif not rest and (re.search(r"lyman[ -]*(?:alpha|α)|gunn[ -]*peterson", s) or
                              ("quasar" in s and re.search(r"(?:shorter|blueward|below) wavelengths?[^.]{0,125}flux[^.]{0,45}(?:drops?|falls?|decreases?|disappears?)|flux[^.]{0,70}(?:drop|attenuat|absorb)[^.]{0,60}(?:blueward|shorter wavelength)", s))):
            lambda0 = _LY_ALPHA_NM  # https://ned.ipac.caltech.edu/level5/Sept01/Rauch/Rauch1.html
        else:
            return None
        if not (len(observed)==1 and lambda0>0):
            return None
        redshift = observed[0]/lambda0-1
        if lambda0 == _LY_ALPHA_NM and not re.search(r"lyman[ -]*(?:alpha|α)|gunn[ -]*peterson",s) and redshift < 2:
            return None
    if not (0 < redshift < 25):
        return None
    # Simpson quadrature of the flat matter+Λ relation on [0,z].
    n = 1024
    h = redshift/n
    def metric(z):
        return 1/math.sqrt(matter*(1+z)**3+dark)
    integral = h/3*(metric(0)+metric(redshift)+sum((4 if i%2 else 2)*metric(i*h) for i in range(1,n)))
    value = (_LIGHT/1000/hubble*integral)/1000
    return _answer(_numeric_choice(choices,value,"Gpc",tol=.06), "flat_flrw_comoving_distance",value,"Gpc",
                   (f"z={redshift:.8g}",f"H0={hubble:g} km/s/Mpc; Ωm={matter:g}; ΩΛ={dark:g}","D_C=(c/H0)∫₀ᶻ dz'/sqrt(Ωm(1+z')³+ΩΛ)"))


def _airysmall(q, choices):
    s=q.casefold()
    if not ("aperture" in s and re.search(r"\b(?:far[ -]field|fraunhofer)\b",s) and re.search(r"\b(?:minima|minimae|nulls?|dark rings?)\b",s) and re.search(r"\b(?:small angle|angles are small|paraxial)\b|sin\s*(?:θ|theta)\s*[≈~=]",s)):
        return None
    circ = re.search(r"\b(?:circular|round|disk[ -]shaped)\s+aperture\b|\baperture\s+(?:is\s+)?(?:circular|round)\b",s)
    polygon = re.search(r"\bpolygon\b",s) and re.search(r"\bapothem(?:s)?\b",s) and re.search(r"\b(?:n\s*(?:is|becomes|goes to|approaches|tends to|→|->)\s*(?:infinit(?:e|ely large|y)|∞)|infinitely many sides)\b",s)
    if not (circ or polygon) or not re.search(r"\bwavelength\b",s):
        return None
    radial = re.search(r"\b(?:radius|apothem(?:s)?)[^.;?,\n]{0,35}?\b([a-z])\b(?:[ .;,!?]|$)",s)
    diameter = re.search(r"\bdiameter\s*(?:of|=)?\s*([a-z])\b",s)
    if radial is None and diameter is None:
        return None
    if re.search(r"between\s+(?:the\s+)?(?:first two|first and second|1st and 2nd)\s+(?:minima|nulls|dark rings)", s):
        fact = 7.0155866698 - 3.8317059702
    elif re.search(r"(?:angle|position|angular radius)[^.?!]{0,45}(?:first|1st)\s+(?:minimum|null|dark ring)",s):
        fact = 3.8317059702
    elif re.search(r"(?:angle|position|angular radius)[^.?!]{0,45}(?:second|2nd)\s+(?:minimum|null|dark ring)",s):
        fact = 7.0155866698
    else:
        return None
    unscaled = fact/(2*math.pi)
    symbol = radial[1] if radial else diameter[1]
    magnitude = unscaled if radial else 2*unscaled
    def checker(candidate):
        val = _small_expression(candidate, {symbol:1.0, "lambda":1.0})
        # Check both homogeneities as well as the numerical coefficient, so a
        # dimensionless constant cannot masquerade as an optical angle.
        scaled_wave = _small_expression(candidate, {symbol:1.0, "lambda":2.0})
        scaled_radius = _small_expression(candidate, {symbol:2.0, "lambda":1.0})
        return (val is not None and scaled_wave is not None and scaled_radius is not None and
                math.isclose(val,magnitude,rel_tol=.04) and math.isclose(scaled_wave/val,2,rel_tol=1e-8) and math.isclose(scaled_radius/val,.5,rel_tol=1e-8))
    return _answer(_unique(choices,checker),"fraunhofer_circular_aperture_minima",f"{magnitude:.9g} λ/{symbol}","rad",
                   ("Fraunhofer amplitude ∝ J₁(x)/x", "x=2πr sinθ/λ; x at dark rings solves J₁(x)=0", f"zero separation/position = {fact:g}"))


def _small_expression(candidate, symbols):
    term = _text(candidate).strip().casefold().rstrip(".")
    term = re.sub(r"^(?:(?:angular (?:distance|separation|radius)|\Delta ?[θΘ]|delta[ _]*theta|theta|[θΘ])\s*[:=]|approximately\s+|~|≈)", "", term, flags=re.I).strip()
    term = re.sub(r"\s*(?:radians?|rad)\s*$", "", term)
    term = term.replace(r"\lambda","lambda").replace("λ","lambda").replace(r"\pi","pi").replace("π","pi").replace("×","*").replace("·","*")
    for _ in range(3):
        term = re.sub(r"\\(?:d?frac|tfrac)\s*\{([^{}]+)\}\s*\{([^{}]+)\}",r"((\1)/(\2))",term)
    term = term.replace("{","(").replace("}",")").replace("^","**")
    term = re.sub(r"(?<=[\d)])\s*(?=[a-z(])|(?<=[a-z)])\s+(?=[a-z(])", "*", term)
    term = term.replace("lambdapi","lambda*pi").replace("pilambda","pi*lambda").replace(" ","")
    # lambda is a Python keyword, not a name, so replace only after lexing.
    term = re.sub(r"\blambda\b","wl",term)
    symbols = {**symbols,"wl":symbols.get("lambda",1.0),"pi":math.pi}
    if len(term)>140:
        return None
    def value(node):
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            return float(node.value)
        if isinstance(node,ast.Name) and node.id in symbols:
            return symbols[node.id]
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            return value(node.operand)*(-1 if isinstance(node.op,ast.USub) else 1)
        if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.Mult,ast.Div,ast.Add,ast.Sub,ast.Pow)):
            a,b=value(node.left),value(node.right)
            if isinstance(node.op,ast.Mult): return a*b
            if isinstance(node.op,ast.Div): return a/b
            if isinstance(node.op,ast.Add): return a+b
            if isinstance(node.op,ast.Sub): return a-b
            if a>=0 and abs(b)<12: return a**b
        raise ValueError("unsupported astronomical expression")
    try:
        tree=ast.parse(term,mode="eval")
        if sum(1 for _ in ast.walk(tree))>44:
            return None
        result=value(tree.body)
        return result if math.isfinite(result) else None
    except (SyntaxError,ValueError,ArithmeticError):
        return None


def _metric_area(q, choices):
    s=q.casefold()
    if not re.search(r"\b(?:metric|conformal)\b",s) or not re.search(r"\barea\b",s):
        return None
    g = re.search(rf"(?:ds\s*\^\s*2|metric factor)\s*=\s*\\frac\s*\{{\s*({_NUM})\s*\}}\s*\{{\s*(?:\\bigl|\\bigr)?\(?\s*({_NUM})\s*-\s*x\s*\^2\s*-\s*y\s*\^2\s*\)?\s*(?:\^\s*([12]))?\s*\}}\s*\(\s*dx\s*\^2\s*\+\s*dy\s*\^2\s*\)",q,re.I)
    if g is None:
        g = re.search(rf"(?:ds\s*\^\s*2|metric factor)\s*=\s*({_NUM})\s*/\s*\(\s*({_NUM})\s*-\s*x\s*\^2\s*-\s*y\s*\^2\s*\)\s*(?:\^\s*([12]))?\s*\*?\s*\(\s*dx\s*\^2\s*\+\s*dy\s*\^2\s*\)",q,re.I)
    rho = _only_number(rf"(?:radius\s*(?:r\s*=|is|of|=)?|\br\s*=)\s*({_NUM})",q)
    if g is None or rho is None:
        return None
    k, r2, power = _num(g[1]), _num(g[2]), int(g[3] or 1)
    if min(k,r2,rho)<=0 or rho*rho-r2 > 1e-10:
        return None
    if math.isclose(rho*rho,r2,rel_tol=1e-12):
        def isinf(c):
            c=_text(c).strip().casefold().rstrip(".")
            return re.fullmatch(r"(?:the area is )?(?:[+]?∞|[+]?\\infty|infinity|infinite|divergent|diverges(?: to (?:positive )?infinity)?)",c) is not None
        return _answer(_unique(choices,isinf),"radial_conformal_metric_area","infinite",None,
                       ("dA=sqrt(det g) dx dy=K r/(B−r²)^p dr dφ",f"power={power}, coordinate radius reaches sqrt(B)"))
    answer=math.pi*k*(math.log(r2/(r2-rho*rho)) if power==1 else (1/(r2-rho*rho)-1/r2))
    def valid(c):
        val=_small_expression(c,{})
        return val is not None and math.isclose(val,answer,rel_tol=.04)
    return _answer(_unique(choices,valid),"radial_conformal_metric_area",answer,None,
                   ("dA=K r/(B-r²)^p dr dφ",f"K={k:g}; B={r2:g}; p={power}; r={rho:g}"))


def find_astronomical(question, choices):
    """Emit only uniquely supported astronomy or optics derivations."""
    if not isinstance(question,str) or not 0<len(question)<=10000 or len(choices)<2:
        return ()
    if any(not isinstance(c,str) or len(c)>2500 for c in choices):
        return ()
    q=_text(question)
    found=[]
    for solver in (_lte,_cosmology,_airysmall,_metric_area):
        try:
            item=solver(q,choices)
        except (ValueError,ArithmeticError):
            continue
        if item is not None:
            found.append(item)
    return tuple(found) if len({row[0] for row in found})<=1 else ()
