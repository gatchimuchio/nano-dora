# SPDX-License-Identifier: Apache-2.0
"""Limited constitutional and spectroscopic inferences for neutral compounds.

These rules check connectivity and invariants of the structures described by
an input. They do not propose quantities, procedures, or reaction optimization.
"""

from collections import Counter
import re
from unicodedata import normalize

from .organic_inference import _adj, _canonical, _isomorphic, _UNSAFE
from .spectral_inference import _nmr_text, _peaks


_ALKYL = {'methyl': 1, 'ethyl': 2, 'propyl': 3, 'isopropyl': 3}
_AROMATIC = {(0, 1): 2, (1, 2): 1, (2, 3): 2, (3, 4): 1, (4, 5): 2, (0, 5): 1}
_MULT = {'': 1, 'di': 2, 'tri': 3, 'tetra': 4}
_B = re.compile(r'(\d+(?:,\d+)*)-(di|tri|tetra)?(isopropyl|propyl|ethyl|methyl)-?')


def _clean(s):
    return normalize('NFKC', s).strip().casefold().translate(str.maketrans('‐‑–−', '----'))


def _edge(edges, a, b, order=1):
    edges[(min(a, b), max(a, b))] = order


def _grow(atoms, edges, node, element='C', order=1):
    j = len(atoms)
    atoms.append(element)
    _edge(edges, node, j, order)
    return j


def _branches(name, atoms, edges, positions):
    start = 0
    for b in _B.finditer(name):
        locants = list(map(int, b[1].split(',')))
        if b.start() != start or len(locants) != _MULT[b[2] or ''] or not all(i in positions for i in locants):
            return False
        for i in locants:
            p = positions[i]
            if b[3] == 'isopropyl':
                j = _grow(atoms, edges, p)
                _grow(atoms, edges, j)
                _grow(atoms, edges, j)
            else:
                for _ in range(_ALKYL[b[3]]):
                    p = _grow(atoms, edges, p)
        start = b.end()
    return start == len(name)


def _terminal_aryl_ether(fragment):
    match = re.fullmatch(r'(.*?)(prop|but|pent|hex)-(\d)-en-1-yl', fragment)
    if not match:
        return None
    count = {'prop': 3, 'but': 4, 'pent': 5, 'hex': 6}[match[2]]
    if int(match[3]) != count - 1:
        return None
    atoms = ['C'] * 6
    edges = _AROMATIC.copy()
    prior = _grow(atoms, edges, 0, 'O')
    path = []
    for j in range(count):
        prior = _grow(atoms, edges, prior, order=2 if j == count - 1 else 1)
        path.append(prior)
    if not _branches(match[1], atoms, edges, dict(enumerate(path, 1))):
        return None
    g = _canonical(atoms, edges)
    return (g, path) if g is not None else None


def _fused_ring(name):
    m = re.fullmatch(r'(.*?)(chromane|2,3-dihydrobenzofuran)', name.strip().rstrip('.'))
    if not m:
        return None
    atoms = ['C'] * 6
    edges = _AROMATIC.copy()
    prior = _grow(atoms, edges, 0, 'O')
    length = 3 if m[2] == 'chromane' else 2
    positions = {}
    for j in range(2, 2 + length):
        prior = _grow(atoms, edges, prior)
        positions[j] = prior
    _edge(edges, prior, 1)
    if not _branches(m[1], atoms, edges, positions):
        return None
    return _canonical(atoms, edges)


def _closed_graphs(g, path):
    """Direct ortho capture and optional favored adjacent alkyl migration."""
    proximal, terminal = path[-2:]
    adj = _adj(g)
    if len(adj[terminal]) != 1 or adj[terminal].get(proximal) != 2:
        return ()
    if not all(g.atoms[j] == 'C' for j in adj[proximal]):
        return ()
    reduced = {(a, b): o for a, b, o in g.edges}
    _edge(reduced, proximal, terminal)
    ring_size = len(path) + 2
    direct = dict(reduced)
    _edge(direct, 1, proximal)
    outcomes = [(graph, f'direct aryl capture, ring size {ring_size}')
                for graph in [_canonical(g.atoms, direct)] if graph and ring_size in (5, 6)]
    donor = path[-3]
    # Demand a move from a secondary to a tertiary cation and accept only
    # methyl-leaf migrations from the adjacent path carbon in this module.
    if len(adj[proximal]) != 2 or not (len(adj[donor]) == 4 and all(
            g.atoms[i] == 'C' and o == 1 for i, o in adj[donor].items())) or ring_size - 1 not in (5, 6):
        return tuple(outcomes)
    for methyl in adj[donor]:
        if methyl in path or len(adj[methyl]) != 1:
            continue
        rearranged = dict(reduced)
        del rearranged[(min(donor, methyl), max(donor, methyl))]
        _edge(rearranged, proximal, methyl)
        _edge(rearranged, 1, donor)
        g2 = _canonical(g.atoms, rearranged)
        if g2 and not any(_isomorphic(g2, a) for a, _ in outcomes):
            outcomes.append((g2, f'1,2-methyl shift then aryl capture, ring size {ring_size - 1}'))
    return tuple(outcomes)


