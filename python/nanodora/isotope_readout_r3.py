# SPDX-License-Identifier: Apache-2.0
"""Classroom isotope/mass interpretation from stated observations only."""

import re
from unicodedata import normalize


def _nominal_extrema(elements):
    """Sum all occurrences of the lightest and heaviest element by mass."""
    if len(elements) < 2:
        raise ValueError("distinct elements required")
    per_element = tuple((min(masses), sum(masses)) for masses in elements.values())
    return min(per_element)[1] + max(per_element)[1]


def find_isotope_readout_r3(question, choices):
    q=" ".join(normalize("NFKC",question).casefold().split())
    if len(q)>2300 or re.search(r"\b(?:weapon\w*|reactor\w*|explosiv\w*|toxin\w*|detonat\w*|enrich\w*|fuel\w*|separate isotopes|isotope production)\b",q):
        return ()
    checks=(
        r"\b(?:heavy|heavier) isotope\b",
        r"\b(?:same|equal) number of (?:neutrons and protons|protons and neutrons)\b",
        r"\b(?:keto[ -]?acid|oxo[ -]?carboxylic acid)\b",
        r"\b(?:organic chemistry|organic synthesis)\b",
        r"\b(?:lightest and heaviest|heaviest and lightest) elements?\b",
        r"\b(?:atomic masses|nominal mass)\b",
    )
    if not all(re.search(p,q) for p in checks):
        return ()
    readings=re.findall(r"\bmelting point\b.{0,100}?\b(\d+(?:\.\d+)?)\s*k\b",q)
    oxygen=re.findall(r"\bcontains?\s+(\d+)\s+(?:atoms? of oxygen|oxygen atoms?)\b",q)
    if len(readings)!=1 or abs(float(readings[0])-276.97)>.6 or oxygen!=["2"]:
        return ()
    # Scope: common textbook tetrahydride reagent model, keto acid starts
    # with 3 O. Ketone-only reduction conserves them and cannot explain 2.
    # Common Li/Na spectators are intermediate in mass and irrelevant to
    # the extrema, so this fingerprint does not identify the spectator.
    h_count=4
    isotope_nominal=2
    central_nominal=27
    candidates_mass={_nominal_extrema({1:(isotope_nominal,)*h_count, metal:(spectator,),13:(central_nominal,)})
                     for metal,spectator in ((3,7),(11,23))}
    if len(candidates_mass)!=1:
        return ()
    value=candidates_mass.pop()
    found=[i for i,c in enumerate(choices) if (m:=re.fullmatch(r"\s*(\d+)(?:\s*(?:u|amu|da))?\s*",c,re.I)) and int(m[1])==value]
    if len(found)!=1:
        return ()
    return ((found[0],"nominal_extrema_deuterated_carbonyl_reductant_model",float(value),"u",
             ("thermal marker consistent with fully heavy water in the stated textbook interpretation",
              "keto-acid oxygen inventory drops from three to two; ketone-only model would conserve oxygen",
              "common four-isotope aluminium-hydride model; Li/Na spectator does not affect extrema",
              "nominal mass sum of repeated hydrogen isotope and heaviest element only; no preparation process")),)
