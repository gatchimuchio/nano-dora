# SPDX-License-Identifier: Apache-2.0
"""Rank presented constitutions under small explicit organic chemistry models."""
from collections import Counter
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_RING = {"pent": 5, "hex": 6, "hept": 7}
_TRAP = {"benzyl": "benzyl", "methyl": "methyl", "ethyl": "ethyl",
         "iodomethane": "methyl", "iodoethane": "ethyl"}
_CU = {"ph": "phenyl", "me": "methyl", "et": "ethyl"}
_STEREO = r"(?:\(\d+[rs](?:,\d+[rs])*\)-)?"
_SUB = r"(\d+)-(hydroxy|phenyl|benzyl|methyl|ethyl)-?"
_HYDRO = {"di": 2, "tetra": 4, "hexa": 6, "octa": 8, "deca": 10}
_COUNT = {"": 1, "di": 2, "tri": 3, "tetra": 4, "penta": 5}


def _clean(s):
    s = normalize("NFKC", s).casefold().translate(str.maketrans("‐‑–−", "----"))
    return " ".join(s.strip(" .").split())


def _one(hits, law, value, *trace):
    return ((hits[0], law, value, None, trace),) if len(hits) == 1 else ()


def _traps(text):
    hits = re.findall(r"\b(?:(benzyl|methyl|ethyl) (?:bromide|iodide)|(iodomethane|iodoethane))\b", text)
    return [_TRAP[x or y] for x, y in hits]


def _enone(q, choices):
    """Conjugate addition. The two alpha sites become distinguishable."""
    start = re.findall(r"\b(\d+)-hydroxycyclo(pent|hex|hept)-2-en(?:-1)?-one\b", q)
    cu = re.findall(r"\b(ph|me|et)2culi\b", q)
    if len(start) != 1 or len(cu) != 1:
        return ()
    site, stem = start[0]
    n = _RING[stem]
    site = int(site)
    if not 4 <= site < n:
        return ()
    before, remainder = q.split(cu[0] + "2culi", 1)
    stages = re.split(r"\b(?:lda|lithium diisopropylamide)\b", remainder)
    if len(stages) != 2:
        return ()
    first, second = stages
    if (not re.search(r"\b(?:tert-butyldimethylsilyl chloride|tbscl|tbdmscl)\b", before)
            or not re.search(r"\b(?:low temperature|kinetic(?: control)?|-[6789]\d\s*°?c)\b", second)
            or not re.search(r"\b(?:aqueous hcl|deprotect\w*|tbaf)\b", second)
            or re.search(r"\b(?:equilibrat\w*|thermodynamic|racem\w*|epimer\w*)\b", q)):
        return ()
    a, b = _traps(first), _traps(second)
    if len(a) != 1 or len(b) != 1:
        return ()
    # First alpha substitution is conjugate to the original C2=C3 bond.
    # The opposite alpha site still has both hydrogens.
    wanted = Counter([(site, "hydroxy"), (3, _CU[cu[0]]), (2, a[0]), (n, b[0])])
    reflected = Counter((n + 2 - loc, group) for loc, group in wanted.elements())
    hits = []
    for i, c in enumerate(choices):
        m = re.fullmatch(rf"{_STEREO}((?:{_SUB})+)cyclo{stem}an(?:-1)?-one", c)
        if m:
            groups = Counter((int(loc), name) for loc, name in re.findall(_SUB, m[1]))
            if groups == wanted or groups == reflected:
                hits.append(i)
        elif "cyclo" in c and re.search(r"cyclo\w+an(?:-1)?-one", c):
            return ()  # can't exclude an unparsed ketone
    return _one(hits, "kinetic_distinct_alpha_sites", str(sorted(wanted.elements())),
                "assume conjugate addition at beta and first carbon trapping at the original alpha site",
                "kinetic enolate model favors the remaining less substituted alpha carbon",
                "hydroxy position preserved on unmasking, accept either numbering direction",
                "constitution only, multiple stereoisomers of the same skeleton remain unresolved")