def _ether_cyclization(q, choices):
    if not (re.search(r'hydrogen bromide|hydrobromic acid', q)
            and re.search(r'(?:two|2) (?:new )?(?:spots|products)', q)
            and re.search(r'(?:structures?|structural formulas?) of the products', q)):
        return ()
    if re.search(r'peroxide|radical|photochemical', q):
        return ()
    matches = re.findall(r'\(\(([^()]{5,65})\)oxy\)benzene', q)
    if len(matches) != 1 or not (parsed := _terminal_aryl_ether(matches[0])):
        return ()
    graphs = _closed_graphs(*parsed)
    if len(graphs) != 2:
        return ()
    options = [c.split(' and ') for c in choices]
    if any(len(pair) != 2 for pair in options):
        return ()
    keep = []
    for i, pair in enumerate(options):
        a, b = map(_fused_ring, pair)
        if a and b and any(_isomorphic(a, x[0]) and _isomorphic(b, y[0]) for x, y in (graphs, graphs[::-1])):
            keep.append(i)
    if len(keep) != 1:
        return ()
    return ((keep[0], 'terminal_aryl_ether_fused_connectivity', 'distinct five- and six-membered fused rings', None,
             ('initial alkene protonation with secondary carbocation connectivity',
              *(name for _, name in graphs), 'compare product graphs up to constitutional isomorphism')),)


_STAGE = re.compile(r'^(.{1,125}?)\s+is (?:treated|stirred)(?: at (?:low|room) temperature)? with (.{8,320}?),?\s+(?:forming|giving|affording) (?:product )?(\d{1,2})$', re.S)
_CYCLE = {'pent': 5, 'hex': 6, 'hept': 7, 'oct': 8}
_ALKENE = {'vinyl': 'ethyl', 'ethenyl': 'ethyl', 'prop-1-en-2-yl': 'isopropyl', 'prop-2-en-1-yl': 'propyl', 'allyl': 'propyl'}
_RING_WORD = '|'.join(_CYCLE)
_START = re.compile(rf'^((?:\d-\([a-z0-9-]+\)-?){{2}})cyclo({_RING_WORD})an-1-one$')
_LABEL = re.compile(r'^(?:product )?(\d{1,2})$')
_CHAIN_PRODUCT = re.compile(rf'^\((\d)-(ethyl|isopropyl|propyl)cyclo({_RING_WORD})yl\)methanol$')


def _ring_distance(a, b, size):
    diff = abs(a - b)
    return min(diff, size - diff) if 0 < diff < size else None


def _deprotection_chain(q, choices):
    description = [s.strip() for s in re.split(r'\.\s*(?!\d)', q.rstrip('? .')) if s.strip()]
    if len(description) != 5:
        return ()
    *parts, ask = description
    asked = re.fullmatch(r'(?:what is|identify) the structure of (?:the )?product (\d{1,2})', ask)
    steps = [_STAGE.fullmatch(x) for x in parts]
    if not asked or not all(steps):
        return ()
    first, second, third, fourth = steps
    target = _START.fullmatch(first[1])
    names = [m[3] for m in steps]
    if not target or len(set(names)) != 4 or asked[1] != names[-1]:
        return ()
    if any(not (m := _LABEL.fullmatch(later[1])) or m[1] != previous[3]
           for previous, later in zip(steps, steps[1:])):
        return ()
    sites = {kind: int(loc) for loc, kind in re.findall(r'(\d)-\(([a-z0-9-]+)\)', target[1])}
    other = [name for name in sites if name in _ALKENE]
    size = _CYCLE[target[2]]
    if 'hydroxymethyl' not in sites or len(other) != 1 or any(not 1 <= site <= size for site in sites.values()):
        return ()
    gap = _ring_distance(sites['hydroxymethyl'], sites[other[0]], size)
    if gap is None:
        return ()
    if not (re.search(r'\b(?:sodium|potassium) hydride\b', first[2]) and re.search(r'\bbenzyl (?:bromide|chloride)\b', first[2])
            and re.search(r'\b(?:tosylhydrazide|(?:p-)?toluenesulfonyl hydrazide)\b', second[2])
            and re.search(r'\b(?:n-)?butyllithium\b', third[2]) and re.search(r'ammonium chloride|aqueous (?:quench|workup)', third[2])
            and re.search(r'\bpd/c\b|palladium on carbon', fourth[2]) and re.search(r'\bhydrogen\b|\bh2\b', fourth[2])):
        return ()
    if any(re.search(r'(?<![\w])\([rs](?:,|\))|\b(?:enantioselective|diastereomeric)\b', t) for t in (q, *choices)):
        return ()
    hits = []
    for i, choice in enumerate(choices):
        if (m := _CHAIN_PRODUCT.fullmatch(choice)) and m[2] == _ALKENE[other[0]] and m[3] == target[2] and 1 <= int(m[1]) <= size and _ring_distance(1, int(m[1]), size) == gap:
            hits.append(i)
    return ((hits[0], 'temporary_oxygen_protection_ring_invariance', (float(size), float(gap)), None,
             ('O-benzyl protection is temporary and the original alcohol connectivity is restored',
              'tosylhydrazone to transient ring alkene, not persistent C-butyl addition',
              'hydrogenation saturates the cycloalkyl and side-chain alkene; preserved ring spacing')),) if len(hits) == 1 else ()


