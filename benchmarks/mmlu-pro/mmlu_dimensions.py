# SPDX-License-Identifier: Apache-2.0
"""Dimensional algebra using SI base dimensions and quantity definitions.

Dimensions are exponent vectors, not answer strings. Only explicit dimension
or SI-unit requests are admitted, and all alternatives must parse.
"""
from __future__ import annotations

import re

# (mass, length, time, electric current, temperature, amount, luminous intensity)
_ZERO = (0,) * 7
_BASE = {k: tuple(int(i == j) for i in range(7))
         for j, k in enumerate(("M", "L", "T", "I", "K", "N", "J"))}


def _add(a, b, factor=1):
    return tuple(x + factor*y for x,y in zip(a,b))


def _mul(a, n):
    return tuple(x*n for x in a)


def _eval(text, symbols):
    """Bounded grammar: factor products and explicitly grouped quotients."""
    text = text.strip().replace("−", "-").replace("·", "*").replace("×", "*")
    text = text.replace("$", "").replace(r"\left", "").replace(r"\right", "")
    text = re.sub(r"\\(?:mathrm|text)\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\(?:cdot|times)\b", "*", text)
    text = re.sub(r"\^\{([+-]?\d+)\}", r"^\1", text)
    # Only un-nested fraction groups. Reject any unparsed TeX.
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", text)
    text = text.replace("[", "(").replace("]", ")").strip()
    if symbols is _BASE:
        text = re.sub(r"[MLTIKNJ]{2,}", lambda a: " ".join(a[0]), text)
    if not 1 <= len(text) <= 128:
        raise ValueError
    token = re.compile(r"\s*([A-Za-z]+|[+-]?\d+|[*/^()])")
    tokens, pos = [], 0
    while pos < len(text):
        m = token.match(text, pos)
        if not m:
            raise ValueError
        tokens.append(m[1])
        pos = m.end()
    if len(tokens) > 64:
        raise ValueError
    end = len(tokens)
    pos = 0
    def factor():
        nonlocal pos
        if pos == end:
            raise ValueError
        t = tokens[pos]
        pos += 1
        if t == "(":
            d = product()
            if pos >= end or tokens[pos] != ")":
                raise ValueError
            pos += 1
        elif t == "1":
            d = _ZERO
        else:
            d = symbols[t]
        if pos < end and tokens[pos] == "^":
            pos += 1
            n = int(tokens[pos])
            pos += 1
            if abs(n) > 12:
                raise ValueError
            d = _mul(d,n)
        return d
    def product():
        nonlocal pos
        d = factor()
        while pos < end and tokens[pos] != ")":
            op = tokens[pos]
            if op in ("*", "/"):
                pos += 1
            d = _add(d,factor(),-1 if op == "/" else 1)
            # A/B C without parentheses is ambiguous; insist on grouping.
            if op == "/" and pos < end and tokens[pos] != ")":
                raise ValueError
        return d
    d = product()
    if pos != end or any(abs(x)>24 for x in d):
        raise ValueError
    return d


