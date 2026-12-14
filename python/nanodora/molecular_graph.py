# SPDX-License-Identifier: Apache-2.0
"""Small neutral C/O connectivity graphs for educational structure questions.

This is a restricted language, not a general IUPAC or SMILES implementation.
It does not assign stereochemistry or infer a structure from a molecular formula.
"""

from dataclasses import dataclass
import re
import unicodedata


_STEMS = ("meth", "eth", "prop", "but", "pent", "hex", "hept", "oct", "non", "dec")
_STEM = {stem: n for n, stem in enumerate(_STEMS, 1)}
_MAX_ATOMS = 14
_VALENCE = {"C": 4, "O": 2}
_ALKYL = {"methyl": 1, "ethyl": 2, "propyl": 3, "butyl": 4}
_MULTI = {"": 1, "di": 2, "tri": 3, "tetra": 4}
_ALIASES = {
    "acetaldehyde": "CC=O",
    "acetone": "CC(=O)C",
    "acetic acid": "CC(=O)O",
    "dimethyl ether": "COC",
    "diethyl ether": "CCOCC",
    "ethyl methyl ether": "CCOC",
    "ethylene glycol": "OCCO",
    "formaldehyde": "C=O",
    "formic acid": "O=CO",
    "glycerol": "OCC(O)CO",
    "isobutane": "CC(C)C",
    "isopropanol": "CC(O)C",
    "isopropyl alcohol": "CC(O)C",
    "neopentane": "CC(C)(C)C",
    "tert-butyl alcohol": "CC(C)(C)O",
}


@dataclass(frozen=True, slots=True)
class Molecule:
    """Heavy atoms, sorted 0-based undirected bonds, and implicit H counts."""

    atoms: tuple[str, ...]
    bonds: tuple[tuple[int, int, int], ...]
    hydrogens: tuple[int, ...]
    possible_stereochemistry: bool = False


def _sig_branches(atoms, adjacency, blocked):
    """Refine colors with the branch point removed to compare attached groups."""
    colors = {n: (element, n in blocked) for n, element in enumerate(atoms)}
    for _ in atoms:
        labeling = {}
        updated = {}
        for n in range(len(atoms)):
            adjacent = () if n in blocked else tuple(sorted(
                (order, colors[other]) for other, order in adjacency[n] if other not in blocked
            ))
            key = colors[n], adjacent
            updated[n] = labeling.setdefault(key, len(labeling))
        colors = updated
    return colors


def _could_be_stereochemical(atoms, bonds, h, adjacency):
    # This is an uncertainty flag, not a stereochemical assignment. Equivalent
    # branch signatures avoid labeling e.g. isopropanol as potentially chiral.
    for n, element in enumerate(atoms):
        if element != "C" or h[n] > 1 or any(order != 1 for _, order in adjacency[n]):
            continue
        colors = _sig_branches(atoms, adjacency, {n})
        groups = {colors[other] for other, _ in adjacency[n]}
        if len(groups) + h[n] == 4:
            return True
    for a, b, order in bonds:
        if order != 2 or atoms[a] != "C" or atoms[b] != "C":
            continue
        colors = _sig_branches(atoms, adjacency, {a, b})
        a_groups = {colors[n] for n, _ in adjacency[a] if n != b}
        b_groups = {colors[n] for n, _ in adjacency[b] if n != a}
        if (len(a_groups) + min(1, h[a]) == 2
                and len(b_groups) + min(1, h[b]) == 2):
            return True
    return False


def _finalize(atoms, edges):
    if not 1 <= len(atoms) <= _MAX_ATOMS or not any(atom == "C" for atom in atoms):
        return None
    vals = [_VALENCE[atom] for atom in atoms]
    adjacency = [[] for _ in atoms]
    bonds = tuple(sorted((a, b, v) for (a, b), v in edges.items()))
    for a, b, order in bonds:
        if atoms[a] == atoms[b] == "O":
            return None
        vals[a] -= order
        vals[b] -= order
        adjacency[a].append((b, order))
        adjacency[b].append((a, order))
    if min(vals) < 0:
        return None
    return Molecule(tuple(atoms), bonds, tuple(vals),
                    _could_be_stereochemical(atoms, bonds, vals, adjacency))


def _smiles(raw):
    if not re.fullmatch(r"[CO()1-9=#\-]{1,64}", raw):
        return None
    atoms = []
    edges = {}
    rings = {}
    branches = []
    current = None
    pending = None
    closure = False

    def connect(a, b, order):
        edge = tuple(sorted((a, b)))
        if a == b or edge in edges:
            return False
        edges[edge] = order
        return True

    for ch in raw:
        if ch in _VALENCE:
            n = len(atoms)
            if n >= _MAX_ATOMS:
                return None
            atoms.append(ch)
            if current is not None and not connect(current, n, pending or 1):
                return None
            pending, current = None, n
        elif ch in "-=#":
            if current is None or pending is not None:
                return None
            pending = {"-": 1, "=": 2, "#": 3}[ch]
        elif ch == "(":
            if current is None or pending is not None or len(branches) >= 6:
                return None
            if branches and len(atoms) == branches[-1][1]:
                return None
            branches.append((current, len(atoms)))
        elif ch == ")":
            if not branches or pending is not None or len(atoms) == branches[-1][1]:
                return None
            current, _ = branches.pop()
        else:
            if current is None or (branches and len(atoms) == branches[-1][1]) or closure:
                return None
            if ch in rings:
                start, initial = rings.pop(ch)
                if initial and pending and initial != pending:
                    return None
                if not connect(start, current, pending or initial or 1):
                    return None
                closure = True
            elif rings:
                return None
            else:
                rings[ch] = current, pending
            pending = None
    return _finalize(atoms, edges) if not (pending or rings or branches) else None