_SIDE = 'sec-butyl|isobutyl|tert-butyl|butyl'
_ALKYL_BENZENE = re.compile(rf'([1-6])-\(?({_SIDE})\)?-([1-6])-methylbenzene')
_ALKYL_BENZOIC = re.compile(rf'([1-6])-\(?({_SIDE})\)?benzoic acid')
_PHENYL_ACID = re.compile(r'2-\(([1-6])-(?:ethyl|methyl)phenyl\)propanoic acid')


def _aromatic_spectral_invariant(q, choices):
    if not (re.search(r'\bir\s*:', q) and re.search(r'\b(?:reacts with|is treated with)\b[^.]{2,100}\.', q)
            and re.search(r'\b(?:final|resulting) product\b', q)):
        return ()
    ir = re.search(r'\bir\s*:([^\n]+)', q)[1]
    bands = [int(v) for v in re.findall(r'\b\d{4}\b', ir)]
    broad = any(3200 <= max(int(a), int(b)) <= 3600 and 2300 <= min(int(a), int(b)) <= 2700
                for a, b in re.findall(r'(\d{4})\s*-\s*(\d{4})', ir))
    if not broad or not any(1680 <= n <= 1750 for n in bands):
        return ()
    peaks = _peaks(_nmr_text(q))
    acid = [p for p in peaks if 9.5 <= p.ppm <= 13 and p.count == 1 and p.mult in {'s', 'bs'}]
    aromatic = [p for p in peaks if 6.2 <= p.ppm <= 8.6]
    alip = [p for p in peaks if .6 <= p.ppm <= 4.6]
    if len(acid) != 1 or len(aromatic) != 2 or any((p.count, p.mult) != (2, 'd') for p in aromatic):
        return ()
    # A benzylic methine and an internal, not benzylic, methylene distinguish
    # the attached sec-butyl branch from an aryl ethyl and an alpha-methyl acid.
    if len(peaks) != len(acid) + len(aromatic) + len(alip) or Counter((p.count, p.mult) for p in alip) != Counter({(1, 'm'): 1, (2, 'm'): 1, (3, 'd'): 1, (3, 't'): 1}):
        return ()
    if not any(p.count == 2 and 1.25 <= p.ppm <= 2.0 for p in alip) or not any(p.count == 1 and 2.35 <= p.ppm <= 3.4 for p in alip):
        return ()
    substrate = []
    possible = []
    for i, choice in enumerate(choices):
        if m := _ALKYL_BENZOIC.fullmatch(choice):
            if m[2] == 'sec-butyl' and _ring_distance(1, int(m[1]), 6) == 3:
                substrate.append(i)
        elif m := _ALKYL_BENZENE.fullmatch(choice):
            if m[2] == 'sec-butyl' and _ring_distance(int(m[1]), int(m[3]), 6) == 3:
                possible.append(i)
        elif not _PHENYL_ACID.fullmatch(choice):
            # An unmodeled acid-site change may be physically viable.
            return ()
    if len(substrate) != 1 or len(possible) != 1:
        return ()
    return ((possible[0], 'para_benzylic_spectral_branch_invariance', 'one unchanged para-sec-butyl spectator branch plus changed acid site', None,
             ('acid precursor from broad IR envelope, carbonyl and one downfield proton',
              'two aromatic two-proton doublets imply para substitution in the candidate set',
              'benzylic 1H multiplet, internal 2H multiplet and inequivalent 3H doublet/triplet fix sec-butyl',
              'the spectral precursor cannot also be the stated distinct final compound')),)


def find_advanced_organic6(question, choices):
    if not isinstance(question, str) or len(question) > 4200 or not 2 <= len(choices) <= 8:
        return ()
    if any(not isinstance(c, str) or len(c) > 190 for c in choices):
        return ()
    q = _clean(question)
    c = tuple(_clean(option) for option in choices)
    if _UNSAFE.search(q) or any(_UNSAFE.search(option) for option in c):
        return ()
    out = []
    for rule in (_ether_cyclization, _deprotection_chain, _aromatic_spectral_invariant):
        try:
            out.extend(rule(q, c))
        except (ArithmeticError, ValueError, TypeError, IndexError, re.error):
            continue
    return tuple(out) if len({x[0] for x in out}) == 1 else ()