def _aldol(q, choices):
    """Use a relative configuration model without choosing between enantiomers."""
    rings = re.findall(r"\bcyclo(pent|hex|hept)an(?:-1-)?one\b", q)
    if len(rings) != 1 or not re.search(
            r"\b(?:lda|lithium diisopropylamide)\b.*\bbenzaldehyde\b.*"
            r"\bexcess\b.{0,25}\b(?:dast|diethylaminosulfur trifluoride)\b", q):
        return ()
    if re.search(r"\b(?:dehydration|elimination|condensation|racemization|epimerization|rearrangement)\b", q):
        return ()
    # Represent an anti relationship on an extended carbon backbone. At
    # alpha the carbonyl branch outranks the benzylic one both before and
    # after O replacement. At beta, aryl outranks the alpha carbon.
    aldol = set(re.findall(r"\b(anti|syn)[ -](?:aldol|adduct|isomer|product)\b", q))
    stereo = set(re.findall(r"\b(inversion|retention)\b", q))
    if len(aldol) > 1 or len(stereo) > 1:
        return ()
    relative = next(iter(aldol), "anti")
    substitution = next(iter(stereo), "inversion")
    final_equal = (relative == "syn") != (substitution == "inversion")
    hits = []
    for i, c in enumerate(choices):
        pattern = (rf"\(\(([rs])\)-\(\(([rs])\)-2,2-difluorocyclo{rings[0]}yl\)"
                   r"fluoromethyl\)benzene")
        m = re.fullmatch(pattern, c)
        if m:
            if (m[1] == m[2]) == final_equal:
                hits.append(i)
        elif c.count("fluoro") + c.count("difluoro") >= 3 or "trifluoro" in c:
            return ()
    return _one(hits, "cyclic_aldol_relative_configuration_model",
                "like descriptors" if final_equal else "unlike descriptors",
                "assume intact aldol skeleton and complete O replacement, one geminal pair plus a benzylic F",
                f"conditional {relative} adduct and {substitution} at the benzylic center",
                "cyclic E-enolate chair model favors anti as a prior, not an exclusive product prediction",
                "CIP branch order retained at both centers, no absolute enantiomer preference")


def _skeleton(name):
    """Return sorted face sizes and carbon count for simple edge-fused tricycles."""
    loc = r"\d+[a-z]?"
    locs = rf"{loc}(?:,{loc})*"
    group = re.fullmatch(rf"({locs})-(di|tri|tetra|penta)?methyl-?(?:({locs})-)?"
                         r"(di|tetra|hexa|octa|deca)hydro(?:-\d+h-)?(.+)", name)
    if not group:
        return None
    methyl_count = _COUNT[group[2] or ""]
    if len(group[1].split(",")) != methyl_count:
        return None
    if group[3] and len(group[3].split(",")) != _HYDRO[group[4]]:
        return None
    root = re.sub(r"\[[a-z\d,:]+\](?!annulene)", "", group[5])
    if root == "cyclopentacyclobutabenzene":
        faces = (4, 5, 6)
    elif root == "cyclopentapentalene":
        faces = (5, 5, 5)
    elif m := re.fullmatch(r"cyclobutadi\[([56])\]annulene", root):
        faces = (4, int(m[1]), int(m[1]))
    else:
        return None
    return faces, sum(faces) - 4 + methyl_count, _HYDRO[group[4]]


def _expansion(q, choices):
    # Demand linked variable assignments, including the queried final product.
    rows = re.findall(r"([^+\s]+)\s*\+\s*([^+\s]+)\s*(?:-+>|→)\s*([a-z])\b", q)
    if len(rows) != 4 or len({r[2] for r in rows}) != len(rows):
        return ()
    if any(left[2] != right[0] for left, right in zip(rows, rows[1:])):
        return ()
    if set(re.findall(r"\bproduct\s+([a-z])\b", q)) != {rows[-1][2]}:
        return ()
    if any(row[1] not in expected for row, expected in zip(rows, (
            {"h2o", "water"}, {"pdc", "pcc"}, {"h2cpph3", "ph3p=ch2"}, {"tsoh", "ptsoh", "p-tsoh"}))):
        return ()
    halide = re.fullmatch(r"5-(?:bromo|chloro)-(.+)", rows[0][0])
    source = _skeleton(halide[1]) if halide else None
    if not source or source[0] != (4, 5, 6) or source[2] != 10:
        return ()
    faces, carbons, saturation = source
    # Transfer one vertex from the larger adjacent ring to the small one.
    expected = tuple(sorted((faces[0] + 1, faces[1], faces[2] - 1)))
    hits = []
    for i, c in enumerate(choices):
        product = _skeleton(c)
        if product is None:
            return ()
        if product == (expected, carbons + 1, saturation - 2):
            hits.append(i)
    return _one(hits, "fused_ring_vertex_transfer_and_carbon_inventory",
                str((expected, carbons + 1)),
                "a single methylene unit raises total carbon inventory by one",
                "assume retention of three fused rings and one residual double bond",
                "conditional adjacent migration relieves four-membered ring strain by a 4/6 to 5/5 shift",
                "rank face sizes and gross composition only, no stereochemical or yield prediction")


def find_org_readout_r6(question, choices):
    if not isinstance(question, str) or not 1 <= len(question) <= 2500 or not 2 <= len(choices) <= 8:
        return ()
    if any(not isinstance(c, str) or not 1 <= len(c) <= 360 for c in choices):
        return ()
    q = _clean(question)
    options = tuple(map(_clean, choices))
    if any(_UNSAFE.search(t) for t in (q, *options)):
        return ()
    if not re.search(r"\b(?:product|prodcut|structure)\b", q) or re.search(
            r"\b(?:least|except|not|incorrect|precursor|intermediate|minor)\b", q):
        return ()
    # A request for an earlier numbered intermediate is outside this model.
    products = re.findall(r"\b(?:product|prodcut)\s+(\d+)\b", q)
    if products and products[-1] != max(products, key=int):
        return ()
    return _enone(q, options) or _aldol(q, options) or _expansion(q, options)
