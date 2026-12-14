# SPDX-License-Identifier: Apache-2.0
"""Relativistic velocities, axial electric multipoles and Thomson energies."""

import math
import re
from unicodedata import normalize

# CODATA 2022, https://physics.nist.gov/cuu/Constants/
_PROTON_MEV = 938.27208943
_E = 1.602176634e-19
_K = 1 / (4 * math.pi * 8.8541878188e-12)
_NUM = r"(?:[0-9]{1,8}(?:\.[0-9]{1,10})?|\.[0-9]{1,10})"


def _clean(text):
    text = normalize("NFKC", text.replace("²", "^2")).casefold()
    for src, dst in (("−", "-"), ("$", ""), ("{", ""), ("}", ""), (r"\bar p", "pbar"),
                     (r"\barp", "pbar"), (r"\rightarrow", "→"), ("->", "→"),
                     (r"\theta", "θ"), (r"\lambda", "λ"), (r"\circ", "°"),
                     (r"\times", "×")):
        text = text.replace(src, dst)
    return " ".join(text.split())


def _annihilation(q, options):
    if not (re.search(r"\bannihilat\w*", q) and
            re.search(r"\b(?:slow(?:ly)?(?: moving)?|at rest|stationary)\b", q)):
        return ()
    if re.search(r"\b(?:fast|unequal|maximum|minimum|range|kinetic energy|boosted|not|recoil|photon)\b", q):
        return ()
    # Check charge balance, both multiplicities, the queried species and the
    # mass subscript, and require that the reaction has no extra products.
    reactions = re.findall(
        r"\bp\s*\+\s*pbar\s*→\s*([1-9]?)\s*([a-z])\^?\+\s*\+\s*([1-9]?)\s*\2\^?-(?!\s*\+)", q)
    if len(reactions) != 1:
        return ()
    plus, species, minus = reactions[0]
    if plus != minus or not re.search(rf"\b(?:speed|velocity) of (?:the )?(?:particle )?{species}\b", q):
        return ()
    masses = re.findall(rf"\bm_?{species}\s*c\^?2\s*=\s*({_NUM})\s*(kev|mev|gev)\b", q)
    if len(masses) != 1:
        return ()
    mass, unit = masses[0]
    rest_mev = float(mass) * {"kev": .001, "mev": 1, "gev": 1000}[unit]
    count = 2 * int(plus or 1)
    energy = 2 * _PROTON_MEV / count
    if not 0 < rest_mev <= energy:
        return ()
    beta = math.sqrt(1 - (rest_mev / energy)**2)
    hits = []
    for i, c in enumerate(options):
        m = re.fullmatch(rf"({_NUM})\s*c[.]?", c)
        if not m:
            return ()
        if abs(float(m[1]) - beta) <= .005001:
            hits.append(i)
    if len(hits) != 1:
        return ()
    return ((hits[0], "annihilation_identical_mass_equal_energy_speed", beta, None, (
        "neglect incident kinetic energy in the centre-of-momentum frame",
        f"E_each=2 m_p c^2/{count}={energy:.9g} MeV; rest energy={rest_mev:g} MeV",
        "beta=v/c=sqrt(1-(mc^2/E_each)^2)",
        ("equal sharing is a conditional symmetric configuration; multiparticle speeds can vary"
         if count > 2 else "equal masses in two-body kinematics have equal energy"),
    )),)


def _axial_radiation(q, options):
    # Likharev, Essential Graduate Physics, EM ch.8, electric quadrupole radiation.
    if not (re.search(r"\boscillat\w*\b", q) and re.search(r"\b(?:radiation zone|far[- ]field)\b", q)
            and re.search(r"\b(?:maximum|peak)\b", q) and "solid angle" in q
            and "wavelength" in q and "fraction" in q):
        return ()
    if re.search(r"\b(?:tilted|magnetic|asymmetric|mixed|unpolarized|near field|no|not|except)\b", q):
        return ()
    dipole = bool(re.search(r"\belectric dipole\b", q))
    quadrupole = bool(re.search(r"\b(?:axial|axially symmetric|axisymmetric) (?:electric )?quadrupole\b", q))
    spheroid = bool(re.search(r"\bspheroid(?:al)?\b", q) and "charge" in q and "symmetry axis" in q)
    if (dipole and quadrupole) or not (dipole or quadrupole or spheroid):
        return ()
    angles = re.findall(rf"(?:θ|theta)\s*=\s*({_NUM})\s*(?:\^?°|\^0(?!\d)|deg(?:rees?)?\b)", q)
    if len(angles) != 1 or not 0 <= float(angles[0]) <= 180:
        return ()
    angle = math.radians(float(angles[0]))
    order = 1 if dipole else 2
    fraction = math.sin(order * angle)**2
    exponent = -2 * (order + 1)
    hits = []
    for i, c in enumerate(options):
        m = re.fullmatch(rf"({_NUM})(?:\s*/\s*({_NUM}))?\s*,\s*(?:λ|lambda)\s*\^(?:\((-?\d+)\)|(-?\d+))", c)
        if not m or not float(m[2] or 1):
            return ()
        if int(m[3] or m[4]) == exponent and abs(float(m[1]) / float(m[2] or 1) - fraction) < 1e-5:
            hits.append(i)
    if len(hits) != 1:
        return ()
    return ((hits[0], "axial_electric_multipole_power", (fraction, float(exponent)), None, (
        ("assume oscillating centered inversion-symmetric spheroid, no translation or circulation; "
         "leading varying moment is the axial electric quadrupole"
         if not (dipole or quadrupole) else f"specified electric multipole order={order}"),
        "compact source with fixed moment amplitude; power per solid angle scales as omega^(2l+2)",
        f"theta_deg={angles[0]}; angular power normalized by peak is sin^2({order} theta)",
    )),)


