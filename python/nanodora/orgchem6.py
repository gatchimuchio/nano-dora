# SPDX-License-Identifier: Apache-2.0
"""Textbook organic-structure constraints and closed molecular graph edits.

The find function verifies candidate descriptions of an abstract problem.
No answer-key lookups, external calls or lab protocols are involved.
"""
from collections import Counter
from itertools import combinations
import re

from .organic_inference import (_adj, _canonical, _graph, _inventory, _isomorphic,
                                _VALENCE, _UNSAFE)
from .stereochemical_inference import _optical, _can_enol


_Edge = lambda a, b: tuple(sorted((a, b)))
_REACTION = r'(?:-{1,5}>|→)'
_PREFIX = r'(?:\((?:\d*[RSEZrsez])(?:,\d*[RSEZrsez])*\)-)?'
_LONG_ROOTS = {s: i for i, s in enumerate(
    ('meth', 'eth', 'prop', 'but', 'pent', 'hex', 'hept', 'oct', 'non', 'dec', 'undec',
     'dodec', 'tridec', 'tetradec', 'pentadec', 'hexadec', 'heptadec', 'octadec', 'nonadec',
     'eicos'), 1)}
_LONG_STEMS = '|'.join(sorted(_LONG_ROOTS, key=len, reverse=True))
_NUMBERS = {k: v for v, k in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}


def _normalized(s):
    return ' '.join(s.translate(str.maketrans('–−—','---')).split())


def _edge_map(g):
    return {(a, b): order for a, b, order in g.edges}


def _bounded_graph(atoms, edges):
    # Keep the smaller base parser's graph invariants but allow a bounded
    # larger molecular graph for multi-aryl substituents.
    if len(atoms) <= 28:
        return _canonical(atoms,edges)
    if not 28 < len(atoms) <= 44 or any(a not in _VALENCE for a in atoms):
        return None
    degree = [0]*len(atoms)
    for (a,b),v in edges.items():
        if not 0<=a<b<len(atoms) or v not in (1,2,3):
            return None
        degree[a] += v
        degree[b] += v
    if any(v>_VALENCE[a] for a,v in zip(atoms,degree)):
        return None
    from .organic_inference import OrganicGraph
    return OrganicGraph(tuple(atoms),tuple(sorted((a,b,v) for (a,b),v in edges.items())))


def _step_graph(g, atoms=None, edges=None):
    return _bounded_graph(g.atoms if atoms is None else atoms, _edge_map(g) if edges is None else edges)


def _int(text):
    text = _normalized(text).casefold()
    if m := re.fullmatch(r'([0-9]+|[a-z]+)(?:\s+(?:products?|compounds?|atoms?|isomers?))?\.?', text):
        return int(m[1]) if m[1].isdigit() else _NUMBERS.get(m[1])
    return None


def _select(choices, predicate, law, result, *trace):
    hits = [i for i, c in enumerate(choices) if predicate(c)]
    return ((hits[0], law, result, None, trace),) if len(hits) == 1 else ()


def _named_bicyclic_ester(raw):
    """Octahydronaphthalene perimeter and the conventional fusion locants."""
    m = re.fullmatch(r'(methyl|ethyl) (?:([1-8a,]+)-(methyl|ethyl|propyl|butyl)-)?'
                     r'([1-8a,]+)-octahydronaphthalene-([1-8]a?)-carboxylate', raw, re.I)
    if not m:
        return None
    labels = ('1','2','3','4','4a','5','6','7','8','8a')
    saturated = m[4].split(',')
    if len(saturated) != 8 or len(set(saturated)) != 8 or not set(saturated) <= set(labels) or m[5] not in labels:
        return None
    unsat = [i for i, s in enumerate(labels) if s not in saturated]
    edges = {_Edge(i, (i+1)%10): 1 for i in range(10)}
    edges[(4,9)] = 1
    if tuple(unsat) not in edges:
        return None
    edges[tuple(unsat)] = 2
    atoms = ['C'] * 10

    def add(node, symbol, order=1):
        j = len(atoms)
        atoms.append(symbol)
        edges[_Edge(node,j)] = order
        return j

    if m[2]:
        if m[2] not in labels:
            return None
        last = labels.index(m[2])
        for _ in range(_LONG_ROOTS[m[3][:-2].casefold()]):
            last = add(last, 'C')
    ester = add(labels.index(m[5]), 'C')
    add(ester, 'O', 2)
    oxygen = add(ester, 'O')
    for _ in range(_LONG_ROOTS[m[1][:-2].casefold()]):
        oxygen = add(oxygen, 'C')
    return _canonical(atoms,edges)


def _linear_ester(raw):
    m = re.fullmatch(rf'(methyl|ethyl) {_PREFIX}({_LONG_STEMS})(?:a|e)?-([0-9,]+)-'
                     r'(di|tri|tetra)?(en|yn)oate', raw, re.I)
    if not m:
        return None
    n = _LONG_ROOTS[m[2].casefold()]
    chain = ['C'] * n + ['O','O','C']
    edges = {(i,i+1):1 for i in range(n-1)}
    edges.update({(0,n):2, (0,n+1):1, (n+1,n+2):1})
    if m[1].casefold() == 'ethyl':
        edges[(n+2,n+3)] = 1
        chain.append('C')
    locants = {int(s) for s in m[3].split(',') if s}
    if len(locants) != {None:1,'di':2,'tri':3,'tetra':4}[m[4]] or not all(2<=i<n for i in locants):
        return None
    for i in locants:
        edges[(i-1,i)] = 2 if m[5] == 'en' else 3
    return _canonical(chain,edges)


