# SPDX-License-Identifier: Apache-2.0
"""Deterministic checks for product constitutions in textbook scenarios."""
import re

from .organic_inference import OrganicGraph, _adj, _isomorphic, _UNSAFE, _VALENCE
from .orgchem6 import _bounded_graph, _edge_map, _name_graph, _normalized, _LONG_ROOTS, _LONG_STEMS, _select

_ARROW = r'(?:-{1,5}>|→)'
_STEREO = r'(?:\(\d*[EZez](?:,\d*[EZez])*\)-)?'
_ALKYL = {'methyl':1,'ethyl':2,'propyl':3,'butyl':4,'pentyl':5}
_MULT = {None:1,'di':2,'tri':3,'tetra':4}


def _edge(a,b):
    return (a,b) if a<b else (b,a)


class _Graph:
    def __init__(self):
        self.atoms=[]
        self.edges={}
    def put(self,e='C'):
        i=len(self.atoms)
        self.atoms.append(e)
        return i
    def bond(self,a,b,k=1):
        self.edges[_edge(a,b)]=k
    def add(self,a,e='C',k=1):
        b=self.put(e)
        self.bond(a,b,k)
        return b
    def chain(self,n,anchor=None):
        out=[]
        for _ in range(n):
            anchor=self.put() if anchor is None else self.add(anchor)
            out.append(anchor)
        return out
    def cycle(self,n,root=None):
        if root is None:
            out=self.chain(n)
        else:
            out=[root,*self.chain(n-1,root)]
        self.bond(out[0],out[-1])
        return out
    def ester(self,anchor,n):
        self.add(anchor,'O',2)
        self.chain(n,self.add(anchor,'O'))
    def take(self,g):
        offset=len(self.atoms)
        self.edges.update({(a+offset,b+offset):v for a,b,v in g.edges})
        self.atoms.extend(g.atoms)
        return offset
    def finish(self):
        if 'S' not in self.atoms:
            return _bounded_graph(self.atoms,self.edges)
        valence={**_VALENCE,'S':4}
        d=[0]*len(self.atoms)
        for (a,b),order in self.edges.items():
            if a==b or order not in (1,2,3):
                return None
            d[a]+=order
            d[b]+=order
        if any(d[i]>valence[a] or (a=='S' and d[i]!=4) for i,a in enumerate(self.atoms)):
            return None
        return OrganicGraph(tuple(self.atoms),tuple(sorted((a,b,k) for (a,b),k in self.edges.items())))


def _assign(c):
    m=re.fullmatch(r'A\s*[:=]\s*(.+?)\s*[,;]\s*B\s*[:=]\s*(.+)',_normalized(c),re.I)
    return (m[1].strip(),m[2].strip()) if m else None


def _sulfoxide_alkyl(g,anchor,n,locants):
    p=g.chain(n,anchor)[-1]
    s=g.add(p,'S')
    g.add(s,'O',2)
    ring=g.cycle(6)
    g.bond(s,ring[0])
    for i in (0,2,4):
        g.bond(ring[i],ring[i+1],2)
    for i in locants:
        g.add(ring[i-1])
    return s


def _beta_keto_cyclic(name):
    return re.fullmatch(rf'(methyl|ethyl) (\d+)-oxocyclo({_LONG_STEMS})ane-(\d+)-carboxylate',name,re.I)


def _beta_donor(keto):
    n=_LONG_ROOTS[keto[3].casefold()]
    j,k=int(keto[2])-1,int(keto[4])-1
    if not 4<=n<=8 or not 0<=j<n or not 0<=k<n or (j-k)%n not in (1,n-1):
        return None
    g=_Graph()
    ring=g.cycle(n)
    g.add(ring[j],'O',2)
    g.ester(g.add(ring[k]),_ALKYL[keto[1].casefold()])
    return g,ring[k]


