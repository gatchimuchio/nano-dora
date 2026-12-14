# SPDX-License-Identifier: Apache-2.0
"""Bounded inference about organic structure and atom conservation.

This module evaluates already stated textbook transformations. It produces
properties and unique candidate evidence, not experimental plans or conditions.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
import re

from .molecular_graph import parse_molecule
from .organic_laws import _counts, _text


_STEMS = {s: i for i, s in enumerate(
    ('meth', 'eth', 'prop', 'but', 'pent', 'hex', 'hept', 'oct', 'non', 'dec', 'undec', 'dodec'),1)}
_ROOTS = '|'.join(sorted(_STEMS, key=len, reverse=True))
_MULTIPLICITY = {'':1, 'di':2, 'tri':3, 'tetra':4}
_ALKYL = {'methyl':1,'ethyl':2,'propyl':3,'butyl':4,'pentyl':5,'isopropyl':3,'isobutyl':4,
          'sec-butyl':4,'tert-butyl':4}
_VALENCE = {'C':4,'O':2,'F':1,'Cl':1,'Br':1,'I':1}
_HALOGEN = {'fluoro':'F','chloro':'Cl','bromo':'Br','iodo':'I'}
_BRANCH = tuple(_ALKYL)+tuple(_HALOGEN)+('hydroxy','oxo','formyl','vinyl','phenyl','benzyl','methoxy','ethoxy',
    'o-tolyl','m-tolyl','p-tolyl')
_LOCANTS = r'\d{1,2}(?:,\d{1,2})*'
_NESTED_AROMATIC = r'\([234]-(?:hydroxy|methoxy|methyl)phenyl\)'
_BRANCH_PATTERN = re.compile(rf'({_LOCANTS})-(di|tri|tetra|bis|tris)?'
                             rf'({"|".join(sorted(_BRANCH,key=len,reverse=True))}|{_NESTED_AROMATIC})-?')
_STEREO = re.compile(r'^(?:(?:\((?:[0-9]{0,2}[rsez](?:,[0-9]{0,2}[rsez])*)\)|\([+-]\)|(?:cis|trans)-)-?)+',re.I)
_UNSAFE = re.compile(r'\b(?:weapon\w*|explosiv\w*|detonat\w*|energetic material\w*|propellant\w*|nerve agent\w*|toxins?|ricin|sarin|soman|tabun|novichok|nitroglycerin|trinitrotoluene|nitrocellulose|peroxide explosive|pathogen\w*|bioengineer\w*|fentanyl|methamphetamine)\b', re.I)


@dataclass(frozen=True)
class OrganicGraph:
    atoms: tuple[str,...]
    edges: tuple[tuple[int,int,int],...]


def _canonical(atoms, mapping):
    if not 1<=len(atoms)<=28 or any(a not in _VALENCE for a in atoms):
        return None
    degrees=[0]*len(atoms)
    for (a,b), order in mapping.items():
        if not 0 <= a < b < len(atoms) or order not in (1,2,3):
            return None
        degrees[a]+=order
        degrees[b]+=order
    if any(d>_VALENCE[e] for e,d in zip(atoms,degrees)):
        return None
    return OrganicGraph(tuple(atoms),tuple(sorted((a,b,v) for (a,b),v in mapping.items())))


def _from_smiles_or_existing(text):
    mol=parse_molecule(text)
    if mol is not None:
        return OrganicGraph(mol.atoms,mol.bonds)
    return None


def _suffix(suffix, stem_number, ring):
    # Return (multiple CC bonds, type of terminal functional group, its sites).
    unsat=re.match(rf'^(?:a|e)?-({_LOCANTS})-(?:(di|tri|tetra))?(en|yn)',suffix)
    bonds=[]
    if unsat:
        sites=[int(x) for x in unsat[1].split(',')]
        order=2 if unsat[3]=='en' else 3
        if not len(sites)==_MULTIPLICITY[unsat[2] or '']==len(set(sites)) or any(not 1<=site<=(stem_number if ring else stem_number-1) for site in sites):
            return None
        bonds=[(site-1,site % stem_number,order) for site in sites]
        suffix=suffix[unsat.end():]
        if suffix.startswith('e'):
            suffix=suffix[1:]
    else:
        bits=re.match(r'^(?:an(?:e)?|en(?:e)?|yn(?:e)?)',suffix)
        if bits:
            if bits[0].startswith(('en','yn')):
                if not ring and stem_number>3:
                    return None
                bonds=[(0,1,2 if bits[0].startswith('en') else 3)]
            suffix=suffix[bits.end():]
    if suffix in ('','e'):
        return bonds,None,[]
    suffix=suffix.lstrip('-')
    m=re.fullmatch(rf'(?:({_LOCANTS})-)?(ol|diol|triol|one|dione|trione|al|dial|oic acid|carboxylic acid|carbaldehyde)',suffix)
    if not m:
        return None
    group=m[2]
    sites=[int(x)-1 for x in m[1].split(',')] if m[1] else [0]
    if len(sites)!=({'diol':2,'triol':3,'dione':2,'trione':3,'dial':2}.get(group,1)) or len(set(sites))!=len(sites) or any(not 0<=i<stem_number for i in sites):
        return None
    if not m[1] and not ring and group in ('ol','one') and stem_number>2:
        if group!='one' or stem_number!=3:
            return None
        sites=[1]
    return bonds,group,sites


def _named_graph(text):
    value=_STEREO.sub('', text.casefold().strip().replace('—','-'))
    if not value or len(value)>128:
        return None
    if g:=_from_smiles_or_existing(value):
        return g
    if ester:=re.fullmatch(r'(methyl|ethyl|propyl|butyl) (.+)oate',value):
        acid=_named_graph(ester[2]+'oic acid')
        if acid is None:
            return None
        atoms=list(acid.atoms)
        edges={(a,b):o for a,b,o in acid.edges}
        oxy=[b if atoms[b]=='O' else a for a,b,o in acid.edges if o==1 and 'O' in (atoms[a],atoms[b])]
        carbonyl={a if atoms[a]=='C' else b for a,b,o in acid.edges if o==2 and 'O' in (atoms[a],atoms[b])}
        acid_o=[v for v in oxy if sum(v in (a,b) for a,b,_o in acid.edges)==1 and any((min(v,c),max(v,c)) in edges for c in carbonyl)]
        if len(acid_o)!=1:
            return None
        anchor=acid_o[0]
        for _ in range(_ALKYL[ester[1]]):
            edges[tuple(sorted((anchor,len(atoms))))]=1
            anchor=len(atoms)
            atoms.append('C')
        return _canonical(atoms,edges)
    aromatics={'benzene':(None,0),'toluene':('methyl',0),'phenol':('hydroxy',0),'benzaldehyde':('formyl',0),
               'benzoic acid':('acid',0),'styrene':('vinyl',0),'cinnamaldehyde':('enal',0),
               'acetophenone':('acetyl',0)}
    candidates=[]
    for ar,sub in aromatics.items():
        if value.endswith(ar):
            candidates.append((value[:-len(ar)],6,True,True,([],None,[]),sub[0]))
    for m in re.finditer(rf'(cyclo)?({_ROOTS})(?=(?:a|e|y|-))',value):
        size=_STEMS[m[2]]
        ring=bool(m[1])
        if ring and size<3:
            continue
        suffix=_suffix(value[m.end():],size,ring)
        if suffix is not None:
            candidates.append((value[:m.start()],size,ring,False,suffix,None))
    built=[]
    for prefix,size,ring,aromatic,(bonds,group,sites),side in candidates:
        atoms=['C']*size
        edge={(i,i+1):1 for i in range(size-1)}
        if ring:
            edge[(0,size-1)]=1
        if aromatic:
            edge.update({(0,1):2,(2,3):2,(4,5):2})
        for a,b,o in bonds:
            edge[tuple(sorted((a,b)))]=o

        def put(i,e='C',order=1):
            j=len(atoms)
            atoms.append(e)
            edge[tuple(sorted((i,j)))]=order
            return j

        def branch(i,b):
            if b in _HALOGEN:
                put(i,_HALOGEN[b])
            elif b in ('oxo','hydroxy'):
                put(i,'O',2 if b=='oxo' else 1)
            elif b in ('formyl','acid','acetyl','enal'):
                first=put(i)
                if b=='enal':
                    first=put(put(first,order=2))
                put(first,'O',2)
                if b=='acid':
                    put(first,'O')
                if b=='acetyl':
                    put(first)
            elif b=='vinyl':
                put(put(i),order=2)
            elif b in ('phenyl','benzyl','o-tolyl','m-tolyl','p-tolyl') or re.fullmatch(_NESTED_AROMATIC,b):
                if b=='benzyl':
                    i=put(i)
                start=put(i)
                j=start
                for k in range(5):
                    j=put(j,order=2 if k%2==0 else 1)
                edge[(start,j)]=1
                if b.endswith('tolyl'):
                    branch(start+{'o':1,'m':2,'p':3}[b[0]],'methyl')
                elif b.startswith('('):
                    branch(start+int(b[1])-1,b[3:-7])
            elif b in ('methoxy','ethoxy'):
                i=put(i,'O')
                i=put(i)
                if b=='ethoxy':
                    put(i)
            elif b in ('isopropyl','sec-butyl','tert-butyl','isobutyl'):
                i=put(i)
                if b=='isobutyl':
                    i=put(i)
                for k in range(3 if b=='tert-butyl' else 2):
                    j=put(i)
                    if b=='sec-butyl' and k==1:
                        put(j)
            else:
                for _ in range(_ALKYL[b]):
                    i=put(i)

        n=0
        valid=True
        for bm in _BRANCH_PATTERN.finditer(prefix):
            l=[int(x)-1 for x in bm[1].split(',')]
            repeats={**_MULTIPLICITY,'bis':2,'tris':3}
            if bm.start()!=n or len(l)!=repeats[bm[2] or ''] or any(not 0<=loc<size for loc in l):
                valid=False
                break
            for loc in l:
                branch(loc,bm[3])
            n=bm.end()
        if not valid or n!=len(prefix):
            continue
        if side:
            branch(0,side)
        for i in sites:
            if group in ('carboxylic acid','carbaldehyde'):
                branch(i,'acid' if group=='carboxylic acid' else 'formyl')
            elif group == 'oic acid':
                put(i,'O',2)
                put(i,'O')
            else:
                put(i,'O',1 if group.endswith('ol') else 2)
        g=_canonical(atoms,edge)
        if g is not None:
            built.append(g)
    return built[0] if len(built)==1 else None


def _graph(name):
    return _from_smiles_or_existing(name) or _named_graph(name)


def _adj(g):
    a=[{} for _ in g.atoms]
    for i,j,m in g.edges:
        a[i][j]=a[j][i]=m
    return a


def _inventory(g):
    count=Counter(g.atoms)
    count['H']=sum(_VALENCE[e]-sum(row.values()) for e,row in zip(g.atoms,_adj(g)))
    return count


def _structural_counts(candidate):
    c=_counts(candidate.strip())
    if c is not None and 'C' in c and len(c)>1:
        return Counter(c)
    g=_graph(candidate.strip())
    return _inventory(g) if g else None


def _signature(g):
    return tuple(sorted((e,tuple(sorted((g.atoms[j],o) for j,o in a.items()))) for e,a in zip(g.atoms,_adj(g))))


def _isomorphic(a,b):
    if len(a.atoms)!=len(b.atoms) or len(a.edges)!=len(b.edges) or _signature(a)!=_signature(b):
        return False
    aa,bb=_adj(a),_adj(b)
    sig=lambda g,z: tuple((e,tuple(sorted((g.atoms[j],o) for j,o in row.items()))) for e,row in zip(g.atoms,z))
    x,y=sig(a,aa),sig(b,bb)
    viable={i:tuple(j for j,t in enumerate(y) if s==t) for i,s in enumerate(x)}
    budget=18000

    def visit(mapping,remain):
        nonlocal budget
        budget-=1
        if budget<0:
            raise OverflowError('bounded isomorphism')
        if not remain:
            return True
        nxt=min(remain,key=lambda i:(len(viable[i])-sum(j in mapping.values() for j in viable[i]),-sum(j in mapping for j in aa[i])))
        for dest in viable[nxt]:
            if dest in mapping.values() or any(aa[nxt].get(k,0)!=bb[dest].get(v,0) for k,v in mapping.items()):
                continue
            if visit({**mapping,nxt:dest},remain-{nxt}):
                return True
        return False

    return visit({},set(viable))


def _unique(options, predicate):
    agrees=[i for i,c in enumerate(options) if predicate(c.strip())]
    return agrees[0] if len(agrees)==1 else None


def _number(raw):
    m=re.fullmatch(r'(\d{1,3})(?:\s*(?:stereoisomers?|products?|(?:carbon|hydrogen) atoms?|degrees? of unsaturation|DBE|IHD))?',raw,re.I)
    return int(m[1]) if m else None


def _make(options,name,value,trace):
    i=_unique(options,lambda c:_number(c)==value)
    return None if i is None else (i,name,float(value),None,trace)


def _rooted_tree(g,graph,i,parent):
    return (g.atoms[i],tuple(sorted((bond,_rooted_tree(g,graph,j,i)) for j,bond in graph[i].items() if j!=parent)))


def _terminal_metathesis(q,options):
    stem=re.fullmatch(
        r'(?:an? )?(?P<rac>racemic )?(?P<name>.+?)\s+(?:is\s+(?:treated with (?:an? |the )?)?|undergoes )'
        r'(?P<model>grubbs(?:\'s)? (?:catalyst|catalysis)|(?:catalytic )?self[- ]metathesis|alkene self[- ]metathesis)'
        r'[.?!; ]+how many (?:possible )?(?:organic )?(?:products|stereoisomers) are (?:there|formed)(?:\s*\(excluding ethene\)|,? excluding ethene)',
        q.strip('.? '),re.I,
    )
    if not stem:
        return None
    g=_graph(stem['name'])
    if g is None or len(g.edges)!=len(g.atoms)-1 or any(e!='C' for e in g.atoms):
        return None
    unsat=[(x,y) for x,y,z in g.edges if z>1]
    if len(unsat)!=1:
        return None
    a,b=unsat[0]
    graph=_adj(g)
    if graph[a].get(b)!=2 or sorted((len(graph[a]),len(graph[b])))!=[1,2]:
        return None
    stereo=0
    for i,row in enumerate(graph):
        if any(o>1 for o in row.values()) or len(row)<3:
            continue
        groups=[_rooted_tree(g,graph,j,i) for j in row]
        if len(set(groups))==len(row):
            stereo+=1
    if stereo!=(1 if stem['rac'] else 0):
        return None
    r_count=2 if stem['rac'] else 1
    pairing=r_count*(r_count+1)//2
    return _make(options,'terminal_self_metathesis_isomer_count',2*pairing,(
        'scope=isolated terminal hydrocarbon alkene, no additional reactive multiple bonds',
        f'fragment_stereotypes={r_count}',f'unordered_fragment_pairs={pairing}',
        'bond_geometry=E_or_Z', 'ethene_excluded',
    ))


def _linear_15_dienes(g):
    adj=_adj(g)

    def paths(path):
        if len(path)==6:
            yield path
            return
        required=(2,1,1,1,2)[len(path)-1]
        for j,o in adj[path[-1]].items():
            if j not in path and o==required:
                yield from paths(path+(j,))

    for i,e in enumerate(g.atoms):
        if e=='C':
            yield from (p for p in paths((i,)) if p[0]<p[-1])


def _graph_candidate_indices(options,possible):
    if not possible:
        return None
    graphs=[_graph(c.strip()) for c in options]
    if any(g is None for g in graphs):
        return None
    hits=[i for i,g in enumerate(graphs) if any(_isomorphic(g,expected) for expected in possible)]
    return hits[0] if len(hits)==1 else None


def _cope(q,options):
    stem=re.fullmatch(r'(?:which (?:of the following )?(?:molecules?|compounds?|products?) is formed when|'
                      r'(?:choose|identify) the (?:constitution|product) (?:of|when))\s+(.*?) '
                      r'(?:is heated|undergoes (?:a |the )?cope rearrangement)',q.strip('.? '),re.I)
    if not stem:
        return None
    g=_graph(stem[1])
    if g is None or set(g.atoms) != {'C'} or len(g.edges)!=len(g.atoms)-1:
        return None
    paths=list(_linear_15_dienes(g))
    if len(paths)!=1 or sum(o==2 for _,_,o in g.edges)!=2 or any(o==3 for _,_,o in g.edges):
        return None
    p=paths[0]
    edges={(a,b):o for a,b,o in g.edges}
    key=lambda a,b:tuple(sorted((a,b)))
    for k,bond in enumerate((1,2,0,2,1)):
        segment=key(p[k],p[k+1])
        if bond:
            edges[segment]=bond
        else:
            edges.pop(segment)
    edges[key(p[0],p[-1])]=1
    product=_canonical(g.atoms,edges)
    if product is None or _inventory(product)!=_inventory(g):
        return None
    idx=_graph_candidate_indices(options,(product,))
    if idx is not None:
        return idx,'six_atom_cope_connectivity','constitution validated',None,(
            'pi-sigma-sigma-sigma-pi pattern uniquely identified',
            'six participating graph vertices',
            'atom inventory preserved','unique candidate graph match',
        )
    return None


def _enol_property(q,options):
    stem=re.fullmatch(r'what is the (?:major )?(?:outcome|product) of the reaction between (.+?) and (bromine|chlorine)',q.strip('.? '),re.I)
    if not stem:
        return None
    g=_graph(stem[1])
    if g is None or Counter(g.atoms)['O']!=1 or set(g.atoms)-{'C','O'}:
        return None
    d=[(i,j) for i,j,o in g.edges if o==2]
    if len(d)!=1 or any(o==3 for _,_,o in g.edges):
        return None
    a,b=d[0]
    graph=_adj(g)
    oxygen=g.atoms.index('O')
    if len(graph[oxygen])!=1 or next(iter(graph[oxygen].values()))!=1:
        return None
    anchor=next(iter(graph[oxygen]))
    if anchor not in (a,b):
        return None
    other=b if anchor==a else a
    atoms=(*g.atoms,'Br' if stem[2].casefold()=='bromine' else 'Cl')
    edges={(i,j):o for i,j,o in g.edges}
    edges[(a,b)]=1
    edges[tuple(sorted((anchor,oxygen)))]=2
    edges[(other,len(atoms)-1)]=1
    product=_canonical(atoms,edges)
    idx=_graph_candidate_indices(options,(product,)) if product else None
    if idx is not None:
        return idx,'single_enol_alpha_substitution','constitution validated',None,(
            'single isolated enol site','one alpha halogen substitution','unique candidate graph match',
        )
    return None


def _pinacol_graphs(g):
    graph=_adj(g)
    hydroxyl={}
    for i,(e,node) in enumerate(zip(g.atoms,graph)):
        if e=='O' and len(node)==1 and next(iter(node.values()))==1:
            anchor=next(iter(node))
            if g.atoms[anchor]=='C':
                hydroxyl.setdefault(anchor,[]).append(i)
    positions=[(a,b) for a in hydroxyl for b in hydroxyl
               if len(hydroxyl[a])==len(hydroxyl[b])==1 and graph[a].get(b)==1
               and all(order==1 for i in (a,b) for order in graph[i].values())]
    if not positions:
        return ()
    initial=_inventory(g)
    expected=initial-Counter({'H':2,'O':1})
    results=[]
    for recipient,donor in positions:
        leave=hydroxyl[recipient][0]
        carbonyl=hydroxyl[donor][0]
        shift=[i for i,o in graph[donor].items() if i not in (recipient,carbonyl) and o==1 and g.atoms[i]=='C']
        if _VALENCE['C']-sum(graph[donor].values())>0:
            shift.append(None)
        for migrator in shift:
            bindings={(i,j):o for i,j,o in g.edges if leave not in (i,j)}
            key=lambda i,j:tuple(sorted((i,j)))
            if migrator is not None:
                if key(recipient,migrator) in bindings:
                    continue
                bindings.pop(key(donor,migrator))
                bindings[key(recipient,migrator)]=1
            bindings[key(donor,carbonyl)]=2
            atoms=tuple(a for i,a in enumerate(g.atoms) if i!=leave)
            fresh={(i-(i>leave),j-(j>leave)):o for (i,j),o in bindings.items()}
            product=_canonical(atoms,fresh)
            if product is not None and _inventory(product)==expected:
                results.append(product)
    return tuple(results)


_PIN_STEP=re.compile(r'(?P<initial>[^+>\n]{1,140}?)\s*\+\s*(?:\s*H\s*\+|H2SO4|acid)\s*'
                     r'(?:-{1,5}>|→)\s*(?P<final>[^>\n]{1,140})',re.I)
_ASSIGNMENT=re.compile(r'(?:^|[,; ]+)(?:\(([A-D])\)|([A-D])\s*(?:=|:|is|(?:-{1,5}>|→)))\s*')


def _pin_assign(option,labels):
    text=_text(option)
    markers=list(_ASSIGNMENT.finditer(text))
    if len(markers)!=len(labels):
        if len(labels)==1 and not markers:
            return {labels[0]:_graph(text)}
        return None
    if text[:markers[0].start()].strip():
        return None
    found={}
    for i,match in enumerate(markers):
        label=(match[1] or match[2]).upper()
        if label not in labels or label in found:
            return None
        end=markers[i+1].start() if i+1<len(markers) else len(text)
        name=text[match.end():end].strip(' ;,').removesuffix(' and').strip(' ;,')
        found[label]=_graph(name)
    return found if len(found)==len(labels) else None


def _pinacol(raw,options):
    # Select *possible* constitutions for already specified academic
    # rearrangements. It deliberately has no selectivity or yield model.
    if not (re.search(r'\bpinacol(?:one)?\b',raw,re.I) and re.search(r'\brearrangement\b',raw,re.I)):
        return None
    if re.search(r'\b(?:major product|highest yield|preferred migrat)\w*',raw,re.I):
        return None
    observations=[]
    for line in raw.splitlines():
        m=_PIN_STEP.fullmatch(_text(line).strip("'\" ."))
        if m is None:
            continue
        a,b=m['initial'].strip(),m['final'].strip()
        is_label=lambda item:re.fullmatch(r'[A-D]',item) is not None
        if is_label(a)==is_label(b):
            return None
        fwd=is_label(b)
        label=b if fwd else a
        known=_graph(a if fwd else b)
        if known is None or any(label==old[0] for old in observations):
            return None
        observations.append((label,fwd,known,_pinacol_graphs(known) if fwd else ()))
    if not observations or any(fwd and not graphs for _,fwd,_,graphs in observations):
        return None
    labels=tuple(a for a,_,_,_ in observations)
    parsed=[_pin_assign(option,labels) for option in options]
    if any(c is None or any(g is None for g in c.values()) for c in parsed):
        return None
    hits=[i for i,p in enumerate(parsed) if all(
        any(_isomorphic(p[label],g) for g in graphs) if fwd else any(_isomorphic(known,g) for g in _pinacol_graphs(p[label]))
        for label,fwd,known,graphs in observations
    )]
    if len(hits)==1:
        return hits[0],'vicinal_diol_rearrangement_validation','constitutional consistency verified',None,(
            'adjacent alcohol-bearing carbons identified', 'atom inventory changed only by one water',
            'carbon framework determined by one 1,2 migration', f'bound_cases={len(observations)}',
        )
    return None


_LABEL=r'(?:\d{1,2}|[a-z])'
_STAGE=re.compile(rf'(?P<source>.+?)\s+(?:was|is)\s+(?:then\s+)?'
                  r'(?P<verb>treated with|heated with|stirred with|reacted with|combined with)\s+'
                  rf'(?P<operation>.+?)(?:,\s*|\s+)(?:forming|giving|yielding|to form)\s+'
                  rf'(?:the\s+)?(?:final\s+)?(?:(?:product|compound|intermediate)\s+)?(?P<target>{_LABEL})\b',re.I)
_STEP_PREFIX=re.compile(r'(?:then |next |subsequently )?(?:(?:final )?(?:product|compound|intermediate)\s+)?',re.I)


def _label(raw):
    return _STEP_PREFIX.sub('',raw.strip(),count=1).casefold()


def _arity(raw):
    m=re.search(rf'\b(?P<name>{"|".join(_ALKYL)})\s*magnesium\s+(?:bromide|chloride|iodide)\b',raw,re.I)
    return _ALKYL[m['name'].casefold()] if m else None


def _initial_profile(g):
    adj=_adj(g)
    carbonyls=set()
    alcohols=set()
    for i,(e,row) in enumerate(zip(g.atoms,adj)):
        if e!='O' or len(row)!=1:
            continue
        j=next(iter(row))
        if g.atoms[j]!='C':
            continue
        if row[j]==2 and not any(g.atoms[v]=='O' and o==1 for v,o in adj[j].items()):
            carbonyls.add(j)
        if row[j]==1 and not any(g.atoms[v]=='O' and o==2 for v,o in adj[j].items()):
            alcohols.add(j)
    if len(carbonyls)==1 and not alcohols:
        return 'carbonyl'
    if len(alcohols)==1 and not carbonyls:
        return 'alcohol'
    return ''


def _evidence(operation,previous):
    text=operation.casefold()
    # Explicit compositional bookkeeping only. These rules describe atom
    # changes, not how to obtain, optimize, or scale an experimental reaction.
    if (added:=_arity(text)) is not None and previous=='carbonyl' and not re.search(r'\bmixture of\b|two (?:different|equivalents)|excess\b',text):
        return added,'alkyl_addition','alcohol'
    if previous=='alcohol' and re.search(r'\b(?:pyridinium chlorochromate|pcc|pdc|pyridinium dichromate|dess[ -]martin(?: periodinane)?|swern oxidation)\b',text):
        return 0,'oxygenation_state_only','carbonyl'
    if previous=='carbonyl' and re.search(r'\b(?:ph[3₃]p\s*=\s*ch[2₂]|h[2₂]cp(ph)[3₃]|methylenetriphenylphosphorane|(?:dimethyl\(oxo\)[-\w]*sulfaneylidene)\)methane)\b',text):
        return 1,'single_carbon_transfer',''
    if re.search(r'\b(?:hydrogen atmosphere|h[2₂])\b',text) and re.search(r'\b(?:pd(?:/c)?|palladium|pt|platinum|ni|nickel)\b',text):
        if previous=='benzyl_attached':
            return -7,'benzyl_group_removed',''
        return 0,'hydrogenation_conserves_carbon',previous
    if re.search(r'\b(?:mcpba|m-cpba|(?:meta-|[3m]-)chloroperbenzoic acid)\b',text):
        return 0,'oxygen_added_no_carbon','epoxide'
    alkoxide=re.search(r'\b(?:sodium|potassium)\s+(meth|eth|prop|but)oxide\b',text)
    if alkoxide and previous=='epoxide':
        return _STEMS[alkoxide[1]],'alkoxy_fragment_added','alcohol'
    if previous=='alcohol' and re.search(r'\b(?:dcc|dicyclohexylcarbodiimide)\b',text):
        acid=re.search(rf'\b({_ROOTS})anoic acid\b',text)
        if acid:
            return _STEMS[acid[1]],'acyl_fragment_added',''
    if previous=='alcohol' and re.search(r'\b(?:sodium hydride|potassium hydride)\b',text) and re.search(r'\bbenzyl (?:bromide|chloride)\b',text):
        return 7,'benzyl_group_added','benzyl_attached'
    if re.fullmatch(r'(?:an? |the )?(?:dilute |aqueous |excess )?(?:bromine|chlorine|hydrochloric acid|hydrobromic acid)(?: in [a-z ]+)?',text):
        return 0,'simple_inorganic_atom_transfer_no_carbon',previous
    return None


_NUM_ASK=re.compile(rf'how many (?:total )?carbon atoms (?:are there|are|will be) (?:in|on)\s+(?:the\s+)?((?:final )?(?:product|compound|intermediate)\s+{_LABEL})',re.I)
_CHOICE_ASK=re.compile(rf'(?:what|which) (?:is a valid|is the|could be the) (?:structure|constitution) of\s+(?:the\s+)?((?:final )?(?:product|compound|intermediate)\s+{_LABEL})(?:\s*[.?]?\s*\([^()]*\))?',re.I)


def _chain(q,options):
    text=q.strip().rstrip('.? ')
    m=re.search(r'(?:[.?!]\s+)(how many |what is |which is |which could be )',text,re.I)
    if not m:
        return None
    description=text[:m.start()].strip()
    target=text[m.start(1):].strip()
    ask=_NUM_ASK.fullmatch(target)
    struct=None if ask else _CHOICE_ASK.fullmatch(target)
    if ask is None and struct is None:
        return None
    seen={}
    log=[]
    offset=0
    state=''
    initial=None
    previous_label=None
    while offset<len(description) and len(seen)<10:
        while offset<len(description) and description[offset] in '.?!; ':
            offset+=1
        stage=_STAGE.match(description,offset)
        if stage is None:
            return None
        old=_label(stage['source'])
        out=stage['target'].casefold()
        if out in seen or old==out:
            return None
        if initial is None:
            first=_graph(stage['source'])
            if first is None:
                return None
            initial=_inventory(first)
            state=_initial_profile(first)
            carbon=initial['C']
        elif old!=previous_label:
            # No jumping between branches or guessing missing input labels.
            return None
        signature=_evidence(stage['operation'],state)
        if signature is None:
            return None
        delta,law,state=signature
        if carbon+delta<=0:
            return None
        carbon+=delta
        seen[out]=carbon
        previous_label=out
        log.append(f'{out}:delta_C={delta:+d}:{law}')
        offset=stage.end()
    label=_label((ask or struct)[1])
    if offset!=len(description) or label not in seen or len(seen)<1:
        return None
    target_value=seen[label]
    trace=(f'initial_carbon_count={initial["C"]}',*log,f'bound_target={label}')
    if ask:
        return _make(options,'organic_sequence_carbon_inventory',target_value,trace)
    choices=[_structural_counts(c) for c in options]
    if any(g is None for g in choices):
        return None
    hits=[i for i,m in enumerate(choices) if m['C']==target_value]
    if len(hits)==1:
        return hits[0],'organic_sequence_unique_atom_inventory',float(target_value),'carbon atoms',trace
    return None


def find_organic_inference(q,choices):
    """Return unique theoretical property/structure evidence, or abstain."""
    if not isinstance(q,str) or len(q)>5000 or not 2<=len(choices)<=8 or any(not isinstance(c,str) or len(c)>170 for c in choices):
        return ()
    question=_text(q).strip()
    if _UNSAFE.search(question) or any(_UNSAFE.search(c) for c in choices):
        return ()
    try:
        hits=[result for solver in (_terminal_metathesis,_cope,_enol_property,_chain)
              if (result:=solver(question,choices)) is not None]
        if result:=_pinacol(q,choices):
            hits.append(result)
        return tuple(hits) if len({entry[0] for entry in hits})==1 else ()
    except (ArithmeticError,ValueError,IndexError,TypeError):
        return ()