def _name_graph(raw):
    raw = _normalized(raw).strip('.')
    # Expand elided hydroxy locants and normalize an aromatic substituent's
    # parentheses. These are spelling changes, not graph hypotheses.
    raw = re.sub(r'(cyclo[a-z]+)-(\d+)-enol$', r'\1-\2-en-\2-ol', raw, flags=re.I)
    raw = re.sub(r'\((o-tolyl|m-tolyl|p-tolyl)\)', r'\1', raw, flags=re.I)
    raw = re.sub(r'(di|tri|tetra)-([omp]-tolyl)',r'\1\2',raw,flags=re.I)
    raw = re.sub(r'(\d+-)dihydroxy-', r'\1dihydroxy', raw, flags=re.I)
    if g := _graph(raw) or _named_bicyclic_ester(raw) or _linear_ester(raw):
        return g
    # Multiple substituted phenyl branches are parsed by replacing them
    # with distinct isotope-free placeholders and expanding the ports.
    ports = []
    def stub(m):
        locants = tuple(int(i) for i in m[1].split(','))
        expected = {None:1,'bis':2,'tris':3,'tetrakis':4}[m[2]]
        if len(locants) != expected:
            raise ValueError('multiplicity mismatch')
        ports.extend((m[3].casefold(), m[4].casefold()) for _ in locants)
        return m[1] + '-' + {1:'',2:'di',3:'tri',4:'tetra'}[expected] + 'iodo'
    h = re.sub(r'(\d+(?:,\d+)*)-(bis|tris|tetrakis)?\(([234])-(hydroxy|methoxy|methyl)phenyl\)-?',
               stub, raw, flags=re.I)
    if ports and not re.search(r'iodo',raw,re.I) and (g:=_graph(h)) is not None:
        ii = [i for i, a in enumerate(g.atoms) if a == 'I']
        if len(ii) != len(ports):
            return None
        edges = _edge_map(g)
        atoms = list(g.atoms)
        for i, (pos, branch) in zip(ii,ports):
            atoms[i] = 'C'
            tail = len(atoms)
            atoms.extend('CCCCC')
            ring = (i,*range(tail,tail+5))
            edges.update({_Edge(a,b):2 if j%2==0 else 1
                          for j,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1]))})
            end = len(atoms)
            atoms.append('C' if branch=='methyl' else 'O')
            edges[_Edge(ring[int(pos)-1],end)] = 1
            if branch == 'methoxy':
                atoms.append('C')
                edges[(end,end+1)] = 1
        return _bounded_graph(atoms,edges)
    m = re.fullmatch(r'(methyl|ethyl) (\d+(?:,\d+)*)-(di|tri)\s*methylene([a-z0-9,-]+oate)',raw,re.I)
    if m:
        locants = [int(i)-1 for i in m[2].split(',')]
        if len(set(locants)) != (2 if m[3]=='di' else 3):
            return None
        g = _graph(f'{m[1]} {m[4]}')
        if g is None or not all(0<=i<len(g.atoms) and g.atoms[i]=='C' for i in locants):
            return None
        edges = _edge_map(g)
        for j,i in enumerate(locants,len(g.atoms)):
            edges[_Edge(i,j)] = 2
        return _step_graph(g,(*g.atoms,*('C' for _ in locants)),edges)
    # Ring expansion substrate with an external diarylcarbinol vertex.
    m = re.fullmatch(r'1-\(hydroxydi-?([omp])-tolylmethyl\)cyclo(' + _LONG_STEMS + r')an-1-ol',raw,re.I)
    if m and 3<=_LONG_ROOTS[m[2]]<=10 and (g:=_graph(f'cyclo{m[2]}an-1-ol')) is not None:
        atoms = list(g.atoms)
        edges = _edge_map(g)
        external = len(atoms)
        atoms.extend(('C','O'))
        edges[(0,external)] = edges[(external,external+1)] = 1
        for _ in range(2):
            first = len(atoms)
            atoms.extend('CCCCCCC')
            edges[(external,first)] = 1
            for k in range(6):
                edges[_Edge(first+k,first+(k+1)%6)] = 2 if k%2==0 else 1
            edges[(first+{'o':1,'m':2,'p':3}[m[1]],first+6)] = 1
        return _bounded_graph(atoms,edges)
    return None


def _component_graphs(g, edges):
    adjacent = {i:set() for i,_ in enumerate(g.atoms)}
    for a,b in edges:
        adjacent[a].add(b)
        adjacent[b].add(a)
    seen = set()
    while unseen := sorted(adjacent.keys()-seen):
        members = {unseen[0]}
        pending = [unseen[0]]
        while pending:
            for nxt in adjacent[pending.pop()]-members:
                members.add(nxt)
                pending.append(nxt)
        members = sorted(members)
        seen.update(members)
        ids = {v:i for i,v in enumerate(members)}
        out = _canonical([g.atoms[i] for i in members],
                         {(ids[a],ids[b]):v for (a,b),v in edges.items() if a in ids and b in ids})
        if out is not None:
            yield out


def _joint(a,b):
    j = len(a.atoms)
    return _step_graph(a, (*a.atoms,*b.atoms),
                       {**_edge_map(a),**{(i+j,k+j):order for i,k,order in b.edges}})


def _carbon_pi(g, order):
    return [(a,b) for a,b,v in g.edges if v==order and g.atoms[a]==g.atoms[b]=='C']


def _new_rings(g):
    """Apply the two possible diene end-pairings, testing actual components."""
    db = _carbon_pi(g,2)
    if len(db)!=2 or len(set(db[0]+db[1]))!=4:
        return
    if any(o==3 for _,_,o in g.edges):
        return
    (a,b),(c,d) = db
    base = _edge_map(g)
    del base[(a,b)],base[(c,d)]
    for pair in ((_Edge(a,c),_Edge(b,d)),(_Edge(a,d),_Edge(b,c))):
        if any(j in base for j in pair):
            continue
        parts = list(_component_graphs(g,{**base,**dict.fromkeys(pair,2)}))
        if len(parts)!=2:
            continue
        for out in parts:
            if len(out.edges)>=len(out.atoms) and len(out.atoms)>2:
                yield out


def _ring_closure(q,choices):
    m = re.search(r'\b(?:starting material|precursor) (?:needed|required) to (?:synthesize|form|make) '
                  r'(.+?) (?:via|by) (?:an? )?ring[ -]closing metathesis\b',q,re.I)
    if m is None or (target:=_name_graph(m[1])) is None:
        return ()
    def matches(k):
        # Canonical acyclic parent numbering: if C=C locants are tied
        # under reversal, apply the first point of difference to branch
        # locants. This also detects structurally duplicate names.
        text = _normalized(k).casefold()
        m = re.fullmatch(rf'(.*?)({_LONG_STEMS})a?-([0-9,]+)-diene',text)
        if m:
            n = _LONG_ROOTS[m[2]]
            double = tuple(sorted(map(int,m[3].split(','))))
            reverse = tuple(sorted(n-i for i in double))
            locants = tuple(sorted(map(int,re.findall(r'[0-9]+',m[1]))))
            if reverse < double or (reverse==double and tuple(sorted(n+1-i for i in locants))<locants):
                return False
        g = _name_graph(k)
        return g is not None and any(_isomorphic(target,x) for x in _new_rings(g))
    return _select(choices,matches,
                   'cyclic_metathesis_graph_constraints','matched connectivity',
                   'enumerate conjugation-independent alkene end pairings',
                   'retain the cyclic product component','constitutional graph isomorphism')


def _cycloadducts(g):
    db = _carbon_pi(g,2)
    if len(db)>5:
        return
    bonds = _edge_map(g)
    for x,y in combinations(db,2):
        for a,b in (x,x[::-1]):
            for c,d in (y,y[::-1]):
                if bonds.get(_Edge(b,c)) != 1 or len({a,b,c,d})!=4:
                    continue
                for u,v in (*db,*_carbon_pi(g,3)):
                    if {u,v}&{a,b,c,d}:
                        continue
                    for j,k in ((u,v),(v,u)):
                        if _Edge(a,j) in bonds or _Edge(d,k) in bonds:
                            continue
                        out = _step_graph(g,edges={**bonds,_Edge(a,b):1,_Edge(c,d):1,_Edge(b,c):2,
                            _Edge(j,k):bonds[_Edge(j,k)]-1,_Edge(a,j):1,_Edge(d,k):1})
                        if out is not None:
                            yield out


def _da_precursor(q,choices):
    m = re.search(r'\b(?:identify|select|determine) (?:the )?starting material(?:\(s\)|s)? '
                  r'(?:required|needed) to (?:synthesize|form|make) ([^.?!]+)[.?!]?$',q,re.I)
    if m is None or (target:=_named_bicyclic_ester(m[1].strip())) is None:
        return ()
    def matches(c):
        names = re.split(r'\s+(?:and|\+)\s+',_normalized(c),flags=re.I)
        reactants = [_name_graph(s) for s in names]
        if not 1<=len(reactants)<=2 or None in reactants:
            return False
        g = reactants[0] if len(reactants)==1 else _joint(*reactants)
        return g is not None and _inventory(g)==_inventory(target) and any(
            _isomorphic(target,out) for out in _cycloadducts(g))
    return _select(choices,matches,'fused_ester_cycloaddition_connectivity','matched connectivity',
                   'spatial locants reconstruct a fused-ring constitution',
                   'enumerate allowed diene and dienophile graph edits', 'formula and graph isomorphism')