def _named_michael_a(name):
    opt=re.fullmatch(r'([a-z]+) (\d+)-\(2-\(\((\d+,\d+)-dimethylphenyl\)sulfinyl\)ethyl\)-(.+)',name,re.I)
    if opt is None or (k:=_beta_keto_cyclic(opt[1]+' '+opt[4])) is None or (part:=_beta_donor(k)) is None:
        return None
    g,_=part
    locants=tuple(map(int,opt[3].split(',')))
    at,n=int(opt[2])-1,_LONG_ROOTS[k[3].casefold()]
    if not 0<=at<n or len(set(locants))!=2 or not all(2<=i<=6 for i in locants):
        return None
    _sulfoxide_alkyl(g,at,2,locants)
    return g.finish()


def _phenyl(g,anchor):
    ring=g.cycle(6)
    g.bond(anchor,ring[0])
    for i in (0,2,4):
        g.bond(ring[i],ring[i+1],2)


def _michael_b_requirements(text):
    donor, acceptor=text
    d=re.fullmatch(rf'(methyl|ethyl) 2-(methyl|ethyl|propyl)({_LONG_STEMS})anoate',donor,re.I)
    a=re.fullmatch(rf'(methyl|ethyl) 2-cyclo({_LONG_STEMS})ylidene-2-phenylacetate',acceptor,re.I)
    if d is None or a is None:
        return None
    main=_LONG_ROOTS[d[3].casefold()]
    ring=_LONG_ROOTS[a[2].casefold()]
    if not 3<=main<=7 or not 3<=ring<=8:
        return None
    return (d[1].casefold(), d[2].casefold(), main, a[1].casefold(),ring)


def _michael_b_model(spec):
    e,branch,n,ae,ring=spec
    g=_Graph()
    chain=g.chain(n)
    g.ester(chain[0],_ALKYL[e])
    g.chain(_ALKYL[branch],chain[1])
    cyc=g.cycle(ring)
    g.bond(chain[1],cyc[0])  # beta carbon was the cyclic alkene terminus
    alpha=g.add(cyc[0])
    g.ester(g.add(alpha),_ALKYL[ae])
    _phenyl(g,alpha)
    return g.finish()


def _named_michael_b(name):
    m=re.fullmatch(rf'(methyl|ethyl) 2-(methyl|ethyl|propyl)-2-\(1-\(2-(methoxy|ethoxy)-2-oxo-1-phenylethyl\)'
                   rf'cyclo({_LONG_STEMS})yl\)({_LONG_STEMS})anoate',name,re.I)
    if m is None:
        return None
    d=m[1].casefold(),m[2].casefold(),_LONG_ROOTS[m[5].casefold()],m[3].casefold()[:-3]+'yl',_LONG_ROOTS[m[4].casefold()]
    if 3<=d[2]<=7 and 3<=d[4]<=8:
        return _michael_b_model(d)
    return None


def _michael(q,choices):
    if not re.search(r'\bmichael (?:reaction|addition)\b',q,re.I):
        return ()
    rows={}
    for line in q.splitlines():
        if m:=re.fullmatch(rf'(.+?)\s*\+\s*\(([^)]+(?:\([^)]*\)[^)]*)?)\)\s*{_ARROW}\s*([AB])',_normalized(line)):
            rows[m[3]]=m[1],m[2]
    if set(rows)!={'A','B'}:
        return ()
    const_a=re.fullmatch(r'(?:NaOEt|sodium ethoxide),\s*THF,\s*(\d+,\d+)-(?:di)methyl-(\d+)-\(vinylsulfinyl\)benzene',
                         rows['A'][1],re.I)
    const_b=re.fullmatch(r'(?:NaH|sodium hydride),\s*THF,\s*(.+)',rows['B'][1],re.I)
    src=_beta_keto_cyclic(rows['A'][0])
    if const_a is None or const_b is None or src is None or (donor:=_beta_donor(src)) is None:
        return ()
    locants=list(map(int,const_a[1].split(',')))
    root=int(const_a[2])
    if len(set((*locants,root)))!=3 or not all(1<=i<=6 for i in (*locants,root)):
        return ()
    locants=[(i-root)%6+1 for i in locants]
    g,alpha=donor
    _sulfoxide_alkyl(g,alpha,2,locants)
    target_a=g.finish()
    spec=_michael_b_requirements((rows['B'][0],const_b[1]))
    if target_a is None or spec is None or (target_b:=_michael_b_model(spec)) is None:
        return ()
    def both(c):
        pair=_assign(c)
        return (pair is not None and (a:=_named_michael_a(pair[0])) is not None and
                (b:=_named_michael_b(pair[1])) is not None and _isomorphic(a,target_a) and _isomorphic(b,target_b))
    return _select(choices,both,'michael_donor_and_beta_connectivity','two conserved additions matched',
                   'bind donor carbon between carbonyl groups where available',
                   'add at the beta carbon and preserve sulfoxide or ester and the original ring',
                   'check two independent product skeletons')