# (multiplicity, scalar product) for unordered pairs of unit vectors.
# These shells minimize the Coulomb energy by universal optimality
# (Cohn and Kumar, doi:10.1090/S0894-0347-06-00546-7).
_SHELLS = {
    2: ((1, -1),),
    3: ((3, -.5),),
    4: ((6, -1/3),),
    6: ((12, 0), (3, -1)),
    12: ((30, 1/math.sqrt(5)), (30, -1/math.sqrt(5)), (6, -1)),
}


def _charge_shell(q, options):
    if not (re.search(r"\bminimal|\bminimum\b", q) and "energy" in q and
            re.search(r"\b(?:joules?|j)\b", q) and "fixed" in q):
        return ()
    if re.search(r"\b(?:dielectric|potential difference|medium|not|external|kinetic|exclude|screened|ring|circle)\b", q):
        return ()
    particles = re.findall(rf"\b(\d{{1,2}}) identical (?:particles|charges) each (?:with |of )?charge ([-+]?{_NUM})\s*e\b", q)
    constraints = re.findall(
        rf"\b(\d{{1,2}}) of (?:these|the) (?:charges|particles) are constrained to (?:stay|remain) at "
        rf"({_NUM})\s*(m|cm|mm|meters?|metres?) from (?:a )?point ([a-z])\b", q)
    if len(particles) != 1 or len(constraints) != 1:
        return ()
    total, multiplier = particles[0]
    shell_count, radius, unit, center = constraints[0]
    n = int(shell_count)
    if (n not in _SHELLS or int(total) != n + 1 or
            not re.search(rf"\b(?:{n+1}(?:st|nd|rd|th)|remaining|last) (?:particle|charge) is fixed at {center}\b", q)):
        return ()
    radius_m = float(radius) * {"cm": .01, "mm": .001}.get(unit, 1.)
    charge = float(multiplier) * _E
    if not radius_m or not charge:
        return ()
    pairs = _SHELLS[n]
    shell_sum = math.fsum(count/math.sqrt(2-2*dot) for count, dot in pairs)
    energy = _K * (charge**2) / radius_m * (shell_sum + n)
    matches = []
    for i, c in enumerate(options):
        m = re.fullmatch(rf"({_NUM})(?:\s*(?:e|[x×*]\s*10\^)\s*([+-]?\d{{1,2}}))?(?:\s*(?:j|joules?))?", c)
        if not m:
            return ()
        if math.isclose(float(m[1]) * 10**int(m[2] or 0), energy, rel_tol=.0006):
            matches.append(i)
    if len(matches) != 1:
        return ()
    return ((matches[0], "coulomb_optimal_shell_with_fixed_center", energy, None, (
        f"vacuum, zero at infinite separation; R={radius_m:g} m, q={multiplier} e",
        f"optimal unit shell, pair count and dot product={pairs}",
        f"sum over distinct shell pairs of 1/sqrt(2-2 dot)={shell_sum:.12g}",
        f"add {n} center pairs; total in joules = k q^2 (shell_sum + {n})/R",
    )),)


def find_physical_r6(question, choices):
    if not isinstance(question, str) or not 0 < len(question) <= 2400 or not 2 <= len(choices) <= 10:
        return ()
    if any(not isinstance(c, str) or not 0 < len(c) <= 160 for c in choices):
        return ()
    q, options = _clean(question), tuple(map(_clean, choices))
    return tuple(row for solve in (_annihilation, _axial_radiation, _charge_shell) for row in solve(q, options))