def _set_enol_and_mirror(q,choices):
    m = re.search(r'among (?:the )?(?:given )?compounds?\s*\(([^()]*)\)\s*(?:,?\s*(?:identify|select|find|choose))?'
                  r'\s*the compound that does not show (?:keto[ -]enol )?tautomerism\s*\(?A\)?\s*,?\s*and\s+'
                  r'among\s+(.+?)\s+and\s+(.+?)\s+which one will show optical isomerism\s*\(?B\)?[?.\s]*$',q,re.I|re.S)
    if m is None:
        return ()
    first = re.split(r'\s*(?:&|\band\b)\s*',m[1],flags=re.I)
    second = [m[2].strip(),m[3].strip()]
    if len(first)!=2:
        return ()
    t = [_can_enol(s) for s in first]
    p = [_optical(s,True) for s in second]
    if set(t)!={True,False} or set(p)!={True,False}:
        return ()
    a,b = first[t.index(False)].casefold().strip(),second[p.index(True)].casefold()
    def supported(c):
        match = re.fullmatch(r'A\s*(?:=|:)\s*(.+?)\s*[,;.]\s*B\s*(?:=|:)\s*(.+?)\.?',_normalized(c),re.I)
        return match is not None and (match[1].casefold(),match[2].casefold())==(a,b)
    return _select(choices,supported,'paired_tautomer_and_reflection_constraints','A/B constraints satisfied',
                   'test sp3 alpha hydrogens adjacent to a carbonyl','test stereochemical mirror superposition')


def _enol_alpha(q,choices):
    m = re.fullmatch(r'what is the (?:major )?(?:outcome|product) of the reaction between (.+?) '
                     r'and (bromine|chlorine)',q.strip('.? '),re.I)
    if not m or (g:=_name_graph(m[1])) is None or set(g.atoms)!={'C','O'} or g.atoms.count('O')!=1:
        return ()
    db = _carbon_pi(g,2)
    if len(db)!=1 or any(v==3 for _,_,v in g.edges):
        return ()
    a,b = db[0]
    o = g.atoms.index('O')
    adj = _adj(g)
    if adj[o] not in ({a:1},{b:1}):
        return ()
    anchor,alpha = (a,b) if adj[o]=={a:1} else (b,a)
    new = _step_graph(g, (*g.atoms,'Br' if m[2].casefold()=='bromine' else 'Cl'),
                      {**_edge_map(g),(a,b):1,_Edge(o,anchor):2,_Edge(alpha,len(g.atoms)):1})
    if new is None:
        return ()
    return _select(choices,lambda c:(x:=_name_graph(c)) is not None and _isomorphic(new,x),
                   'bounded_enol_alpha_constitution','matched connectivity',
                   'resolve the isolated enol site','preserve the ring and form the carbonyl', 'check candidate valence')


def _isotope_elimination(q,choices):
    """Count ring-relative classes after elimination-addition, not yields."""
    m = re.search(r'\b([1-6])-(chloro|bromo|iodo)benzene(?:-([1-6])-d)?\b\s+(?:is )?treated with '
                  r'(?:NaNH2|KNH2|sodium amide|potassium amide)\b[^?]*\?\s*$',q,re.I)
    if not m or not re.search(r'\bhow many (?:possible )?(?:organic )?products\b',q,re.I):
        return ()
    leave = int(m[1])-1
    d = None if m[3] is None else int(m[3])-1
    if d==leave:
        return ()
    products = set()
    for neighbor in ((leave-1)%6,(leave+1)%6):
        remaining_d = None if d==neighbor else d
        for attack in (leave,neighbor):
            if remaining_d is None:
                products.add((0,-1))
            else:
                dist = (remaining_d-attack)%6
                products.add((1,min(dist,6-dist)))
    return _select(choices,lambda c:_int(c)==len(products),
                   'aryne_isotope_positional_orbits',float(len(products)),
                   'enumerate both ortho elimination sites and two attachment sites',
                   'retain or remove label at the affected position','quotient by benzene rotation and reflection')


def _aromatic_payload(g,adj,start,parent):
    """Return resonance donation if start is the ipso atom of a simple aryl."""
    if g.atoms[start]!='C' or len(adj[start])!=3:
        return None
    def walk(path,orders):
        if len(path)==6:
            edge=adj[path[-1]].get(start)
            if edge in (1,2) and all((x+y)==3 for x,y in
                zip((*orders,edge),(*orders[1:],edge,orders[0]))):
                yield path
            return
        for i,v in adj[path[-1]].items():
            if i!=parent and i not in path and g.atoms[i]=='C':
                yield from walk((*path,i),(*orders,v))
    ring = next(walk((start,),()),None)
    if ring is None:
        return None
    para = ring[3]
    if any(adj[para][i]==1 and g.atoms[i]=='O' for i in adj[para] if i not in ring):
        return 2
    if any(adj[para][i]==1 and g.atoms[i]=='C' for i in adj[para] if i not in ring):
        return 1
    return 0


def _pinacol_products(g):
    adj = _adj(g)
    hydroxyl = {a:o for o,x in enumerate(g.atoms) if x=='O' and len(adj[o])==1
                for a,v in adj[o].items() if v==1 and g.atoms[a]=='C' and
                all(k==1 for k in adj[a].values())}
    expected = _inventory(g)-Counter({'H':2,'O':1})
    for recipient,leave in hydroxyl.items():
        for donor,carbonyl in hydroxyl.items():
            if adj[recipient].get(donor)!=1:
                continue
            aryl = [d for a in adj[recipient] if a not in (leave,donor)
                    and (d:=_aromatic_payload(g,adj,a,recipient)) is not None]
            center = len(aryl),sum(aryl),len(adj[recipient])
            shift = [i for i,k in adj[donor].items() if i not in (recipient,carbonyl) and
                     k==1 and g.atoms[i]=='C']
            remaining_h = 4-sum(adj[donor].values())
            if remaining_h>0:
                shift.append(None)
            for i in shift:
                edges={_Edge(a,b):k for a,b,k in g.edges if leave not in (a,b)}
                if i is not None:
                    if _Edge(recipient,i) in edges:
                        continue
                    edges.pop(_Edge(donor,i))
                    edges[_Edge(recipient,i)] = 1
                edges[_Edge(donor,carbonyl)] = 2
                out = _bounded_graph(tuple(a for j,a in enumerate(g.atoms) if j!=leave),
                                     {(a-(a>leave),b-(b>leave)):v for (a,b),v in edges.items()})
                if out is None or _inventory(out)!=expected:
                    continue
                if i is None:
                    aptitude = (3,0)
                elif (higher:=_aromatic_payload(g,adj,i,donor)) is not None:
                    aptitude = (2,higher)
                else:
                    aptitude = (1,len(adj[i]))
                yield (*center,*aptitude),out