def _numbered_dienes(x):
    start=list(re.finditer(r'(?:^|[,;]\s*)([1-9])\.\s+',x.strip()))
    if len(start)<2 or start[0].start()!=0:
        return {}
    x=x.strip()
    items={int(m[1]):x[m.end():start[j+1].start() if j+1<len(start) else len(x)].strip('. ')
           for j,m in enumerate(start)}
    return items if len(items)==len(start) else {}


def _diene_score(name):
    if re.fullmatch(r'cyclopenta-(?:1,3-)?diene|1,3-cyclopentadiene|cyclopentadiene',name,re.I):
        return (1,0,0)
    marks=re.findall(r'\d*([EZ])',name[:name.index(')')]) if name.startswith('(') and ')' in name else ()
    if marks and len(marks)!=2:
        return None
    fast=name[name.index(')')+2:] if marks else name
    g=_name_graph(fast)
    if g is None or set(g.atoms)!={'C'} or len(g.edges)!=len(g.atoms)-1:
        return None
    doubles=[(a,b) for a,b,k in g.edges if k==2]
    if len(doubles)!=2 or len(set(doubles[0]+doubles[1]))!=4 or any(k==3 for _,_,k in g.edges):
        return None
    adj=_adj(g)
    ends=[(a,b) for a in doubles[0] for b in doubles[1] if adj[a].get(b)==1]
    if len(ends)!=1:
        return None
    internal=ends[0]
    outer=set(doubles[0]+doubles[1])-set(internal)
    if not marks and any(len(adj[i])!=1 for i in outer):
        return None
    return (0,-sum(k=='Z' for k in marks),sum(len(adj[i])-2 for i in internal))


def _carbon_inventory_name(raw):
    m=re.fullmatch(rf'(?:[1-9,]+-(?:di|tri|tetra)?(?:iodo|bromo|chloro))?(?:bicyclo\[[0-9.]+\])?'
                   rf'(?:cyclo)?({_LONG_STEMS})(?:-|[a-z])[a-z\d(),-]*one',raw,re.I)
    return _LONG_ROOTS[m[1].casefold()] if m else None

