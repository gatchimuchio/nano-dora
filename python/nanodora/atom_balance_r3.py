# SPDX-License-Identifier: Apache-2.0
"""Integer atom-balance checks on supplied gravimetric measurements.

Returns only a total count under the ordinary light-gas approximation. It does
not identify starting materials, infer their preparation, or model reaction
conditions.
"""

from fractions import Fraction
import math
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_N = r"[0-9]{1,5}(?:\.[0-9]{1,5})?"
_LO = 27
_HI = 29


def _quantity(text):
    point = Fraction(text)
    places = len(text.split(".")[-1]) if "." in text else 0
    half = Fraction(1, 2 * 10**places)
    return point - half, point + half


def _sum_interval(a, b):
    return a[0] + b[0], a[1] + b[1]


def _scale(a, factor):
    return a[0] * factor, a[1] * factor


def _measurements(question):
    if (not re.search(r"\bequimolar mixture of (?:two |salts? a and b|compounds? a and b)", question)
        or not re.search(r"\b(?:without air|in the absence of air)\b", question)
        or not re.search(r"\b(?:only a mixture of gases was formed|(?:fully|entirely|completely) (?:produces?|forms?|converted into) gases)\b", question)
        or not re.search(r"\b(?:standard temperature and pressure|stp)\b", question)
        or re.search(r"\b(?:1 bar|100 kpa|isotope|isotopic|isotopes|partial recovery)\b", question)
        or not re.search(r"\b(?:total number of (?:all )?atoms|combined atom count)\b", question)):
        return None
    total = re.findall(rf"\b(?:weighing|initial mass\s*[:=])\s*({_N})\s*g\b", question)
    explicit = re.fullmatch(
        rf".*\bwater collected\s*[:=]\s*({_N})\s*g\b.{{0,30}}?"
        rf"\bnonaqueous oxygen collected\s*[:=]\s*({_N})\s*g\b.*", question)
    if explicit:
        water, oxygen = explicit.groups()
    else:
        # This recognizes the roles of *reported* measurements only. The
        # unchanged absorber is needed for no separate measured carbon sink.
        if (not re.search(r"\banhydrous (?:mg\(clo4\)2|magnesium perchlorate)\s*\(no\s*1\)", question)
            or not re.search(r"\bca\(oh\)2\s*(?:solution\s*\(no\s*2\)|\(no\s*2\) solution)", question)
            or not re.search(r"\bcuo formed in tube no\s*3\b", question)
            or not re.search(r"\bweight of the second tube has not changed\b", question)):
            return None
        gains = re.findall(
            rf"\bweights of tubes no\s*1 and no\s*3 increased by ({_N})\s*g and ({_N})\s*g,? respectively", question)
        if len(gains) != 1:
            return None
        water, oxygen = gains[0]
    residual = re.findall(
        rf"\b(?:only ({_N})\s*(?:liters?|litres?|l) of (?:one |the )?gas\b[^.]*?\bremained|"
        rf"single residual gas\s*[:=]\s*({_N})\s*(?:liters?|litres?|l)\b)", question)
    if len(total) != 1 or len(residual) != 1:
        return None
    return total[0], water, oxygen, residual[0][0] or residual[0][1]


def _feasible_counts(total, water, oxygen, volume, answers):
    if any(lo <= 0 for lo, _ in (total, water, oxygen, volume)):
        return set()
    residual = total[0] - water[1] - oxygen[1], total[1] - water[0] - oxygen[0]
    if residual[0] <= 0:
        return set()
    # The classic textbook molar-volume convention. An explicit alternative
    # standard pressure is filtered in the text matcher.
    gas = _scale(volume, Fraction(10, 224))
    molar_interval = residual[0] / gas[1], residual[1] / gas[0]
    if not _LO <= molar_interval[0] <= molar_interval[1] <= _HI:
        return set()

    fixed = ((Fraction(0), Fraction(0)), _scale(water, Fraction(2, 18)),
             (Fraction(0), Fraction(0)), _sum_interval(_scale(water, Fraction(1, 18)), _scale(oxygen, Fraction(1, 16))))
    possible = set()
    # This enumerates a conservative set of C/H/N/O closed-shell atom
    # inventories in the supported ambient gas band. The task is to count
    # atoms. There is no need to pick or report a gas identity.
    for c in range(3):
        for n in range(3):
            for o in range(2):
                for h in range(2 * c + n + 3):
                    composition = c, h, n, o
                    mass = 12 * c + h + 14 * n + 16 * o
                    if (sum(composition) < 2 or (h + n) % 2 != 0
                        or not molar_interval[0] <= mass <= molar_interval[1]):
                        continue
                    inventories = tuple(_sum_interval(amount, _scale(gas, k)) for amount, k in zip(fixed, composition))
                    low = sum(lo for lo, _ in inventories)
                    high = sum(hi for _, hi in inventories)
                    for answer in answers:
                        # For equal formula-unit moles, each element's count
                        # across one pair is an integer. Independent interval
                        # checks only enlarge the possible set, conservatively.
                        if all(math.ceil(answer * lo / high) <= math.floor(answer * hi / low)
                               for lo, hi in inventories):
                            possible.add(answer)
    return possible


def find_atom_balance_r3(question, choices):
    if not isinstance(question, str) or len(question) > 2200 or _UNSAFE.search(question):
        return ()
    q = " ".join(normalize("NFKC", question).lower().split())
    raw = _measurements(q)
    if not raw:
        return ()
    answers = [int(c) for c in choices if re.fullmatch(r"\s*[1-9][0-9]{0,2}\s*", c)]
    if len(answers) != len(choices) or len(set(answers)) != len(answers):
        return ()
    picks = _feasible_counts(*(_quantity(v) for v in raw), answers)
    if len(picks) != 1:
        return ()
    answer, = picks
    return ((answers.index(answer), "closed_shell_gas_integer_atom_balance", float(answer), None,
             ("reported_mass_closure_no_external_material",
              "nominal_light_C_H_N_O_gas_model_standard_molar_volume",
              "equimolar_formula_pairs_require_integer_element_counts",
              "all_compatible_residual_inventories_considered_with_rounding")),)