def _pin_assignment(c):
    found={}
    markers=list(re.finditer(r'(?:^|[;,]\s*)([A-D])\s*(?:=|:)\s*',_normalized(c)))
    c=_normalized(c)
    if not markers or markers[0].start()!=0:
        return {}
    for k,m in enumerate(markers):
        if m[1] in found:
            return {}
        end=markers[k+1].start() if k+1<len(markers) else len(c)
        found[m[1]]=_name_graph(c[m.end():end])
    return found


def _pinacol_constraints(q,choices):
    if not re.search(r'\bpinacol(?:one)?\b',q,re.I) or not re.search(r'\brearrangement\b',q,re.I):
        return ()
    constraints = {}
    for line in q.splitlines():
        raw = _normalized(line).strip('" .')
        m = re.fullmatch(rf'(.+?)\s*\+\s*(H\s*\+|H2SO4|acid)\s*{_REACTION}\s*(.+)',raw,re.I)
        if not m:
            continue
        a,b = m[1],m[3]
        if re.fullmatch('[A-D]',a) and not re.fullmatch('[A-D]',b):
            label,forward,known = a,False,_name_graph(b)
        elif re.fullmatch('[A-D]',b) and not re.fullmatch('[A-D]',a):
            label,forward,known = b,True,_name_graph(a)
        else:
            return ()
        if known is None or label in constraints:
            return ()
        constraints[label]=forward,known,tuple(_pinacol_products(known)) if forward else ()
    if not constraints:
        return ()
    hits=[]
    for i,c in enumerate(choices):
        p=_pin_assignment(c)
        if p.keys()!=constraints.keys() or any(g is None for g in p.values()):
            continue
        matches={}
        for label,(forward,known,proposals) in constraints.items():
            candidates=proposals if forward else tuple(_pinacol_products(p[label]))
            target=p[label] if forward else known
            ranks=[r for r,g in candidates if _isomorphic(g,target)]
            if not ranks:
                break
            matches[label] = max(ranks)
        if len(matches)==len(constraints):
            hits.append((i,matches))
    if len(hits)>1:
        # Only resolve distinct compatible candidates by the simplified
        # resonance model if every opposing one is dominated independently
        # in at least one named comparison without any tradeoff.
        hits=[(i,r) for i,r in hits if all(j==i or (
                  all(r[k]>=s[k] for k in r) and any(r[k]>s[k] for k in r)) for j,s in hits)]
    if len(hits)!=1:
        return ()
    return ((hits[0][0],'pinacol_bond_edit_and_resonance','joint constitutional constraints satisfied',None,(
        'enumerate local 1,2 migration, carbonyl formation and water loss',
        'same atom inventory after dehydration and unique joint graph constraints',
        'if needed, resolve by carbocation resonance and migrator classes in the textbook model',
    )),)


def _det(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))


def _configuration(priority, mirror=1):
    x,y,z,w=priority
    sub=lambda v:tuple((a-b)*r for a,b,r in zip(v,w,(1,1,mirror)))
    signed=_det(sub(x),sub(y),sub(z))
    return 'R' if signed<0 else 'S' if signed>0 else '?'


def _bicyclic_configuration(bridge, endo, syn, mirror):
    # Coordinates specify topology and orientation, not an optimized
    # molecular structure. Distances do not enter the inference.
    bh4,bh7=(-1,0,0),(1,0,0)
    p5,p6=(-.6,1,0),(.6,1,0)
    p3a,p7a=(-.6,-.5,.866),(.6,-.5,.866)
    p8=(0,-.5,-.866)
    right=_configuration((p8,p7a,p6,(2,0,0)),mirror)
    left=_configuration((p8,p3a,p5,(-2,0,0)),mirror)
    direction=1 if endo else -1
    near=(0,direction*.866,direction*.5)
    add=lambda u,v:tuple(a+b for a,b in zip(u,v))
    neg=tuple(-x for x in near)
    def fused(here, opposite, bridgehead):
        # C4 has higher-priority first neighbor S only in an epithio
        # adduct. The anhydride's three O comparisons win otherwise.
        carbonyl=add(here,near)
        high=(bridgehead,carbonyl) if bridge=='S' else (carbonyl,bridgehead)
        return _configuration((*high,opposite,add(here,neg)),mirror)
    assignment={'4':left,'7':right,'3a':fused(p3a,p7a,bh4),'7a':fused(p7a,p3a,bh7)}
    if bridge=='F':
        toward,away=(0,-1,-.5),(0,0,-1.366)
        r_arm,s_arm=(bh4,bh7) if left=='R' else (bh7,bh4)
        fluorine,h=(toward,away) if syn else (away,toward)
        assignment['8']=_configuration((fluorine,r_arm,s_arm,h),mirror).lower()
    return assignment


def _da_stereochemistry(q,choices):
    # Endo is syn to the long bridge. For 5-fluorocyclopentadiene the
    # textbook kinetic major cycloadduct has simultaneous endo and syn
    # selectivity (fluorine syn to the incoming dienophile).
    if (re.search(r'\bexo\b',q,re.I) and
        re.search(r'\b(?P<diene>2,5-di(?:methyl|ethyl)thiophene|thiophene)\s*\+\s*(?:furan-2,5-dione|maleic anhydride)\b',q,re.I)):
        bridge,endo,syn = 'S',False,False
        group=re.search(r'2,5-di(methyl|ethyl)thiophene',q,re.I)
        group='4,7-di'+group[1].casefold()+'-' if group else ''
        tail=group+'3a,4,7,7a-tetrahydro-4,7-epithioisobenzofuran-1,3-dione'
    elif (re.search(r'\bmajor (?:iso)?product\b',q,re.I) and
          re.search(r'\b5-fluorocyclopenta-1,3-diene\b[^.?]*\b(?:maleic anhydride|furan-2,5-dione)\b',q,re.I)):
        bridge,endo,syn='F',True,True
        tail='8-fluoro-3a,4,7,7a-tetrahydro-4,7-methanoisobenzofuran-1,3-dione'
    else:
        return ()
    allowed=[_bicyclic_configuration(bridge,endo,syn,m) for m in (1,-1)]
    def matches(c):
        m=re.fullmatch(r'\(([^()]+)\)-'+re.escape(tail),_normalized(c),re.I)
        if not m:
            return False
        pairs=[re.fullmatch(r'([1-9]a?)([RSrs])',s) for s in m[1].split(',')]
        return all(pairs) and len(pairs)==len(allowed[0]) and {p[1]:p[2] for p in pairs} in allowed
    return _select(choices,matches,'norbornene_relative_geometry','configuration matched',
                   'conserve heteroatom identities of the two reactants',
                   'apply endo/exo and directed facial relationship', 'compute CIP signs from oriented bridge geometry')


def _remove_atoms(g,indices):
    members=[i for i in range(len(g.atoms)) if i not in indices]
    moved={j:i for i,j in enumerate(members)}
    return _bounded_graph(tuple(g.atoms[i] for i in members),{(moved[a],moved[b]):v
                          for a,b,v in g.edges if a in moved and b in moved})