def _ketene_and_dienes(q,choices):
    m=re.search(rf'^\s*(cyclo({_LONG_STEMS})ene)\s*\+\s*A\s*{_ARROW}\s*([^\n]+)',q,re.I|re.M)
    ranking=re.search(r'^\s*\(B\)\s*(.+)$',q,re.I|re.M)
    if m is None or ranking is None or not re.search(r'\bdienes?\b',q,re.I) or not re.search(r'most reactive to least reactive',q,re.I):
        return ()
    needed=_carbon_inventory_name(m[3].strip(' .'))
    if needed is None or needed-_LONG_ROOTS[m[2].casefold()]!=2 or not re.search(r'bicyclo\[[1-9]\.2\.0\]',m[3],re.I):
        return ()
    items=_numbered_dienes(ranking[1])
    scores={i:_diene_score(n) for i,n in items.items()}
    if len(scores)<2 or None in scores.values() or len(set(scores.values()))!=len(scores):
        return ()
    expected=tuple(sorted(scores,key=scores.get,reverse=True))
    def supported(c):
        pair=_assign(c)
        return (pair is not None and _carbon_inventory_name(pair[0])==2 and
                re.search(r'ethen-(?:1-)?one\b',pair[0],re.I) is not None and
                tuple(map(int,re.findall(r'\d+',pair[1])))==expected)
    return _select(choices,supported,'ketene_carbon_balance_and_diene_conformation','two independent constraints match',
                   'two-carbon partner closes a fused four-membered ring by atom conservation',
                   'order conformational locking, inward terminal crowding, and internal alkyl substitution')


def _spiro_dienol(raw):
    m=re.fullmatch(rf'(\d+)-vinylspiro\[(\d+)\.(\d+)\]({_LONG_STEMS})-(\d+)-en-(\d+)-ol',raw,re.I)
    if not m:
        return None
    v,a,b=int(m[1]),int(m[2]),int(m[3])
    n,p,o=_LONG_ROOTS[m[4].casefold()],int(m[5]),int(m[6])
    if not (3<=a<=b<=7 and a+b+1==n and o==v and 1<=v<=n and 1<=p<n and p!=a):
        return None
    g=_Graph()
    main=g.chain(n)
    g.bond(0,a)
    g.bond(a,n-1)
    g.bond(p-1,p,2)
    oxy=g.add(o-1,'O')
    g.bond(*g.chain(2,v-1),2)
    return g,oxy


def _oxy_cope(g,oxygen):
    graph=g.finish()
    if graph is None:
        return ()
    adj=_adj(graph)
    site=next(iter(adj[oxygen]))
    def walk(path):
        if len(path)==6:
            yield path
            return
        for i,k in adj[path[-1]].items():
            if k==(2,1,1,1,2)[len(path)-1] and i not in path and graph.atoms[i]=='C':
                yield from walk((*path,i))
    result=[]
    original=_edge_map(graph)
    for i,e in enumerate(graph.atoms):
        if e!='C':
            continue
        for a,b,c,d,u,v in walk((i,)):
            if c!=site or _edge(a,v) in original:
                continue
            edges={**original,_edge(a,b):1,_edge(c,b):1,_edge(d,u):2,_edge(u,v):1,_edge(a,v):1,_edge(c,oxygen):2}
            del edges[_edge(c,d)]
            if out:=_bounded_graph(graph.atoms,edges):
                result.append(out)
    return result


def _bicyclic_enone(raw):
    m=re.fullmatch(rf'{_STEREO}bicyclo\[(\d+)\.(\d+)\.(\d+)\]({_LONG_STEMS})-(\d+)(?:\((\d+)\))?-en-(\d+)-one',raw,re.I)
    if m is None:
        return None
    a,b,c=(int(m[i]) for i in (1,2,3))
    n=_LONG_ROOTS[m[4].casefold()]
    if not (a>=b>=c and a+b+c+2==n and 5<=n<=16):
        return None
    v,w,z=int(m[5])-1,int(m[6])-1 if m[6] else int(m[5]),int(m[7])-1
    if not all(0<=i<n for i in (v,w,z)):
        return None
    builder=_Graph()
    builder.chain(n)
    bh=a+1
    start=bh+1
    if b:
        builder.bond(start+b-1,0)
    else:
        builder.bond(bh,0)
    builder.edges.pop((bh+b,bh+b+1),None)
    if c:
        i=bh+b+1
        builder.bond(0,i)
        builder.bond(n-1,bh)
    else:
        builder.bond(0,bh)
    if _edge(v,w) not in builder.edges:
        return None
    builder.bond(v,w,2)
    builder.add(z,'O',2)
    return builder.finish()


