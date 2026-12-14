# SPDX-License-Identifier: Apache-2.0
"""Observe small molecule structures without proposing reaction products."""

from collections import Counter
import re

from .molecular_graph import parse_molecule


_WORDS = {n: i for i, n in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}


def _integer(raw):
    value = raw.strip().casefold()
    if value in _WORDS:
        return _WORDS[value]
    return int(value) if re.fullmatch(r"\d{1,2}", value) else None


def _matrix(mol):
    n = len(mol.atoms)
    edges = [[0]*n for _ in range(n)]
    for a,b,o in mol.bonds:
        edges[a][b] = edges[b][a] = o
    return edges


def _colors(mol, edges):
    palette = [(element, h) for element,h in zip(mol.atoms,mol.hydrogens)]
    colors = [palette.index(value) for value in palette]
    for _ in colors:
        descriptions = [(colors[a], tuple(sorted((o,colors[b]) for b,o in enumerate(neighborhood) if o)))
                        for a,neighborhood in enumerate(edges)]
        uniform = [descriptions.index(key) for key in descriptions]
        if uniform == colors:
            return colors
        colors = uniform
    return colors


def _automorphism(edges, colors, i, j, limit, center=None):
    mapping = {i:j} if center is None else {center:center,i:j}
    occupied = set(mapping.values())
    n = len(colors)

    def viable(a,b):
        return colors[a] == colors[b] and all(edges[a][u] == edges[b][v] for u,v in mapping.items())

    def finish():
        limit[0] -= 1
        if limit[0] < 0:
            raise OverflowError('bounded structural symmetry search')
        if len(mapping)==n:
            return True
        possible = [(a,[b for b in range(n) if b not in occupied and viable(a,b)])
                    for a in range(n) if a not in mapping]
        a,targets = min(possible,key=lambda option:len(option[1]))
        for b in targets:
            mapping[a]=b; occupied.add(b)
            if finish():
                return True
            occupied.remove(b); del mapping[a]
        return False

    return colors[i]==colors[j] and (center is None or edges[i][center]==edges[j][center]) and finish()


def _carbon_environments(mol):
    # Saturated acyclic frameworks avoid counting implicit stereochemical or
    # rigid-ring distinctions as if they were resolved by an unlabeled graph.
    n = len(mol.atoms)
    if not n or n > 24 or len(mol.bonds) != n-1 or any(order!=1 for _,_,order in mol.bonds):
        return None
    if set(mol.atoms)-{'C','O'}:
        return None
    edges = _matrix(mol)
    colors = _colors(mol,edges)
    representatives=[]
    remaining=[40000]
    try:
        # For a potentially stereogenic tetrahedral center, demand proof that
        # two branches are identical while the carbon center is held fixed.
        for i,element in enumerate(mol.atoms):
            if element=='C' and mol.hydrogens[i]<2:
                neighbors=[j for j,bond in enumerate(edges[i]) if bond]
                if not any(_automorphism(edges,colors,a,b,remaining,i)
                           for j,a in enumerate(neighbors) for b in neighbors[j+1:]):
                    return None
        for i,element in enumerate(mol.atoms):
            if element=='C' and not any(_automorphism(edges,colors,i,j,remaining) for j in representatives):
                representatives.append(i)
    except OverflowError:
        return None
    return len(representatives) if representatives else None


def _formula(mol):
    return Counter(mol.atoms) + Counter({'H':sum(mol.hydrogens)})