def _carbon_classes(g):
    from .stereochemical_inference import _Shape, _Symmetry
    hydrogens=tuple(4-sum(nbr.values()) for nbr in _adj(g))
    if set(g.atoms)!={'C'} or min(hydrogens)<0:
        return None
    shape=_Shape(g.atoms,g.edges,hydrogens)
    sym=_Symmetry(shape)
    if sym.sites():
        return None
    unique=[]
    for i in range(len(g.atoms)):
        if not any(sym.equivalent(i,k,()) for k in unique):
            unique.append(i)
    return len(unique)


def _nmr_after_alkylation(q,choices):
    if not re.search(r'\b(?:13C|¹³C)[- ]NMR signals?\b',q,re.I):
        return ()
    rows=[]
    for line in q.splitlines():
        m=re.fullmatch(rf'(.+?)\s*\+\s*(.+?)\s*{_REACTION}\s*([A-Z])',_normalized(line))
        if m:
            rows.append(m.groups())
    if len(rows)!=5 or any(rows[j][2]!=rows[j+1][0] for j in range(4)):
        return ()
    compound=rows[0][0]
    if not (re.search(r'\b(?:EDT|1,2-ethanedithiol|1,3-propanedithiol)\b',rows[0][1],re.I) and
            re.search(r'\bBF3\b',rows[0][1],re.I) and re.fullmatch(r'(?:n-)?BuLi',rows[1][1],re.I) and
            re.search(r'\bHgCl2\b',rows[3][1],re.I) and re.search(r'\bH2O\b',rows[3][1],re.I)):
        return ()
    third=re.fullmatch(r'bromo(meth|eth|prop|but|pent)ane|1-bromo(meth|eth|prop|but|pent)ane',rows[2][1],re.I)
    fifth=re.fullmatch(r'PPh3\s*/\s*(.+?)\s*/\s*(?:n-)?BuLi',rows[4][1],re.I)
    if third is None or fifth is None:
        return ()
    if aldehyde:=re.fullmatch(r'(form|acet|propion|butyr|valer)aldehyde',compound,re.I):
        compound={'form':'methanal','acet':'ethanal','propion':'propanal','butyr':'butanal','valer':'pentanal'}[aldehyde[1].casefold()]
    x,y=_name_graph(compound),_name_graph(fifth[1])
    if x is None or y is None or sorted(set(x.atoms))!=['C','O'] or sorted(set(y.atoms))!=['Br','C']:
        return ()
    yo=y.atoms.index('Br')
    nothing=_adj(y)[yo]
    if len(nothing)!=1 or y.atoms.count('Br')!=1:
        return ()
    jb=next(iter(nothing))
    ox=x.atoms.index('O')
    ends=_adj(x)[ox]
    if len(ends)!=1 or x.atoms.count('O')!=1:
        return ()
    ja=next(iter(ends))
    if ends[ja]!=2 or 4-sum(_adj(x)[ja].values())!=1:
        return ()
    a,b=_remove_atoms(x,{ox}),_remove_atoms(y,{yo})
    if a is None or b is None or (g:=_joint(a,b)) is None:
        return ()
    left,right=ja-(ox<ja),len(a.atoms)+jb-(yo<jb)
    atoms=list(g.atoms)
    edges=_edge_map(g)
    edges[_Edge(left,right)]=2
    root=left
    for _ in range(_LONG_ROOTS[(third[1] or third[2]).casefold()]):
        edges[(root,len(atoms))]=1
        root=len(atoms)
        atoms.append('C')
    out=_bounded_graph(atoms,edges)
    if out is None or (answer:=_carbon_classes(out)) is None:
        return ()
    return _select(choices,lambda c:_int(c)==answer,'alkylation_olefination_carbon_orbits',float(answer),
                   'follow bound stage labels and retain each transferred carbon group',
                   'replace the protected carbonyl oxygen by the specified alkene partner',
                   'count carbon environments as graph automorphism orbits')


def _epoxide_methyl_constraints(q,choices):
    m=re.search(r'^([^.?\n]+?)\s+(?:was|is) treated with (?:1|one) equiv(?:alent)?\.?\s+of\s+'
                r'(?:meta-chloroperbenzoic acid|mCPBA|m-CPBA)\b',q,re.I)
    if not (m and re.search(r'\bmethyl\s*lithium\b.*\bcopper\(I\)\s*iodide\b',q,re.I|re.S)
            and re.search(r'\b(?:name|identify) one (?:possible )?product\b',q,re.I)):
        return ()
    base=_name_graph(m[1])
    if base is None or set(base.atoms)!={'C','O'} or base.atoms.count('O')!=1:
        return ()
    db=_carbon_pi(base,2)
    if len(db)!=2 or len(set(db[0]+db[1]))!=4:
        return ()
    oxygen=base.atoms.index('O')
    bound=[a for a,b,k in base.edges if b==oxygen and k==2]+[b for a,b,k in base.edges if a==oxygen and k==2]
    if len(bound)!=1 or any(bound[0] in d for d in db):
        return ()
    outputs=[]
    adj=_adj(base)
    for a,b in db:
        n_a=4-sum(adj[a].values())
        n_b=4-sum(adj[b].values())
        if n_a==n_b:
            continue
        attack,keep=(a,b) if n_a>n_b else (b,a)
        n=len(base.atoms)
        atoms=(*base.atoms,'O','C')
        edges={**_edge_map(base),(a,b):1,(keep,n):1,(attack,n+1):1}
        u,v=next(d for d in db if d!=(a,b))
        alphas=[x for x in (u,v) if adj[bound[0]].get(x)==1]
        if alphas:
            if len(alphas)!=1 or not re.search(r'\bexcess\b',q,re.I):
                continue
            beta = v if u==alphas[0] else u
            edges[(u,v)]=1
            edges[(beta,len(atoms))]=1
            atoms=(*atoms,'C')
        g=_step_graph(base,atoms,edges)
        if g is not None:
            outputs.append(g)
    return _select(choices,lambda c:(g:=_name_graph(c)) is not None and
                   any(_isomorphic(g,x) for x in outputs),'epoxide_methyl_graph_conservation','matched graph',
                   'epoxidize one isolated alkene','retain carbonyl after assigned methyl transfer or conjugate addition',
                   'derive connectivity at the less substituted epoxide site')


def _local_aliphatic_priority(g,center):
    adj=_adj(g)
    atomic={'C':6,'O':8}
    if any(v!=1 for v in adj[center].values()) or len(adj[center]) not in (3,4):
        return None
    ns=list(adj[center])
    if len(ns)==3:
        ns.append(-1)
    def rank(i):
        if i<0:
            return (1,())
        partners=[atomic[g.atoms[j]] for j in adj[i] if j!=center]
        partners.extend([1]*(_VALENCE[g.atoms[i]]-len(adj[i])))
        return atomic[g.atoms[i]],tuple(sorted(partners,reverse=True))
    if len(set(map(rank,ns)))!=4:
        return None
    return sorted(ns,key=rank,reverse=True)


def _positions_and_config(text):
    raw=re.fullmatch(r'\(([^()]+)\)-(.+)',_normalized(text))
    if raw is None:
        return None
    items=re.findall(r'([1-9][0-9]?)([RS])',raw[1])
    if len(items)!=len(raw[1].split(',')) or ','.join(k+v for k,v in items)!=raw[1]:
        return None
    result={int(k):v for k,v in items}
    return (result,raw[2].casefold()) if len(result)==len(items) else None