_GROUP = re.compile(r"(\d+(?:,\d+)*)-(di|tri|tetra)?(methyl|ethyl|propyl|butyl)")
_PARENT = re.compile(
    r"(?P<prefix>(?:\d+(?:,\d+)*-(?:di|tri|tetra)?(?:methyl|ethyl|propyl|butyl)-?)*)"
    r"(?:(?P<old>\d+)-)?(?P<cycle>cyclo)?"
    r"(?P<stem>" + "|".join(sorted(_STEMS, key=len, reverse=True)) + r")(?P<suffix>an.*|en.*|yn.*|-\d+-[ey]ne)"
)


def _name(raw):
    ether = re.fullmatch(
        r"(?:(\d+)-)?(meth|eth|prop|but)oxy(" + "|".join(_STEMS) + r")ane", raw,
    )
    if ether:
        site, alkoxy, stem = ether.groups()
        size = _STEM[stem]
        site = int(site) if site is not None else 1 if size <= 2 else 0
        if not 1 <= site <= size:
            return None
        atoms = ["C"] * size + ["O"] + ["C"] * _STEM[alkoxy]
        edges = {(a, a + 1): 1 for a in range(len(atoms) - 1) if a != size - 1}
        edges[site - 1, size] = 1
        return _finalize(atoms, edges)
    if re.fullmatch(r"(?:methyl|ethyl|propyl|butyl)cyclo(?:prop|but|pent|hex|hept|oct|non|dec)ane", raw):
        # Without any other functional group every site of this cycle is
        # equivalent. The locant can be inserted without a structural guess.
        raw = "1-" + raw
    match = _PARENT.fullmatch(raw)
    if not match:
        return None
    size = _STEM[match["stem"]]
    cycle = bool(match["cycle"])
    if cycle and size < 3:
        return None
    atoms = ["C"] * size
    edges = {(a, a + 1): 1 for a in range(size - 1)}
    if cycle:
        edges[0, size - 1] = 1
    suffix, old_loc = match["suffix"], int(match["old"]) if match["old"] else None

    def connect_new(at, element, order=1):
        end = len(atoms)
        edges[at, end] = order
        atoms.append(element)
        return end

    groups = list(_GROUP.finditer(match["prefix"]))
    for group in groups:
        sites = [int(s) for s in group[1].split(",")]
        count = _MULTI[group[2] or ""]
        if len(sites) != count or any(not 1 <= s <= size for s in sites):
            return None
        for site in sites:
            at = site - 1
            for _ in range(_ALKYL[group[3]]):
                at = connect_new(at, "C")
                if len(atoms) > _MAX_ATOMS:
                    return None

    if suffix == "ane" and old_loc is None:
        pass
    elif (bond := re.fullmatch(r"(?:-(\d+)-)?(en|yn)e", suffix)):
        if old_loc is not None and bond[1] is not None:
            return None
        loc = int(bond[1]) if bond[1] is not None else old_loc
        if loc is None:
            if (groups and not cycle) or (size > 3 and not cycle):
                return None
            loc = 1
        if not 1 <= loc < size or (cycle and bond[2] == "yn"):
            return None
        edges[loc - 1, loc] = 2 if bond[2] == "en" else 3
    elif (oxygen := re.fullmatch(r"an(?:e?-(\d+(?:,\d+)*)-)?(ol|diol|triol|one|al|oic acid)", suffix)):
        explicit, group = oxygen.groups()
        if old_loc is not None and explicit is not None:
            return None
        if group in {"al", "oic acid"}:
            if explicit is not None or old_loc is not None or cycle:
                return None
            connect_new(0, "O", 2)
            if group == "oic acid":
                connect_new(0, "O")
        else:
            sites = ([int(s) for s in explicit.split(",")] if explicit else
                     [old_loc] if old_loc is not None else None)
            if sites is None:
                if groups:
                    return None
                if group == "ol" and (size < 3 or cycle):
                    sites = [1]
                elif group == "one" and (size == 3 or cycle):
                    sites = [1 if cycle else 2]
                else:
                    return None
            required = {"ol": 1, "one": 1, "diol": 2, "triol": 3}[group]
            if len(sites) != required or len(set(sites)) != len(sites) or any(not 1 <= s <= size for s in sites):
                return None
            if group == "one" and not cycle and sites[0] in {1, size}:
                return None
            for site in sites:
                connect_new(site - 1, "O", 2 if group == "one" else 1)
    else:
        return None
    return _finalize(atoms, edges)


def parse_molecule(text: str) -> Molecule | None:
    """Return neutral C/O connectivity, or None for unknown/ambiguous grammar.

    Unspecified stereo in an otherwise unambiguous graph is represented only by
    a confidence flag. Consumers that require stereo must decline such graphs.
    """
    if not isinstance(text, str) or len(text) > 100:
        return None
    raw = unicodedata.normalize("NFKC", text).strip().replace("–", "-").replace("−", "-")
    explicit = re.fullmatch(r"(?i:smiles)\s*:\s*(\S+)", raw)
    if explicit:
        return _smiles(explicit[1])
    if raw == "C" or re.fullmatch(r"[CO()1-9=\-#]{2,64}", raw):
        return _smiles(raw)
    name = " ".join(raw.casefold().split())
    if name in _ALIASES:
        return _smiles(_ALIASES[name])
    return _name(name)