def _isomorphic(left,right):
    if _formula(left)!=_formula(right) or len(left.bonds)!=len(right.bonds):
        return False
    a, b = _matrix(left), _matrix(right)
    kinds = lambda mol,matrix: [(symbol,h,tuple(sorted(order for order in row if order)))
                  for symbol,h,row in zip(mol.atoms,mol.hydrogens,matrix)]
    first,second=kinds(left,a),kinds(right,b)
    if Counter(first)!=Counter(second):
        return False
    mapping={}
    used=set()
    budget=20000

    def search():
        nonlocal budget
        budget-=1
        if budget<0:
            raise OverflowError('bounded graph identity search')
        if len(mapping)==len(first):
            return True
        next_pairs = [(x,[y for y,m in enumerate(second) if y not in used and m==label
                         and all(a[x][u]==b[y][v] for u,v in mapping.items())])
                     for x,label in enumerate(first) if x not in mapping]
        x, matches = min(next_pairs,key=lambda pair:len(pair[1]))
        for y in matches:
            mapping[x]=y
            used.add(y)
            if search():
                return True
            used.remove(y)
            del mapping[x]
        return False

    return search()


def _complete_formula(value):
    raw = value.strip().replace(' ', '').translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789'))
    if not re.fullmatch(r'(?:[CHO](?:[1-9][0-9]?)?)+',raw):
        return None
    records = re.findall(r'([CHO])([1-9][0-9]?)?',raw)
    if len({a for a,_ in records})!=len(records):
        return None
    return Counter({a:int(n or 1) for a,n in records})


def find_molecular_observations(question, choices):
    if len(question)>2000 or any(len(option)>180 for option in choices):
        return ()
    q=question.strip().strip('?.').replace('¹³C','13C').replace('^{13}C','13C')
    observation=r'(?:distinct |different )?13\s*C(?:-NMR| NMR) (?:signals|resonances|environments)'
    forward=re.fullmatch(rf'how many {observation} (?:are (?:expected|observed)|would be (?:expected|observed)) (?:in|for|from) (.+)',q,re.I)
    backward=re.fullmatch(rf'which (?:of (?:the|these) )?(?:following )?(?:compounds?|molecules?|structures?) (?:would (?:show|give|have)|(?:shows|gives|has)) (\d{{1,2}}|\w+) {observation}',q,re.I)
    formula=re.fullmatch(r'(?:what is|determine|find|give) the molecular formula (?:of|for) (.+)',q,re.I)
    isomer=re.fullmatch(r'which (?:of the following )?(?:compound|molecule|structure) is a (?:constitutional|structural) isomer of (.+)',q,re.I)
    if forward:
        mol=parse_molecule(forward[1]); number=_carbon_environments(mol) if mol else None
        if number is None: return ()
        hits=[i for i,x in enumerate(choices) if _integer(x)==number]
        return ((hits[0], 'carbon_nmr_graph_orbits', float(number), None, ('structural carbon symmetry classes',)),) if len(hits)==1 else ()
    if backward:
        target=_integer(backward[1])
        if target is None: return ()
        counts=[None if (mol:=parse_molecule(x)) is None else _carbon_environments(mol) for x in choices]
        if any(number is None for number in counts): return ()
        hits=[i for i,number in enumerate(counts) if number==target]
        return ((hits[0], 'carbon_nmr_graph_orbits_by_structure', float(target), None, ('structural carbon symmetry classes',)),) if len(hits)==1 else ()
    if formula:
        mol=parse_molecule(formula[1])
        if mol is None: return ()
        atom_counts=_formula(mol)
        hits=[i for i,x in enumerate(choices) if _complete_formula(x)==atom_counts]
        form=''.join(k+(str(v) if v!=1 else '') for k,v in sorted(atom_counts.items()))
        return ((hits[0], 'molecular_formula_from_graph', form, None, ('chemical graph and local valence',)),) if len(hits)==1 else ()
    if isomer:
        first=parse_molecule(isomer[1])
        alternatives=[parse_molecule(c) for c in choices]
        if first is None or any(m is None for m in alternatives):
            return ()
        try:
            hits=[i for i,m in enumerate(alternatives) if _formula(first)==_formula(m) and not _isomorphic(first,m)]
        except OverflowError:
            return ()
        return ((hits[0],'constitutional_isomer_graph_difference','same atom counts, different bonding',None,
                 ('valence and elemental balance', 'exact graph nonisomorphism')),) if len(hits)==1 else ()
    return ()