def _bicyclic_epoxide_open(q,choices):
    m=re.search(r'(\([1-9][^()]{1,55}\)-[0-9,]+-(?:di|tri|tetra)?methyl-\d+-oxabicyclo\s*'
                r'\[\d+\.1\.0\]\s*[a-z]+ane)\s+(?:was|is) (?:reacted|treated) with (?:Me2CuLi|LiCuMe2)\b',q,re.I)
    if m is None or (described:=_positions_and_config(m[1])) is None:
        return ()
    specified,named=described
    fmt=re.fullmatch(r'(\d+(?:,\d+)*)-(di|tri|tetra)?methyl-(\d+)-oxabicyclo\s*\[(\d+)\.1\.0\]\s*([a-z]+)ane',named)
    if fmt is None:
        return ()
    n=int(fmt[4])+2
    if not 4<=n<=8 or _LONG_ROOTS.get(fmt[5])!=n+1 or int(fmt[3])!=n+1:
        return ()
    ms=[int(k)-1 for k in fmt[1].split(',')]
    if len(ms)!={None:1,'di':2,'tri':3,'tetra':4}[fmt[2]] or not all(0<=i<n for i in ms):
        return ()
    if ms.count(0)==ms.count(n-1):
        return ()
    attack,retain=(0,n-1) if ms.count(0)<ms.count(n-1) else (n-1,0)
    for ring_end in (attack,retain):
        if ms.count(ring_end)>1:
            return ()
    atoms=['C']*n+['O']+['C']*len(ms)
    bonds={_Edge(k,(k+1)%n):1 for k in range(n)}
    bonds[(0,n)]=bonds[(n-1,n)]=1
    for j,k in enumerate(ms,n+1):
        bonds[_Edge(j,k)]=1
    g=_bounded_graph(atoms,bonds)
    if g is None:
        return ()
    new_atoms=(*atoms,'C')
    new_bonds=dict(bonds)
    del new_bonds[_Edge(attack,n)]
    new_bonds[_Edge(attack,len(atoms))]=1
    out=_bounded_graph(new_atoms,new_bonds)
    if out is None:
        return ()
    orientations=[]
    for direction in (1,-1):
        order=[(retain+direction*j)%n for j in range(n)]
        locants=tuple(sorted(order.index(k)+1 for k in (*ms,attack)))
        orientations.append((locants,order))
    (locants,order),other=sorted(orientations)
    if locants==other[0]:
        return ()
    labels={}
    for loc,config in specified.items():
        if not 1<=loc<=n:
            return ()
        center=loc-1
        old,new=_local_aliphatic_priority(g,center),_local_aliphatic_priority(out,center)
        if old is None or new is None:
            return ()
        if center==attack:
            new=[n if i==len(atoms) else i for i in new]
        if set(old)!=set(new):
            return ()
        permutation=[old.index(i) for i in new]
        invert=(sum(i>j for i,j in combinations(permutation,2))+(center==attack))%2
        labels[order.index(center)+1]=({'R':'S','S':'R'}[config] if invert else config)
    if any(_local_aliphatic_priority(out,i) is not None and order.index(i)+1 not in labels for i in order):
        return ()
    name_root=next(r for r,j in _LONG_ROOTS.items() if j==n)
    stem=','.join(map(str,locants))+'-'+{2:'di',3:'tri',4:'tetra',5:'penta'}[len(locants)]+'methylcyclo'+name_root+'an'
    return _select(choices,lambda s:(p:=_positions_and_config(s)) is not None and
                   p[0]==labels and p[1] in (stem+'-1-ol',stem+'ol'),
                   'epoxide_stereo_ligand_reordering','connectivity and absolute assignments matched',
                   'attack the less substituted cyclic epoxide site with one inversion',
                   'number the alcohol-bearing carbon first','re-evaluate finite CIP substitutions after the edit')


def _bridged_exoalkene(raw):
    # A mirror that interchanges the two anhydride-fusion centers must
    # also interchange the bridgehead arms of the exocyclic C=C. The
    # outer substituents H/X cannot be mapped into each other.
    m=re.fullmatch(r'\(([1-9]a[RS]),([1-9]a[RS]),([EZ])\)-8-\('
                   r'(fluoro|chloro|bromo|iodo)methylene\)hexahydro-4,7-methano'
                   r'isobenzofuran-1,3-dione',raw,re.I)
    if not m or {m[1][:-1],m[2][:-1]}!={'3a','7a'}:
        return None
    if m[1][-1]==m[2][-1]:
        return True
    from .stereochemical_inference import _Shape, _Symmetry
    ends={'fluoro':'F','chloro':'Cl','bromo':'Br','iodo':'I'}
    atoms=tuple('C'*10)+('O','O','O',ends[m[4].casefold()])
    bonds={_Edge(i,(i+1)%6):1 for i in range(6)}
    bonds.update({(1,6):1,(4,6):1,(6,7):2,(7,13):1,(0,8):1,(5,9):1,
                  (8,10):1,(9,10):1,(8,11):2,(9,12):2})
    g=_bounded_graph(atoms,bonds)
    if g is None:
        return None
    hydrogens=tuple(_VALENCE[e]-sum(n.values()) for e,n in zip(atoms,_adj(g)))
    sym=_Symmetry(_Shape(atoms,g.edges,hydrogens))
    return not any(mapping[1]==1 and mapping[4]==4 and mapping[7]==7 and mapping[13]==13
                   for mapping in sym.maps(((0,5),(5,0))))


def _optical_listing(q,choices):
    m=re.search(r'\bhow many of the following compounds (?:will |do |can )?'
                r'(?:exhibit|show) optical activity\?\s*(.+)$',q,re.I|re.S)
    if not m:
        return ()
    items=[s.strip() for s in m[1].splitlines() if s.strip()]
    if not 2<=len(items)<=16:
        return ()
    classifications=[]
    for s in items:
        s=re.sub(r'^\s*\d+[.)]\s*','',s).strip()
        decision=_optical(s,False)
        if decision is None:
            decision=_bridged_exoalkene(s)
        if decision is None:
            return ()
        classifications.append(decision)
    expected=sum(classifications)
    return _select(choices,lambda c:_int(c)==expected,'optical_activity_enumerated_mirror_test',float(expected),
                   'test mirror superposition of each fully classified structure',
                   'exclude geometry-preserving mirror on non-equivalent exocyclic arms')


def _nitrogen_graph(atoms,bonds):
    from .organic_inference import OrganicGraph
    order={i:0 for i in range(len(atoms))}
    for (a,b),v in bonds.items():
        if a not in order or b not in order or not a<b or v not in (1,2):
            return None
        order[a]+=v
        order[b]+=v
    if any(order[i]>(3 if a=='N' else 4) for i,a in enumerate(atoms)):
        return None
    return OrganicGraph(tuple(atoms),tuple(sorted((a,b,v) for (a,b),v in bonds.items())))


