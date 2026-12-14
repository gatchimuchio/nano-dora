# SPDX-License-Identifier: Apache-2.0
"""Conditional comparison of ether migrations paired with thermal rearrangements."""

from dataclasses import dataclass
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE, _adj, _canonical, _isomorphic, _named_graph


def _clean(value):
    return normalize("NFKC", value).casefold().translate(
        str.maketrans({"−": "-", "–": "-", "—": "-", "→": "->"})
    ).strip()


def _ether_products(fragment):
    """Assemble the two benzylic Wittig connectivities from an allylic O-fragment."""
    allyl = _named_graph(fragment.removesuffix("yl") + "ol")
    if not allyl or allyl.atoms.count("O") != 1 or set(allyl.atoms) != {"C", "O"}:
        return ()
    oxygen = allyl.atoms.index("O")
    adj = _adj(allyl)
    if (len(adj[oxygen]) != 1 or len(allyl.edges) != len(allyl.atoms) - 1
            or sorted(b for _, _, b in allyl.edges if b > 1) != [2]):
        return ()
    start, = adj[oxygen]
    paths = [(mid, end) for mid in adj[start] for end, bond in adj[mid].items()
             if bond == 2 and end != start]
    if len(paths) != 1:
        return ()
    mid, end = paths[0]
    # Reuse the oxygen of the allylic fragment as the benzylic hydroxyl.
    benzyl = _named_graph("1-phenylmethanol")
    anchor = len(allyl.atoms)
    if benzyl is None or benzyl.atoms[-1] != "O" or _adj(benzyl)[-1] != {0: 1}:
        return ()
    atoms = allyl.atoms + benzyl.atoms[:-1]
    edges = {(i, j): b for i, j, b in allyl.edges if oxygen not in (i, j)}
    edges.update({(anchor+i, anchor+j): b for i, j, b in benzyl.edges
                  if j != len(benzyl.atoms)-1})
    edges[oxygen, anchor] = 1
    # [1,2] retains the alkene. [2,3] connects the remote allylic end
    # to the benzylic carbon and shifts the pi bond by one position.
    direct = _canonical(atoms, {**edges, (start, anchor): 1})
    edges[tuple(sorted((start, mid)))] = 2
    edges[tuple(sorted((mid, end)))] = 1
    shifted = _canonical(atoms, {**edges, (end, anchor): 1})
    return tuple(g for g in (direct, shifted) if g is not None)


# Fusion counts use shared edge letters in preference to abbreviated locants.
# IUPAC fused-ring nomenclature FR-1 and FR-4.6.2.
_COMPONENT = {"benzo": 6, "indeno": 9, "azuleno": 10, "naphtho": 10}
_PARENT = {"benzene": 6, "indene": 9, "azulene": 10, "naphthalene": 10, "fluorene": 13}
_COUNT = {"": 1, "di": 2, "tri": 3, "tetra": 4, "penta": 5, "hexa": 6, "octa": 8}
_LOCANTS = r"\d{1,2}[a-z]?(?:,\d{1,2}[a-z]?)*"
_GROUP = re.compile(rf"({_LOCANTS})-(di|tri|tetra|penta|hexa|octa)?(methylene|methyl|hydro)-")
_FUSED = re.compile(rf"({'|'.join(_COMPONENT)})\[(?:({_LOCANTS})-)?([a-z]+|{_LOCANTS})\]")


@dataclass(frozen=True)
class _Hydrocarbon:
    carbons: int
    methyl: int
    exocyclic: int
    nominal_pi: int
    parent_literal: bool