# Standard physical definitions in terms of independent base quantities.
_DEFINITIONS = {
    "area": "L^2", "volume": "L^3", "velocity": "L/T", "speed": "L/T",
    "acceleration": "L/T^2", "frequency": "1/T", "density": "M/L^3",
    "momentum": "M L/T", "linear momentum": "M L/T", "angular momentum": "M L^2/T",
    "moment of inertia": "M L^2", "force": "M L/T^2", "impulse": "M L/T",
    "work": "M L^2/T^2", "energy": "M L^2/T^2", "kinetic energy": "M L^2/T^2",
    "potential energy": "M L^2/T^2", "torque": "M L^2/T^2", "power": "M L^2/T^3",
    "pressure": "M/(L T^2)", "stress": "M/(L T^2)", "young's modulus": "M/(L T^2)",
    "bulk modulus": "M/(L T^2)", "surface tension": "M/T^2",
    "spring constant": "M/T^2", "dynamic viscosity": "M/(L T)",
    "kinematic viscosity": "L^2/T", "diffusion coefficient": "L^2/T",
    "gravitational constant": "L^3/(M T^2)", "universal gravitational constant": "L^3/(M T^2)",
    "planck's constant": "M L^2/T", "specific heat capacity": "L^2/(T^2 K)",
    "heat capacity": "M L^2/(T^2 K)", "thermal conductivity": "M L/(T^3 K)",
    "electric charge": "I T", "electric field": "M L/(I T^3)",
    "electric potential": "M L^2/(I T^3)", "potential difference": "M L^2/(I T^3)",
    "voltage": "M L^2/(I T^3)", "electrical resistance": "M L^2/(I^2 T^3)",
    "electrical resistivity": "M L^3/(I^2 T^3)", "capacitance": "I^2 T^4/(M L^2)",
    "inductance": "M L^2/(I^2 T^2)", "magnetic flux": "M L^2/(I T^2)",
    "magnetic flux density": "M/(I T^2)", "magnetic field strength": "I/L",
    "permittivity": "I^2 T^4/(M L^3)", "permeability": "M L/(I^2 T^2)",
    "strain": "1", "refractive index": "1", "coefficient of friction": "1",
    "relative density": "1", "poisson's ratio": "1",
}
_SI = {k: _BASE[v] for k,v in zip(
       ("kg","m","s","A","K","mol","cd"),("M","L","T","I","K","N","J"))}
for symbol,quantity in (
    ("Hz","frequency"),("N","force"),("Pa","pressure"),("J","energy"),("W","power"),
    ("C","electric charge"),("V","voltage"),("F","capacitance"),("ohm","electrical resistance"),
    ("Wb","magnetic flux"),("T","magnetic flux density"),("H","inductance")):
    _SI[symbol] = _eval(_DEFINITIONS[quantity], _BASE)
_SI["S"] = _mul(_SI["ohm"],-1)
_SI["rad"] = _SI["sr"] = _ZERO
_ALIASES = {"kilogram":"kg","metre":"m","meter":"m","second":"s","ampere":"A","kelvin":"K",
            "mole":"mol","candela":"cd","newton":"N","pascal":"Pa","joule":"J","watt":"W",
            "coulomb":"C","volt":"V","farad":"F","weber":"Wb","tesla":"T","henry":"H",
            "hertz":"Hz","siemens":"S"}
for name,symbol in _ALIASES.items():
    _SI[name] = _SI[symbol]
    _SI[name+"s"] = _SI[symbol]
_SI["Ω"] = _SI["ohm"] # normalized below


def infer(question, choices):
    if len(question)>500 or not 2<=len(choices)<=26:
        return
    q = " ".join(question.casefold().replace("’","'").split()).rstrip(".?")
    m = re.fullmatch(r"(?:what (?:is|are) (?:the )?|find (?:the )?|determine (?:the )?|"
                     r"which of the following (?:is|are) (?:the )?)"
                     r"(dimension(?:s|al formula)?|si (?:base )?units?) (?:of|for) (?:the )?(.+)",q)
    if not m or m[2] not in _DEFINITIONS:
        return
    definition = _DEFINITIONS[m[2]]
    dimension = _eval(definition,_BASE)
    units = m[1].startswith("si ")
    try:
        values = []
        for c in choices:
            t = c.strip().replace("Ω","ohm")
            if t.casefold() in ("dimensionless","no dimensions","unitless"):
                d = _ZERO
            else:
                d = _eval(t, ({k: _SI[k] for k in ("kg","m","s","A","K","mol","cd")} if "base" in m[1] else _SI) if units else _BASE)
            values.append(d)
    except (ValueError, KeyError, IndexError):
        return
    hits = [i for i,d in enumerate(values) if d==dimension]
    if len(hits)==1:
        return hits[0],"dimensions_si" if units else "dimensions_formula",m[2]+"="+definition,str(dimension)