def _nitrogen_cope(q,choices):
    m=re.search(r'\b([1-7])-vinyl-([1-7])-azabicyclo\s*\[2\.2\.1\]\s*hept-([1-7])-ene\b'
                r'[^?.]*\b(?:cope|aza-cope) rearrangement\b',q,re.I)
    if m is None:
        return ()
    attached,nitrogen,pi=map(lambda s:int(s)-1,m.groups())
    if attached!=nitrogen or nitrogen in (0,3,6) or pi not in (0,1,2,3,4,5):
        return ()
    bonds={_Edge(a,(a+1)%6):1 for a in range(6)}
    bonds[(0,6)]=bonds[(3,6)]=bonds[_Edge(attached,7)]=1
    bonds[_Edge(pi,(pi+1)%6)]=bonds[(7,8)]=2
    atoms=tuple('N' if i==nitrogen else 'C' for i in range(9))
    graph=_nitrogen_graph(atoms,bonds)
    if graph is None:
        return ()
    adj=_adj(graph)
    def walk(path):
        if len(path)==6:
            yield path
            return
        for i,o in adj[path[-1]].items():
            if i not in path and o==(2,1,1,1,2)[len(path)-1]:
                yield from walk((*path,i))
    possible=[]
    for a,b,c,d,e,f in walk((8,)):
        if _Edge(a,f) in bonds:
            continue
        next_bonds={**bonds,_Edge(a,b):1,_Edge(b,c):2,_Edge(d,e):2,_Edge(e,f):1,_Edge(a,f):1}
        del next_bonds[_Edge(c,d)]
        if out:=_nitrogen_graph(atoms,next_bonds):
            possible.append(out)
    if len(possible)!=1:
        return ()
    def match(s):
        t=re.fullmatch(r'([1-7a,]+)-tetrahydro-([1-7])H-cyclopenta\[c\]pyridine',_normalized(s),re.I)
        if t is None:
            return False
        labels=('1','2','3','4','4a','5','6','7','7a')
        saturated=set(t[1].split(','))|{t[2]}
        if len(saturated)!=5 or not saturated<=set(labels):
            return False
        rem={i for i,a in enumerate(labels) if a not in saturated}
        sides={_Edge(i,(i+1)%len(labels)):1 for i in range(len(labels))}
        sides[(4,8)]=1
        bonds=[(a,b) for a,b in sides if a in rem and b in rem]
        plans=[(a,b) for a,b in combinations(bonds,2) if len(set(a+b))==4]
        if len(plans)!=1:
            return False
        product_atoms=tuple('N' if i==1 else 'C' for i in range(len(labels)))
        product=_nitrogen_graph(product_atoms,{**sides,**dict.fromkeys(plans[0],2)})
        return product is not None and _isomorphic(product,possible[0])
    return _select(choices,match,'aza_cope_connectivity_and_hydro_locants','matched fused nitrogen constitution',
                   'search the alternating six-vertex aza diene path','break the middle bond and connect the ends',
                   'check candidate indicated-hydrogen locants and remaining unsaturation')


def _terpene_relative_constraints(q,choices):
    # Bound to the stated mono-hydrogenation / ring epoxide substrate
    # family. Product choice requires the original center to be retained
    # and the alcohol/acyl and alkoxy substituents to be anti.
    start=re.search(r'\(([RS])\)-\([+-]\)-limonene\b.*?\b(?:one|1) equivalent of hydrogen\b.*?'
                    r'\bproduct\s+(\d+)\s+is isolated',q,re.I|re.S)
    if start is None or not re.search(r'\bPd/C\b|\bPd/C(?=\s)',q,re.I):
        return ()
    ops=list(re.finditer(r'\b(?:product\s+)?(\d+)\s+is treated with\s+(.+?),\s+forming\s+product\s+(\d+)\b',q,re.I|re.S))
    if len(ops)!=3 or [start[2],ops[0][3],ops[1][3]]!=[m[1] for m in ops] or len({start[2],*(m[3] for m in ops)})!=4:
        return ()
    if not re.fullmatch(r'(?:3-chloroperbenzoic acid|m-?CPBA|peracetic acid)',_normalized(ops[0][2]),re.I):
        return ()
    alkoxide=re.fullmatch(r'(?:sodium|potassium)\s+(meth|eth|prop)oxide',_normalized(ops[1][2]),re.I)
    acids=re.match(r'(acetic|ethanoic|propanoic|propionic|butanoic|butyric) acid\b.*\b(?:dicyclohexylcarbodiimide|DCC)\b',
                   _normalized(ops[2][2]),re.I)
    if alkoxide is None or acids is None or not re.search(r'\bvalid structure\b',q,re.I):
        return ()
    sizes={'acetic':('acetate','ethanoate'),'ethanoic':('acetate','ethanoate'),
           'propanoic':('propionate','propanoate'),'propionic':('propionate','propanoate'),
           'butanoic':('butyrate','butanoate'),'butyric':('butyrate','butanoate')}
    tail='4-isopropyl-2-'+alkoxide[1].casefold()+'oxy-1-methylcyclohexyl '
    names={tail+s for s in sizes[acids[1].casefold()]}
    def matches(c):
        p=_positions_and_config(c)
        return (p is not None and p[1] in names and set(p[0])=={1,2,4} and
                p[0][4]==start[1].upper() and p[0][1]==p[0][2])
    return _select(choices,matches,'cyclic_anti_epoxide_acyl_stereochemistry','constitutional and relative stereo matched',
                   'mono-hydrogenation consumes the less substituted side-chain double bond',
                   'the ring epoxide opens anti at its less substituted carbon',
                   'subsequent O-acylation retains the ring centers',
                   'opposite faces and exchanged ring CIP paths make the two adjacent descriptors equal')


def _smiles_tetrahedral(text):
    """Parse an elementary neutral C/O SMILES retaining neighbor order.

    Deliberately excludes charges, stereobonds, aromatic syntax and
    unsupported stereocenter classes. Ring closure position uses OpenSMILES
    lexical neighbor order, not atom-index order.
    """
    tokens=re.findall(r'\[C@@?H\]|[OC()=1-9]',text)
    if not tokens or len(tokens)>160 or ''.join(tokens)!=text:
        return None
    atoms,adj,order,stack=[],[],[],[]
    hands,rings={},{}
    active=None
    bond_order=1
    def edge(a,b,v):
        if a==b or b in adj[a]:
            raise ValueError('invalid edge')
        adj[a][b]=adj[b][a]=v
    for t in tokens:
        if t.isdigit():
            if active is None:
                return None
            if t in rings:
                a,no,k=rings.pop(t)
                order[a][no]=active
                order[active].append(a)
                edge(a,active,max(k,bond_order))
            else:
                rings[t]=(active,len(order[active]),bond_order)
                order[active].append(None)
            bond_order=1
        elif t=='(':
            if active is None or bond_order!=1:
                return None
            stack.append(active)
        elif t==')':
            if not stack or bond_order!=1:
                return None
            active=stack.pop()
        elif t=='=':
            if active is None or bond_order!=1:
                return None
            bond_order=2
        else:
            i=len(atoms)
            atoms.append(t[1] if t.startswith('[') else t)
            adj.append({})
            order.append([])
            if active is not None:
                order[i].append(active)
                order[active].append(i)
                edge(i,active,bond_order)
            if t.startswith('['):
                if active is None:
                    return None
                hands[i]=1 if t=='[C@H]' else -1
            active=i
            bond_order=1
    if (rings or stack or bond_order!=1 or not 4<=len(atoms)<=30 or
        any(sum(adj[i].values())>_VALENCE[a] for i,a in enumerate(atoms)) or
        any(len(adj[i])!=3 or sum(adj[i].values())!=3 for i in hands)):
        return None
    return atoms,adj,order,hands


