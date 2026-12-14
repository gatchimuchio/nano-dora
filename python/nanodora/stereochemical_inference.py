# SPDX-License-Identifier: Apache-2.0
"""Graph-based elementary stereochemistry and structural question solver.

Only explicit small structures and declared analytical comparisons are
interpreted. No conditions or material preparation instructions are generated.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import re
import unicodedata

from .molecular_graph import parse_molecule


_STEMS = {name: i for i, name in enumerate((
    'meth', 'eth', 'prop', 'but', 'pent', 'hex', 'hept', 'oct', 'non', 'dec',
    'undec', 'dodec', 'tridec', 'tetradec', 'pentadec', 'hexadec',
), 1)}
_STEM_RX = '|'.join(sorted(_STEMS, key=len, reverse=True))
_MULTIPLICITY = {'': 1, 'mono': 1, 'di': 2, 'tri': 3, 'tetra': 4, 'penta': 5, 'hexa': 6}
_MULTI_RX = 'mono|di|tri|tetra|penta|hexa'
_HALOGENS = {'fluoro':'F', 'chloro':'Cl', 'bromo':'Br', 'iodo':'I'}
_GROUPS = tuple(_HALOGENS) + ('hydroxy', 'oxo', 'nitro', 'methoxycarbonyl', 'ethoxycarbonyl',
                             'carboxy', 'phenyl', 'isopropyl', 'tert-butyl', 'methoxy', 'ethoxy',
                             'propoxy', 'butoxy', 'methyl', 'ethyl', 'propyl', 'butyl',
                             'pentyl', 'hexyl', 'cyclopropyl', 'cyclobutyl', 'cyclopentyl', 'cyclohexyl')
_GROUP_RX = '|'.join(sorted(_GROUPS, key=len, reverse=True))
_PREFIX = re.compile(rf'(\d+(?:\x27)?(?:,\d+\x27?)*)-({_MULTI_RX})?({_GROUP_RX})-?')
_VALENCE = {'C': 4, 'O': 2, 'N*': 4, 'O*': 1, 'F': 1, 'Cl': 1, 'Br': 1, 'I': 1}
_ACIDS = {'formic acid':'methanoic acid', 'acetic acid':'ethanoic acid',
          'propionic acid':'propanoic acid', 'butyric acid':'butanoic acid',
          'oxalic acid':'ethanedioic acid','malonic acid':'propanedioic acid',
          'succinic acid':'butanedioic acid','glutaric acid':'pentanedioic acid',
          'adipic acid':'hexanedioic acid','fumaric acid':'but-2-enedioic acid',
          'maleic acid':'but-2-enedioic acid','lactic acid':'2-hydroxypropanoic acid'}
_ANCESTRY = {'formate':'methanoate','acetate':'ethanoate','propionate':'propanoate',
            'oxalate':'ethanedioate','malonate':'propanedioate','succinate':'butanedioate',
            'fumarate':'but-2-enedioate','maleate':'but-2-enedioate','lactate':'2-hydroxypropanoate'}


@dataclass(frozen=True)
class _Shape:
    atoms: tuple[str, ...]
    bonds: tuple[tuple[int, int, int], ...]
    hydrogens: tuple[int, ...]
    locants: tuple[tuple[str,int], ...] = ()
    fixed: tuple[tuple[str,str], ...] = ()


def _spelling(raw):
    return ' '.join(unicodedata.normalize('NFKC',raw).translate(str.maketrans('−–—′’','---\x27\x27')).split())


class _Builder:
    def __init__(self):
        self.atoms=[]
        self.edges={}

    def add(self, element='C'):
        if len(self.atoms)>=44:
            raise ValueError('finite structural grammar')
        i=len(self.atoms)
        self.atoms.append(element)
        return i

    def bond(self, i,j, order=1):
        if i==j:
            raise ValueError('self bond')
        self.edges[tuple(sorted((i,j)))]=order

    def chain(self,n):
        vertices=[self.add() for _ in range(n)]
        for u,v in zip(vertices,vertices[1:]):
            self.bond(u,v)
        return vertices

    def aryl(self):
        vertices=[self.add() for _ in range(6)]
        for u,v in zip(vertices,vertices[1:]+vertices[:1]):
            self.bond(u,v,4)
        return vertices

    def branch(self,at,group):
        if group in _HALOGENS:
            self.bond(at,self.add(_HALOGENS[group]))
        elif group in ('oxo','hydroxy'):
            self.bond(at,self.add('O'),2 if group=='oxo' else 1)
        elif group=='nitro':
            node=self.add('N*')
            self.bond(at,node)
            self.bond(node,self.add('O*'))
            self.bond(node,self.add('O'),2)
        elif group=='phenyl':
            self.bond(at,self.aryl()[0])
        elif group in ('carboxy','methoxycarbonyl','ethoxycarbonyl'):
            self.carboxyl(self.attach(at), {'carboxy':0,'methoxycarbonyl':1,'ethoxycarbonyl':2}[group])
        elif group in ('isopropyl','tert-butyl'):
            node=self.attach(at)
            for _ in range(2 if group=='isopropyl' else 3):
                self.attach(node)
        elif group.endswith('oxy'):
            self.bond(self.attach(at,'O'),self.chain(_STEMS[group[:-3]])[0])
        elif group.startswith('cyclo'):
            ring=self.chain(_STEMS[group[5:-2]])
            self.bond(ring[0],ring[-1])
            self.bond(at,ring[0])
        elif group.endswith('yl'):
            self.bond(at,self.chain(_STEMS[group[:-2]])[0])
        else:
            raise ValueError('unrecognized branch')

    def attach(self, at, element='C'):
        endpoint=self.add(element)
        self.bond(at,endpoint)
        return endpoint

    def carboxyl(self,at,ester=0):
        self.bond(at,self.add('O'),2)
        oxygen=self.attach(at,'O')
        if ester:
            self.bond(oxygen,self.chain(ester)[0])

    def shape(self, locants, fixed):
        h2=[_VALENCE[x]*2 for x in self.atoms]
        for (u,v),order in self.edges.items():
            cost=3 if order==4 else order*2
            h2[u]-=cost
            h2[v]-=cost
        if min(h2)<0 or any(x%2 for x in h2):
            raise ValueError('unsupported valence')
        return _Shape(tuple(self.atoms),tuple((i,j,k) for (i,j),k in sorted(self.edges.items())),
                      tuple(x//2 for x in h2),tuple(locants.items()),tuple(fixed))


def _parse_descriptor(raw):
    fixed=[]
    while head:=re.match(r'^\(([^()]*)\)-?',raw):
        terms=[re.fullmatch(r"(\d+(?:[a-z'])?)?([RSEZrs])",part.strip()) for part in head[1].split(',')]
        if not all(terms):
            return None,()
        fixed.extend((match[1] or '',match[2]) for match in terms)
        raw=raw[head.end():]
    return raw,tuple(fixed)


def _prefixes(raw):
    prefixes=[]
    while m:=_PREFIX.match(raw):
        sites=m[1].split(',')
        if len(sites)!=_MULTIPLICITY[m[2] or '']:
            raise ValueError('substituent multiplicity')
        prefixes.extend((i,m[3]) for i in sites)
        raw=raw[m.end():]
    return raw,prefixes


def _oxygen_suffix(b,chain,cycle,tail,ester):
    if tail in ('','e'):
        return ester==0
    if m:=re.fullmatch(rf'e?-(\d+(?:,\d+)*)-({_MULTI_RX})?(ol|one)',tail):
        sites=[int(x) for x in m[1].split(',')]
        if len(sites)!=_MULTIPLICITY[m[2] or ''] or len(set(sites))!=len(sites):
            return False
        if any(not 1<=i<=len(chain) for i in sites):
            return False
        if m[3]=='one' and any(sum(1 for (a,c),k in b.edges.items() if chain[i-1] in (a,c)
                                    and k==1 and b.atoms[c if a==chain[i-1] else a]=='C')!=2
                                for i in sites):
            return False
        for site in sites:
            b.bond(chain[site-1],b.add('O'),1 if m[3]=='ol' else 2)
        return ester==0
    if tail in ('ol','eol','one','eone'):
        alcohol=tail.endswith('ol')
        if not cycle and ((alcohol and len(chain)>2) or (not alcohol and len(chain)!=3)):
            return False
        b.bond(chain[0 if cycle or alcohol else 1], b.add('O'),1 if alcohol else 2)
        return ester==0
    if tail in ('al','eal','dial','edial') and not cycle and not ester:
        b.bond(chain[0],b.add('O'),2)
        if tail.endswith('dial') and len(chain)>1:
            b.bond(chain[-1],b.add('O'),2)
        return True
    if tail in ('oic acid','eoic acid','dioic acid','edioic acid','oate','eoate','dioate','edioate') and not cycle:
        if bool(ester)!=tail.endswith('oate'):
            return False
        b.carboxyl(chain[0],ester)
        if 'dio' in tail:
            if len(chain)==1:
                return False
            b.carboxyl(chain[-1],ester)
        return True
    return False


def _parse(raw):
    raw,fixed=_parse_descriptor(_spelling(raw).strip().strip('`'))
    if not raw or len(raw)>120:
        return None
    direct=parse_molecule(raw)
    if direct is not None and (not fixed or all(not s for s,_ in fixed)):
        return _Shape(direct.atoms,direct.bonds,direct.hydrogens,(),fixed)
    raw=raw.casefold()
    if raw=='benzophenone':
        raw='diphenylmethanone'
    if raw=='acetophenone':
        raw='1-phenylethanone'
    if raw in ('benzoquinone','p-benzoquinone','1,4-benzoquinone'):
        raw='cyclohexa-2,5-diene-1,4-dione'
    elif raw in ('o-benzoquinone','1,2-benzoquinone'):
        raw='cyclohexa-3,5-diene-1,2-dione'
    try:
        b=_Builder()
        ester=ester_sites=0
        if match:=re.fullmatch(r'(?:(di|tri)?(methyl|ethyl|propyl|butyl)) (.+(?:oate|carboxylate)|fumarate|maleate|lactate|succinate|acetate)',raw):
            ester=_STEMS[match[2][:-2]]
            ester_sites=_MULTIPLICITY[match[1] or '']
            raw=match[3]
        if raw in _ANCESTRY:
            raw=_ANCESTRY[raw]
        elif any(raw.endswith(acid) for acid in _ACIDS):
            acid=next(a for a in _ACIDS if raw.endswith(a))
            raw=raw[:-len(acid)]+_ACIDS[acid]
        raw,prefixes=_prefixes(raw)
        if aromatic:=re.fullmatch(r'(?:1,1\x27-|\[1,1\x27-)?(biphenyl)\]?(?:-(\d+\x27?(?:,\d+\x27?)*)-dicarboxylate)?',raw):
            first,second=b.aryl(),b.aryl()
            b.bond(first[0],second[0])
            locants={str(i+1):w for i,w in enumerate(first)}|{str(i+1)+"'":w for i,w in enumerate(second)}
            if aromatic[2]:
                if not ester or ester_sites!=2 or len(aromatic[2].split(','))!=2:
                    return None
                for position in aromatic[2].split(','):
                    b.carboxyl(b.attach(locants[position]),ester)
            for i,g in prefixes:
                b.branch(locants[i],g)
            return b.shape(locants,fixed)
        if raw in ('diphenylmethanone','1-phenylethanone'):
            n=b.add(); b.bond(n,b.add('O'),2); b.bond(n,b.aryl()[0])
            b.bond(n,b.aryl()[0] if raw.startswith('di') else b.add())
            return b.shape({},fixed)
        parent=re.fullmatch(rf'(cyclo)?({_STEM_RX})(.+)',raw)
        if not parent:
            return None
        cycle=bool(parent[1]); n=_STEMS[parent[2]]; chain=b.chain(n)
        if cycle:
            if n<3:
                return None
            b.bond(chain[0],chain[-1])
        locants={str(i+1):edge for i,edge in enumerate(chain)}
        for position,group in prefixes:
            b.branch(locants[position],group)
        tail=parent[3]
        if m:=re.fullmatch(rf'a?-(\d+(?:,\d+)*)-({_MULTI_RX})?(en|yn)(.*)',tail):
            locations=[int(x) for x in m[1].split(',')]
            if len(locations)!=_MULTIPLICITY[m[2] or ''] or len(set(locations))!=len(locations):
                return None
            for position in locations:
                if not 1<=position<n+(1 if cycle else 0):
                    return None
                b.bond(chain[position-1],chain[position%n],2 if m[3]=='en' else 3)
            tail=m[4]
        elif tail.startswith('an'):
            tail=tail[2:]
        elif tail in ('ene','yne') and (n<=3 or cycle):
            b.bond(chain[0],chain[1],2 if tail=='ene' else 3)
            tail=''
        else:
            return None
        if ester and ester_sites!=(2 if 'dioate' in tail else 1):
            return None
        if not _oxygen_suffix(b,chain,cycle,tail,ester):
            return None
        return b.shape(locants,fixed)
    except (KeyError,TypeError,ValueError,IndexError):
        return None


class _Symmetry:
    def __init__(self, shape):
        n=len(shape.atoms)
        self.neighbor=[{} for _ in shape.atoms]
        self.shape=shape
        self.budget=120000
        for u,v,order in shape.bonds:
            self.neighbor[u][v]=self.neighbor[v][u]=order
        labels=list(zip(shape.atoms,shape.hydrogens))
        self.colors=[labels.index(value) for value in labels]
        for _ in range(n):
            labels=[(self.colors[u],tuple(sorted((order,self.colors[v])
                     for v,order in ns.items()))) for u,ns in enumerate(self.neighbor)]
            improved=[labels.index(val) for val in labels]
            if improved==self.colors:
                break
            self.colors=improved
        self.domains=[tuple(i for i,c in enumerate(self.colors) if c==color) for color in self.colors]

    def maps(self, anchors=()):
        n=len(self.shape.atoms)
        known={}
        used=set()

        def eligible(u,v):
            return (v not in used and v in self.domains[u]
                    and all(self.neighbor[u].get(x,0)==self.neighbor[v].get(y,0) for x,y in known.items()))

        for u,v in anchors:
            if not eligible(u,v):
                return
            known[u]=v
            used.add(v)

        def visit():
            self.budget-=1
            if self.budget<0:
                raise OverflowError('finite symmetry search')
            if len(known)==n:
                yield tuple(known[x] for x in range(n))
                return
            choices=[(x,[y for y in self.domains[x] if eligible(x,y)]) for x in range(n) if x not in known]
            x,ys=min(choices,key=lambda pair:len(pair[1]))
            for y in ys:
                known[x]=y
                used.add(y)
                yield from visit()
                used.remove(y)
                del known[x]
        yield from visit()

    def equivalent(self,u,v,fixed):
        if self.colors[u]!=self.colors[v]:
            return False
        return next(self.maps((*((i,i) for i in fixed),(u,v))),None) is not None

    def do_not_close_cycle(self,a,b):
        # Keep the stereochemical model to configurationally independent
        # acyclic C=C sites. A C=C internal to the one supported simple ring
        # carries no free E/Z variable if that ring is smaller than 8 atoms.
        layer={a}
        seen={a}
        distance=0
        while layer:
            distance+=1
            following={u for v in layer for u in self.neighbor[v] if u not in seen and (u,v)!=(b,a)}
            if b in following:
                return distance+1
            seen.update(following)
            layer=following
        return 0

    def sites(self):
        results=[]
        atoms,h=self.shape.atoms,self.shape.hydrogens
        for i,a in enumerate(atoms):
            branches=tuple(self.neighbor[i])
            if (a=='C' and h[i]<=1 and len(branches)+h[i]==4 and all(x==1 for x in self.neighbor[i].values())
                    and not any(self.equivalent(u,v,(i,)) for u,v in combinations(branches,2))):
                results.append(('T',i,i))
        for a,b,order in self.shape.bonds:
            if order!=2 or atoms[a]!=atoms[b] or atoms[a]!='C':
                continue
            if any(value!=1 for n,value in self.neighbor[a].items() if n!=b) or any(
                    value!=1 for n,value in self.neighbor[b].items() if n!=a):
                if any(k==2 and atoms[i]=='C' for s,t in ((a,b),(b,a)) for i,k in self.neighbor[s].items() if i!=t):
                    raise ValueError('cumulated double bonds outside stereochemical grammar')
                continue
            closed=self.do_not_close_cycle(a,b)
            if 0<closed<8:
                continue
            if closed>=8:
                raise ValueError('rigid cyclic geometry not inferred')
            if all(h[x]<=1 and len(branches:=tuple(i for i in self.neighbor[x] if i!=y))+h[x]==2
                   and not any(self.equivalent(u,v,(a,b)) for u,v in combinations(branches,2))
                   for x,y in ((a,b),(b,a))):
                results.append(('D',a,b))
        return results

    def axis(self):
        # A heavily ortho-substituted biaryl has the graph prerequisites
        # for axial isomerism. Only a deliberately restricted textbook class
        # (all four ortho sites have multi-atom pendant groups) is recognized.
        for a,b,order in self.shape.bonds:
            a_ortho=[j for j,v in self.neighbor[a].items() if v==4]
            b_ortho=[j for j,v in self.neighbor[b].items() if v==4]
            if order!=1 or len(a_ortho)!=2 or len(b_ortho)!=2:
                continue
            def substantial(u):
                return any(v==1 and len(self.neighbor[j])>=2 for j,v in self.neighbor[u].items())
            if (all(substantial(i) for i in a_ortho+b_ortho) and
                not self.equivalent(*a_ortho,(a,b)) and not self.equivalent(*b_ortho,(a,b))):
                return True
        return False

    def site_permutations(self,sites):
        target={site:i for i,site in enumerate(sites)}
        if not sites:
            return {()}
        if all(len(self.domains[a])==1 and len(self.domains[b])==1 for _,a,b in sites):
            return {tuple(range(len(sites)))}
        result=set()
        for mapping in self.maps():
            perm=tuple(target[k,*sorted((mapping[a],mapping[b]))] for k,a,b in sites)
            result.add(perm)
            if len(result)>256:
                raise OverflowError('too many stereochemical permutations')
        return result


def _values(shape,sites):
    assignments={}
    locants=dict(shape.locants)
    for loc,val in shape.fixed:
        if val in 'rs':
            return None
        kind='T' if val in 'RS' else 'D'
        possible=[i for i,(k,a,b) in enumerate(sites) if k==kind and (not loc or locants.get(loc) in (a,b))]
        if len(possible)!=1 or possible[0] in assignments:
            return None
        assignments[possible[0]]=int(val in 'SZ')
    return assignments


def _isomer_counts(shape):
    graph=_Symmetry(shape)
    sites=graph.sites()
    if len(sites)>11 or graph.axis():
        return None
    fixed=_values(shape,sites)
    if fixed is None:
        return None
    perms=graph.site_permutations(sites)

    def canonical(values):
        return min(tuple(values[j] for j in p) for p in perms)

    def reflection(values):
        return tuple(1-val if site[0]=='T' else val for site,val in zip(sites,values))

    so={canonical(values) for values in product((0,1),repeat=len(sites))
        if all(values[i]==value for i,value in fixed.items())}
    achiral={min(val,canonical(reflection(val))) for val in so}
    capable=any(val!=canonical(reflection(val)) for val in so)
    return len(so),len(achiral),capable,sites


def _optical(raw,potential):
    shape=_parse(raw)
    if shape is None:
        return None
    graph=_Symmetry(shape)
    sites=graph.sites()
    if graph.axis():
        return True if potential else None
    tetra=[i for i,site in enumerate(sites) if site[0]=='T']
    if not tetra:
        # Lowercase r/s alone does not create a chiral molecule. If there
        # are no genuine centers or axes the mirror remains superposable.
        return False if not any(val in 'RS' for _,val in shape.fixed) else None
    fixed=_values(shape,sites)
    if fixed is None or (not potential and not all(i in fixed for i in tetra)):
        return None
    result=_isomer_counts(shape)
    return result[2] if result is not None else None


def _can_enol(raw):
    shape=_parse(raw)
    if shape is None:
        return None
    graph=_Symmetry(shape)
    carbonyl=set()
    for a,b,k in shape.bonds:
        if k==2 and {shape.atoms[a],shape.atoms[b]}=={'C','O'}:
            carbonyl.add(a if shape.atoms[a]=='C' else b)
    if not carbonyl:
        return None
    return any(k==1 and shape.atoms[b]=='C' and shape.hydrogens[b]>0
               and all(x==1 for x in graph.neighbor[b].values())
               for a in carbonyl for b,k in graph.neighbor[a].items())


_NUMBERS={k:v for v,k in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}


def _integer(x):
    x=x.strip().strip('.').casefold()
    if m:=re.fullmatch(r'(\d{1,5}|\w+)(?: (?:stereoisomers?|isomers?|compounds?|peaks?|signals?))?',x):
        return int(m[1]) if m[1].isdigit() else _NUMBERS.get(m[1])
    return None


def _select(choices,test,law,value,trace):
    hits=[i for i,text in enumerate(choices) if test(text)]
    return ((hits[0],law,value,None,trace),) if len(hits)==1 else ()


def _enumeration(c):
    z=re.sub(r'\b(?:compounds?|only|and)\b',' ',c.casefold()).strip().strip('()[]{}:; .')
    if re.fullmatch(r'\d+(?:[,&; +/]+\d+)*',z):
        return {int(v) for v in re.findall(r'\d+',z)}
    return None


def _compound_rows(raw):
    lines=[line.strip().strip(';') for line in raw.splitlines() if line.strip()]
    if len(lines)<2:
        return None
    numbered=[re.fullmatch(r'(\d{1,2})[).:]\s*(.*)',line) for line in lines]
    if all(numbered):
        rows={int(m[1]):m[2] for m in numbered}
        return rows if len(rows)==len(numbered) else None
    if any(numbered):
        return None
    return dict(enumerate(lines,1))


def _paired_compounds(c):
    c=c.strip().strip(' .')
    c=re.sub(r'(?i)^\s*(?:\(a\)|a(?:[.):=\-]|\s+is\b))\s*','',c)
    label=r'(?:\(b\)|b(?:[.):=\-]|\s+is\b))'
    names=re.split(rf'(?:\s+|\s*[,;.]\s*){label}\s*',c,maxsplit=1,flags=re.I)
    if len(names)!=2:
        split=r'\s*;\s*|,\s+|\s+(?:and|&)\s+'
        names=re.split(split,c,maxsplit=1,flags=re.I)
    if len(names)!=2:
        return None
    return tuple(_spelling(s).strip(' ().').casefold() for s in names)


def _formula(shape):
    return Counter(shape.atoms)+Counter(H=sum(shape.hydrogens))


def _copy_bonds(shape):
    b=_Builder()
    b.atoms=list(shape.atoms)
    b.edges={(i,j):order for i,j,order in shape.bonds}
    return b


def _ketone_reduction_analysis(shape):
    if not set(shape.atoms)<={'C','O'} or any(k in (3,4) or (k==2 and shape.atoms[i]==shape.atoms[j])
                                             for i,j,k in shape.bonds):
        return None
    graph=_Symmetry(shape)
    carbonyls=[]
    for i,j,k in shape.bonds:
        if k!=2 or {shape.atoms[i],shape.atoms[j]}!={'C','O'}:
            continue
        center=i if shape.atoms[i]=='C' else j
        if sum(shape.atoms[k]=='C' for k in graph.neighbor[center])!=2:
            return None
        carbonyls.append((i,j))
    if not carbonyls or len(carbonyls)>3:
        return None
    before=graph.sites()
    known=_values(shape,before)
    if known is None or len(before)!=len(known) or len(before)>1:
        return None
    b=_copy_bonds(shape)
    for i,j in carbonyls:
        b.bond(i,j,1)
    locants=dict(shape.locants)
    fixed=[]
    for j,descriptor in known.items():
        _,a,_=before[j]
        key=next((site for site,v in locants.items() if v==a),None)
        if key is None:
            key='stored'
            locants[key]=a
        fixed.append((key,'RS'[descriptor]))
    reduced=b.shape(locants,fixed)
    counts=_isomer_counts(reduced)
    return (reduced,counts) if counts is not None else None


def _diol_pair_analysis(compounds):
    x,y=compounds
    if (x.atoms,x.bonds)!=(y.atoms,y.bonds) or set(x.atoms)!={'C'} or len(x.atoms)>14:
        return None
    if any(k not in (1,2) for _,_,k in x.bonds) or len(x.bonds)!=len(x.atoms)-1:
        return None
    graph=_Symmetry(x)
    sites=graph.sites()
    if len(sites)!=1 or sites[0][0]!='D':
        return None
    _,a,b=sites[0]
    configurations={tuple((_values(shape,sites) or {}).values()) for shape in (x,y)}
    if configurations!={(0,),(1,)} or sum(k==2 for _,_,k in x.bonds)!=1:
        return None
    # Both product families are combined; the exact structural assignments
    # need not be reported to count the resulting constitutional family.
    skeleton=_copy_bonds(x)
    skeleton.bond(a,b,1)
    skeleton.attach(a,'O')
    skeleton.attach(b,'O')
    result=_isomer_counts(skeleton.shape(dict(x.locants),()))
    return result if result is not None and all(k=='T' for k,_,_ in result[3]) else None


_COLS=r'(?:achiral|non-?chiral|normal[ -]phase|(?:standard )?reversed?[ -]phase|standard|chiral)'
_COUNT=r'(?:\d{1,2}|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'


def _column_word(word):
    return 'chiral' if word.casefold()=='chiral' else 'achiral'


def _peak_choice(c):
    c=_spelling(c).strip(' .')
    named={}
    for rx in (rf'\b({_COUNT})\s+(?:(?:peaks?|signals?)\s+)?(?:(?:in|on|for|with)\s+(?:the |an? )?)\(?({_COLS})\b',
               rf'\b({_COLS})\b\s*(?:(?:HPLC|column|chromatograms?|phase|chromatography|will|show|shows|have|has|give|gives|yield|yields)\b\s*){{0,8}}[:= -]*\s*({_COUNT})\b'):
        for m in re.finditer(rx,c,re.I):
            raw_count,tag=m.groups() if _integer(m[1]) is not None else m.groups()[::-1]
            n=_integer(raw_count)
            if n is None:
                continue
            column=_column_word(tag)
            if column in named and named[column]!=n:
                return None
            # Prevent a written "achiral" from being broken out as "chiral".
            named[column]=n
    if len(named)==2:
        return named['achiral'],named['chiral']
    if m:=re.fullmatch(rf'(?i)(?:the )?({_COLS})(?: (?:HPLC|column|chromatogram))? and (?:the )?({_COLS})(?: (?:HPLC|columns?|chromatograms?))? (?:has|have|show|shows|give|gives) ({_COUNT}) and ({_COUNT}) (?:peaks?|signals?),? respectively',c):
        named={_column_word(m[1]):_integer(m[3]),_column_word(m[2]):_integer(m[4])}
        return (named['achiral'],named['chiral']) if len(named)==2 else None
    if m:=re.fullmatch(rf'\(?({_COUNT})(?:\s+peaks?)?\s*(?:,|;|\band\b|/)\s*({_COUNT})(?:\s+peaks?)?(?:\s*,?\s+respectively)?\)?',c,re.I):
        return _integer(m[1]),_integer(m[2])
    return None


def _separation(q,choices):
    if not (re.search(r'\b(?:achiral|normal[ -]phase|standard.{0,18}reverse[ -]phase)\b',q,re.I)
            and re.search(r'\bchiral\b',q,re.I)
            and re.search(r'\b(?:combin(?:e[ds]?|ing)|mixture)\b',q,re.I)
            and re.search(r'\b(?:chromatograms?|HPLC|stationary phase)\b',q,re.I)
            and re.search(r'\b(?:peak|peaks|what.{0,28}observe)\b',q,re.I)):
        return ()
    q=re.sub(r'\b(?:equiv|eq)\.', 'equiv',q,flags=re.I)
    stages=re.findall(r'(?i)\breaction\s+(?:I{1,2}|[12])\s*:\s*([^.!?;]+?)\s+(?:is|are)\s+treated\s+with\s+([^.!?;]+)',q)
    if len(stages)!=2:
        return ()
    parsed=[_parse(s[0]) for s in stages]
    if any(x is None for x in parsed):
        return ()
    transforms=[s[1].casefold() for s in stages]
    peak_counts=None
    if all(re.search(r'\b(?:mcpba|peracetic acid|perbenzoic acid)\b',text) and 'aqueous acid' in text for text in transforms):
        counts=_diol_pair_analysis(parsed)
        if counts is not None:
            peak_counts=counts[1],counts[0]
    elif all(re.search(r'\b(?:lah|lialh4|nabh4)\b',text) for text in transforms):
        products=[_ketone_reduction_analysis(x) for x in parsed]
        if all(x is not None for x in products) and _formula(products[0][0])!=_formula(products[1][0]):
            peak_counts=(sum(x[1][1] for x in products),sum(x[1][0] for x in products))
    if peak_counts is None:
        return ()
    ordered=list(re.finditer(r'\b(?:normal[ -]phase|achiral|chiral)\b',q,re.I))
    # Only unlabelled numeric pairs require stated achiral/chiral ordering.
    if not ordered or _column_word(ordered[0][0])!='achiral':
        return ()
    return _select(choices,lambda c:_peak_choice(c)==peak_counts,'stereo_analytical_equivalence',
                   f'{peak_counts[0]},{peak_counts[1]}',('constitutional families','mirror-related configurations share the ideal achiral class'))


def _search(q,choices):
    q=q.strip().replace('−','-').replace('–','-').replace('—','-')
    if m:=re.fullmatch(r'(?:how many|what (?:is|are) the (?:maximum )?number of)\s+(?:(?:possible|distinct|configurational)\s+)*stereoisomers\b(?:\s+(?:are there|are possible|can exist|does it have))?\s+(?:for|of|does)\s+(?:(?:the )?compound\s+)?(.+?)(?:\s+have)?[?.]*',q,re.I|re.S):
        shape=_parse(m[1])
        if shape is None:
            return ()
        result=_isomer_counts(shape)
        if result is None:
            return ()
        total,_,_,sites=result
        return _select(choices,lambda c:_integer(c)==total,'stereochemical_orbit_count',float(total),
                       (f'tetrahedral centers: {sum(s[0]=="T" for s in sites)}',f'independent alkene sites: {sum(s[0]=="D" for s in sites)}','configuration orbits under structural automorphisms'))
    if m:=re.search(r'(?i)\b((?:which|how many)\s+(?:(?!\?)[\s\S]){1,190}?\b(?:optical activity|optical isomerism|are chiral)\b[^?\n]{0,80})\?\s*(.+)$',q,re.S):
        statement,listing=m.groups()
        if re.search(r'\b(which|how many)\b[^?]*\b(?:optical activity|optical isomerism|are chiral)\b',statement,re.I):
            records=_compound_rows(listing)
            if records is None or len(records)>18:
                return ()
            potential=bool(re.search(r'\b(?:isomerism|are chiral|can exhibit)\b',statement,re.I))
            decisions={k:_optical(raw,potential) for k,raw in records.items()}
            yes={i for i,decision in decisions.items() if decision is True}
            no={i for i,decision in decisions.items() if decision is False}
            if len(yes)+len(no)<max(2,len(records)-2):
                return ()
            if 'how many' in statement.casefold():
                low,hi=len(yes),len(records)-len(no)
                return _select(choices,lambda c:(n:=_integer(c)) is not None and low<=n<=hi,
                               'optical_class_counts',f'{low}..{hi}',('graph and mirror constraints','compatible count range'))
            def supported(c):
                return (selected:=_enumeration(c)) is not None and yes<=selected<=records.keys()-no
            return _select(choices,supported,'optical_class_from_structure',','.join(map(str,sorted(yes))),
                           ('graph and mirror constraints','complete candidate set compatibility'))
    pair=re.search(r'(?i)among (?:the )?(?:given )?compounds?\s*\(([^()]*)\)\s*(?:,?\s*(?:identify|select|find|choose))?\s*the compound that does not show (?:keto[ -]enol )?tautomerism\s*\(?A\)?\s*(?:,?\s*and)\s+among\s+(.+?)\s+and\s+(.+?)\s+which one will show optical isomerism\s*\(?B\)?[?.\s]*$',q,re.S)
    if pair:
        first=re.split(r'\s+(?:&|and)\s+|,\s+',pair[1],maxsplit=1,flags=re.I)
        second=[pair[2],pair[3]]
        if len(first)!=2:
            return ()
        t=[_can_enol(x) for x in first]
        p=[_optical(x,True) for x in second]
        if sorted(t,key=str)!=[False,True] or sorted(p,key=str)!=[False,True]:
            return ()
        expected=tuple(_spelling(s).strip(' ().').casefold() for s in (first[t.index(False)],second[p.index(True)]))
        return _select(choices,lambda c:_paired_compounds(c)==expected,'enol_and_optical_structural_constraints',
                       ', '.join(expected),('sp3 alpha hydrogen','structural reflection analysis'))
    if re.search(r'\b(?:HPLC|chromatograms?)\b',q,re.I):
        return _separation(q,choices)
    return ()


def find_stereochemical(q, choices):
    """Return at most one analytically supported answer candidate."""
    if (not isinstance(q,str) or not 12<=len(q)<=5500 or not isinstance(choices,(tuple,list))
            or len(choices)<2 or any(not isinstance(c,str) or len(c)>600 for c in choices)):
        return ()
    if not re.search(r'\b(?:stereoisomers?|optical|tautomerism|HPLC|chromatograms?)\b',q,re.I):
        return ()
    try:
        return _search(q,choices)
    except (ValueError,KeyError,TypeError,IndexError,OverflowError):
        return ()