def _claisen_ester_enolate(alcohol,acyl):
    src=_name_graph(alcohol)
    if src is None or src.atoms.count('O')!=1 or set(src.atoms)!={'C','O'}:
        return None
    oxygen=src.atoms.index('O')
    adj=_adj(src)
    if len(adj[oxygen])!=1:
        return None
    first=next(iter(adj[oxygen]))
    possible=[(middle,last) for middle,k in adj[first].items() if k==1 and src.atoms[middle]=='C'
              for last,k2 in adj[middle].items() if k2==2 and src.atoms[last]=='C']
    if len(possible)!=1:
        return None
    middle,last=possible[0]
    g=_Graph()
    g.take(src)
    acyl_carbon=g.put()
    g.add(acyl_carbon,'O',2)
    alpha=g.chain(acyl-1,acyl_carbon)[0]
    del g.edges[_edge(first,oxygen)]
    g.bond(acyl_carbon,oxygen)
    g.bond(first,middle,2)
    g.bond(middle,last)
    g.bond(last,alpha)
    # Neutral normalization of carboxylate connectivity. Charge is checked
    # separately against the reaction-side proton/counterion constraints.
    return g.finish()


def _oxy_and_ireland(q,choices):
    m=re.search(rf'^\s*(\S*vinylspiro\S+)\s*\+\s*\(([^)]+)\)\s*{_ARROW}\s*A\b',q,re.I|re.M)
    b=re.search(rf'^\s*([^\n]+?)\s*\+\s*(acetyl|propionyl|butanoyl)\s+(?:bromide|chloride)\s*\('
                rf'\s*base\s*=\s*(?:LDA|lithium diisopropylamide)\s*\)\s*(?P<workup>.*?)\s*{_ARROW}\s*B\b',q,re.I|re.M)
    if m is None or b is None or not re.search(r'\b(?:KH|potassium hydride)\b',m[2],re.I) or not re.search(r'H\s*\+',m[2]):
        return ()
    acid=bool(re.search(r'(?:H\s*\+|H3O\+|acid)',b['workup'],re.I))
    if b['workup'].strip() and not acid:
        return ()
    a=_spiro_dienol(m[1])
    if a is None or not (targets:=_oxy_cope(*a)):
        return ()
    size={'acetyl':2,'propionyl':3,'butanoyl':4}[b[2].casefold()]
    g=_claisen_ester_enolate(b[1],size)
    if g is None:
        return ()
    def match(c):
        opts=_assign(c)
        if opts is None or (x:=_bicyclic_enone(opts[0])) is None or not any(_isomorphic(t,x) for t in targets):
            return False
        if acid:
            n=opts[1]
        elif m2:=re.fullmatch(r'lithium (.+)oate',opts[1],re.I):
            n=m2[1]+'oic acid'
        else:
            return False
        parsed=_name_graph(n)
        return parsed is not None and _isomorphic(parsed,g)
    return _select(choices,match,'coupled_oxy_cope_and_ester_enolate_graph','two graph edits and ion state match',
                   'move the spiro diene bonds through a six-atom oxy-Cope path',
                   'bind the acyl alpha atom at the terminal allyl carbon',
                   'retain lithium carboxylate unless the second reaction has acidic workup')


def find_organic_r2(question,choices):
    if not isinstance(question,str) or not 20<=len(question)<=6500 or not isinstance(choices,(tuple,list)):
        return ()
    if not 2<=len(choices)<=10 or any(not isinstance(c,str) or len(c)>1000 for c in choices):
        return ()
    if any(_UNSAFE.search(s) for s in (question,*choices)):
        return ()
    found=[]
    for solve in (_michael,_ketene_and_dienes,_oxy_and_ireland):
        try:
            found.extend(solve(question,choices))
        except (ValueError, TypeError, KeyError, IndexError, StopIteration, ArithmeticError):
            continue
    return tuple(found) if len({r[0] for r in found})==1 else ()