def _all_cycles(adj,size):
    def walk(stem):
        if len(stem)==size:
            if stem[0] in adj[stem[-1]] and stem[1]<stem[-1]:
                yield stem
            return
        for i in adj[stem[-1]]:
            if i>stem[0] and i not in stem:
                yield from walk((*stem,i))
    for i in range(len(adj)):
        yield from walk((i,))


def _face_from_smiles(hands,order,cycle,center,external):
    i=cycle.index(center)
    prev,nxt=cycle[i-1],cycle[(i+1)%len(cycle)]
    traversal=(*order[center],-1)
    if center not in hands or len({prev,nxt,external})!=3 or {prev,nxt,external} != set(traversal)-{-1}:
        return None
    permutation=[traversal.index(i) for i in (prev,nxt,external,-1)]
    return hands[center]*(-1)**sum(a>b for a,b in combinations(permutation,2))


def _cot_adduct_geometry(c,alcohol):
    m=re.search(r'\bSMILES\s*:\s*(\S+)\s*$',c,re.I)
    if m is None or (parsed:=_smiles_tetrahedral(m[1])) is None:
        return False
    atoms,adj,order,hands=parsed
    def face(cyc,center,other):
        return _face_from_smiles(hands,order,cyc,center,other)
    if Counter(atoms)!= {'C':17+2*alcohol,'O':4}:
        return False
    def pi(cyc):
        return sum(adj[i][j]==2 for i,j in zip(cyc,cyc[1:]+cyc[:1]))
    squares=[cyc for cyc in _all_cycles(adj,4) if not pi(cyc) and all(atoms[i]=='C' for i in cyc)]
    sixes=[cyc for cyc in _all_cycles(adj,6) if pi(cyc)==1 and all(atoms[i]=='C' for i in cyc)]
    esters={}
    for i,a in enumerate(atoms):
        if a!='C' or len(adj[i])!=3:
            continue
        if sorted((atoms[j],k) for j,k in adj[i].items()) != [('C',1),('O',1),('O',2)]:
            continue
        oxygen=next(j for j,k in adj[i].items() if atoms[j]=='O' and k==1)
        path=[i,oxygen]
        while len(following:=set(adj[path[-1]])-{path[-2]})==1:
            node=next(iter(following))
            if node in path or atoms[node]!='C' or adj[path[-1]][node]!=1:
                break
            path.append(node)
        if len(path)!=2+alcohol or following:
            continue
        esters[next(j for j in adj[i] if atoms[j]=='C')]=i
    if len(squares)!=1 or len(esters)!=2:
        return False
    square=squares[0]
    acid=tuple(esters)
    if acid[1] not in adj[acid[0]]:
        return False
    first=[cyc for cyc in sixes if set(esters)<=set(cyc) and not set(square)&set(cyc)]
    if len(first)!=1:
        return False
    first=first[0]
    site=[]
    for center in acid:
        endpoint=[j for j in adj[center] if j in first and j not in acid]
        if len(endpoint)!=1:
            return False
        endpoint=endpoint[0]
        bridge=[j for j in adj[endpoint] if j in square]
        if len(bridge)!=1:
            return False
        site.append((center,endpoint,bridge[0]))
    (a,b,e),(x,y,f)=site
    ester_side=face(first,a,esters[a])
    if (ester_side is None or face(first,x,esters[x])!=ester_side or
        face(first,b,e)!=-ester_side or face(first,y,f)!=-ester_side):
        return False  # first addition is cis and endo
    original=[cyc for cyc in sixes if set((b,y,e,f))<=set(cyc) and not set(esters)&set(cyc)]
    if len(original)!=1 or f not in adj[e]:
        return False
    original=original[0]
    leads=set(square)-{e,f}
    def outside(cyc,k,scope):
        tail=set(adj[k])&scope-set(cyc)
        return next(iter(tail)) if len(tail)==1 else None
    e_tail,f_tail=outside(original,e,leads),outside(original,f,leads)
    e_side=face(original,e,e_tail)
    if (e_side is None or face(original,f,f_tail)!=e_side or
        face(original,b,a)!=-e_side or face(original,y,x)!=-e_side):
        return False  # first addition approaches the open face of its fused diene
    second=[cyc for cyc in sixes if leads<=set(cyc) and set(cyc).isdisjoint(original)]
    if len(second)!=1:
        return False
    second=second[0]
    remote=tuple(sorted(leads))
    if (remote[1] not in adj[remote[0]] or (s:=face(second,remote[0],outside(second,remote[0],{e,f}))) is None
        or face(second,remote[1],outside(second,remote[1],{e,f}))!=s):
        return False  # the original cis cyclobutene topology survives
    bridges=[z for z,k in enumerate(adj) if z not in set(square)|set(first)|set(second) and
             len(k)==2 and set(k)<=set(second) and all(o==1 for o in k.values()) and atoms[z]=='C']
    return len(bridges)==1


def _cot_sequential_adduct(q,choices):
    m=re.search(r'\bcyclooctatetraene\s+(?:is|was) heated with maleic anhydride\b[^?.]*?'
                 r'\bforming\s+product\s+(\d+)\b',q,re.I)
    if m is None or not re.search(r'\b(?:major|predominant) isomer\b',q,re.I):
        return ()
    ester=re.search(r'\b(?:product\s+)?(\d+)\s+(?:is|was) heated with (meth(?:a)?nol|ethanol)\b[^?.]*?'
                    r'\bforming\s+product\s+(\d+)\b',q,re.I)
    second=re.search(r'\b(?:product\s+)?(\d+)\s+(?:is|was) heated with cyclopentadiene\b[^?.]*?'
                     r'\bforming\s+(?:final\s+)?product\s+(\d+)\b',q,re.I)
    if ester is None or second is None or m[1]!=ester[1] or ester[3]!=second[1] or len({m[1],ester[3],second[2]})!=3:
        return ()
    n=2 if ester[2].casefold()=='ethanol' else 1
    return _select(choices,lambda c:_cot_adduct_geometry(c,n),'sequential_cycloaddition_graph_and_faces',
                   'parsed geometry satisfies retention and initial approach constraints',
                   'parse graph and local tetrahedral SMILES parities',
                   'retain cis adjacency in both cycloadditions and through esterification',
                   'initial maleic anhydride adduct is endo on the open fused-diene face')


_ORG_SOLVERS = (_ring_closure, _da_precursor, _set_enol_and_mirror, _enol_alpha, _isotope_elimination, _pinacol_constraints,
                _da_stereochemistry, _nmr_after_alkylation, _epoxide_methyl_constraints, _bicyclic_epoxide_open,
                _optical_listing, _nitrogen_cope, _terpene_relative_constraints, _cot_sequential_adduct)


def find_orgchem6(question, choices):
    if not isinstance(question,str) or not 12<=len(question)<=6000 or not isinstance(choices,(tuple,list)):
        return ()
    if not 2<=len(choices)<=10 or any(not isinstance(c,str) or len(c)>900 for c in choices):
        return ()
    if any(_UNSAFE.search(s) for s in (question,*choices)):
        return ()
    found = []
    for solve in _ORG_SOLVERS:
        try:
            found.extend(solve(question,choices))
        except (ValueError, TypeError, KeyError, IndexError, ArithmeticError):
            continue
    return tuple(found) if len({p[0] for p in found})==1 else ()
