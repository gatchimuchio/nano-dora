# SPDX-License-Identifier: Apache-2.0
"""Compare exact and low-speed two-body kinematics from supplied masses."""

from fractions import Fraction
import re
from unicodedata import normalize

_NUMBER = r"(?:\d{1,12}(?:\.\d{1,8})?|\.\d{1,8})"
_UNITS = {"ev":1,"kev":1000,"mev":10**6,"gev":10**9,"tev":10**12}
_UNIT = "|".join(_UNITS)


def compare_two_body_kinetic(parent, mass_fraction, ratio):
    """Heavy/light rest-energy ratio and total fragment/parent rest-energy ratio."""
    if parent<=0 or not 0<mass_fraction<1 or ratio<=1:
        raise ValueError("invalid two-body breakup kinematics")
    total=parent*mass_fraction
    q=parent-total
    light=total/(1+ratio)
    heavy=total-light
    classical=q*light/total
    exact=q*(q+2*light)/(2*parent)
    return heavy,light,exact,classical


def find_two_body6(question,choices):
    q=" ".join(normalize("NFKC",question).casefold().split())
    if len(q)>1700 or not ("at rest" in q and re.search(r"\btwo\s+(?:fragments|products|daughters|particles|bodies)\b",q) and
                           re.search(r"\b(?:difference|discrepancy|error)\b",q) and
                           re.search(r"\b(?:classical|non-relativistic|newtonian)\b",q) and
                           re.search(r"\b(?:more massive|heavier|heavy fragment's)\b",q) and
                           re.search(r"\bkinetic energy\b",q)):
        return ()
    # Both rest masses must be captured by the supplied ratio and total.
    # Additional fragments/radiation are out of scope for this comparison.
    if re.search(r"\b(?:radiat\w*|emits a photon|neutrino\w*|also produc\w*)\b",q):
        return ()
    rest=re.findall(rf"\brest[- ]mass energy\s*(?:of|=|is|:)\s*({_NUMBER})\s*({_UNIT})\b",q)
    proportions=re.findall(rf"\b({_NUMBER})\s*% of the (?:initial|parent|original) (?:rest[- ])?mass\b",q)
    ratios=re.findall(rf"\b({_NUMBER})\s*times\s+(?:(?:as|more) massive|the rest mass)\b",q)
    if not len(rest)==len(proportions)==len(ratios)==1:
        return ()
    parent=Fraction(rest[0][0])*_UNITS[rest[0][1]]
    mass_fraction=Fraction(proportions[0])/100
    ratio=Fraction(ratios[0])
    heavy,light,exact,classical=compare_two_body_kinetic(parent,mass_fraction,ratio)
    gap=exact-classical
    def match(c):
        m=re.fullmatch(rf"\s*({_NUMBER})\s*({_UNIT})\.?\s*",normalize("NFKC",c).lower())
        if not m:
            return False
        factor=_UNITS[m[2]]
        places=len(m[1].split(".")[-1]) if "." in m[1] else 0
        return abs(Fraction(m[1])*factor-gap)<=Fraction(factor,2*10**places)
    selected=[i for i,c in enumerate(choices) if match(c)]
    if len(selected)!=1:
        return ()
    return ((selected[0],"two_body_relativistic_vs_classical_kinetic_energy",float(gap/10**6),"MeV",
             (f"parent={float(parent):g} eV", f"heavy={float(heavy):g} eV; light={float(light):g} eV",
              f"exact={float(exact):g} eV; classical={float(classical):g} eV",
              "equal_opposite_momenta_and_energy_conservation_in_parent_rest_frame")),)