def _hydrocarbon(name):
    groups = {}
    while m := _GROUP.match(name):
        count = _COUNT[m[2] or ""]
        if len(m[1].split(",")) != count or m[3] in groups:
            return None
        groups[m[3]] = count
        name = name[m.end():]
    name = re.sub(r"^\d{1,2}[a-z]?h-", "", name)
    extra = 0
    while m := _FUSED.match(name):
        shared = len(m[3]) + 1 if m[3].isalpha() else len(m[3].split(","))
        if not 2 <= shared < _COMPONENT[m[1]]:
            return None
        extra += _COMPONENT[m[1]] - shared
        name = name[m.end():]
    # An element name cannot be the hydrocarbon parent. Use a one-letter
    # near miss only to diagnose a common inventory error across options.
    literal = name in _PARENT
    near = [p for p in _PARENT if len(p) == len(name) and
            sum(a != b for a, b in zip(p, name)) == 1]
    if not literal and len(near) != 1:
        return None
    base = _PARENT[name if literal else near[0]] + extra
    hydro = groups.get("hydro", 0)
    methyl = groups.get("methyl", 0)
    exo = groups.get("methylene", 0)
    if not extra or hydro % 2 or hydro > base or exo > hydro + base % 2:
        return None
    # Nominal upper-bound model of a maximally unsaturated parent. This
    # does not certify valence, topology or the indicated-H descriptor.
    return _Hydrocarbon(base + methyl + exo, methyl, exo,
                         base // 2 - hydro // 2 + exo, literal)


def _pair(choice):
    parts = re.split(r"[,;]\s*(?=[a-z]\s*=)", choice)
    labels = [re.fullmatch(r"([a-z])\s*=\s*(\S+)", s.strip()) for s in parts]
    if len(labels) != 2 or not all(labels) or labels[0][1] == labels[1][1]:
        return None
    return {m[1]: m[2] for m in labels}


def find_rearrangement_r6(question, choices):
    """Rank the offered pair only when graph and nominal bond checks agree."""
    if not isinstance(question, str) or len(question) > 2500 or not 2 <= len(choices) <= 8:
        return ()
    if any(not isinstance(s, str) or len(s) > 420 for s in choices):
        return ()
    if any(_UNSAFE.search(s) for s in (question, *choices)):
        return ()
    q = _clean(question)
    if (not re.search(r"\bcope rearrangement\b", q) or not re.search(r"\bproducts?\b", q)
            or re.search(r"\b(?:except|incorrect|not|minor|fragmentation|oxidation|reduction)\b", q)):
        return ()
    ether = re.findall(
        r"(?m)^\s*\(\(\(([a-z0-9,-]{2,60}en-1-yl)\)oxy\)methyl\)benzene\s*\+\s*"
        r"\(?(?:1\.\s*)?(?:n-)?buli\s*[,;]\s*(?:2\.\s*)?h\+\)?\s*-+>\s*([a-z])\s*[.;]?\s*$", q,
    )
    thermal = re.findall(r"(?m)^\s*(\S+)\s*\+\s*(?:heat|δ)\s*-+>\s*([a-z])\s*[.;]?\s*$", q)
    if len(ether) != 1 or len(thermal) != 1 or q.count(">") != 2:
        return ()
    fragment, first = ether[0]
    substrate, second = thermal[0]
    source = _hydrocarbon(substrate)
    if first == second or not source or not source.parent_literal or source.exocyclic != 2:
        return ()
    targets = _ether_products(fragment)
    if not targets:
        return ()
    candidates = []
    for raw in choices:
        pair = _pair(_clean(raw).rstrip("."))
        if not pair or set(pair) != {first, second}:
            return ()
        alcohol, fused = _named_graph(pair[first]), _hydrocarbon(pair[second])
        if not alcohol or not fused:
            return ()
        candidates.append((alcohol, fused))
    deltas = {f.carbons - source.carbons for _, f in candidates}
    balanced = 0 in deltas
    if not balanced and (len(deltas) != 1 or abs(next(iter(deltas))) != 1
                         or not any(not f.parent_literal for _, f in candidates)):
        return ()
    if not any(f.parent_literal for _,f in candidates):
        return ()
    # For an isomerization the number of H atoms as well as the number of C
    # atoms should be conserved. For equal ring counts H/2 = C+1-rings-pi.
    # If every printed candidate misses the C inventory by one, test whether
    # the H inventory still discriminates them before using spelling as a cue.
    def candidates_for(hydrogen):
        return [i for i,(g,f) in enumerate(candidates)
                if (not balanced or f.carbons == source.carbons and f.parent_literal)
                and f.methyl == source.methyl and not f.exocyclic
                and (f.carbons-f.nominal_pi == source.carbons-source.nominal_pi if hydrogen
                     else f.nominal_pi == source.nominal_pi and f.parent_literal)
                and any(_isomorphic(g,t) for t in targets)]
    hits = candidates_for(True)
    hydrogen_match = bool(hits)
    if not balanced and not hits:
        hits = candidates_for(False)
    if len(hits) != 1:
        return ()
    balance = ("matched the carbon inventory" if balanced else
               f"all offered fused skeletons have a common carbon discrepancy ({next(iter(deltas)):+d}); "
               "conditional ranking of the printed alternatives only, no atom-balanced product established")
    return ((hits[0], "conditional_ether_migration_and_fused_pi_inventory",
             "paired constitutional comparison", None, (
                 "compare benzylic [1,2] and [2,3] Wittig graphs without asserting major-product selectivity",
                 "require a recognized hydrocarbon parent and retained methyl count",
                 f"compare nominal pi counts under a maximally unsaturated parent model ({source.nominal_pi})",
                 ("compare remaining H atoms assuming conserved ring count" if hydrogen_match
                  else "no nominal H match, retain literal parent and conserved pi count only"),
                 ("interpret one-letter parent typo conditionally" if not candidates[hits[0]][1].parent_literal
                  else "literal parent as printed"),
                 balance,
             )),)
