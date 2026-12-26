# SPDX-License-Identifier: Apache-2.0
"""Explicit rooted tree ancestry, clades, patristic distance, and Fitch parsimony."""
import re
from fractions import Fraction
from .bulk_observation_support import sections,request_unit,result,reader
from .quantity_laws import _DIMLESS
from .quantum_linear import _single

_TOKEN=re.compile(r'[A-Za-z][A-Za-z0-9_]*|(?:\d+(?:\.\d*)?|\.\d+)|[(),:;]')


def _tree(s):
    tokens=_TOKEN.findall(s);compact=''.join(s.split())
    if ''.join(tokens)!=compact or not tokens or len(tokens)>400:return None
    k=0;children={};parents={};length={};tips={};n=0
    def parse(depth=0):
        nonlocal k,n
        if depth>32 or k>=len(tokens) or n>100:raise ValueError
        n+=1;this=n;ch=[]
        if tokens[k]=='(':
            k+=1
            ch.append(parse(depth+1))
            while k<len(tokens) and tokens[k]==',':
                k+=1;ch.append(parse(depth+1))
            if len(ch)<2 or k>=len(tokens) or tokens[k]!=')':raise ValueError
            k+=1
        else:
            name=tokens[k]
            if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',name) or name in tips:raise ValueError
            tips[name]=this;k+=1
        children[this]=tuple(ch)
        for c in ch:parents[c]=this
        if k<len(tokens) and tokens[k]==':':
            k+=1
            if k>=len(tokens):raise ValueError
            length[this]=Fraction(tokens[k]);k+=1
            if length[this]<0:raise ValueError
        return this
    try:root=parse()
    except (ValueError,ZeroDivisionError,IndexError):return None
    if tokens[k:] not in ([],[';']) or root in length or len(tips)<2:return None
    descendants={}
    def desc(x):
        descendants[x]=frozenset.union(*(desc(c) for c in children[x])) if children[x] else frozenset((next(t for t,i in tips.items() if i==x),))
        return descendants[x]
    desc(root)
    return root,children,parents,length,tips,descendants


def _ancestor_path(x,parents):
    path=[x]
    while x in parents:x=parents[x];path.append(x)
    return path


def _model(q,cs):
    p=sections(q,('explicit rooted phylogenetic tree','rooted phylogeny model','rooted newick tree model'),('tree',),('leaf character states',))
    if not p:return ()
    f,ask=p;t=_tree(f['tree'])
    if not t:return ()
    root,children,parents,length,tips,desc=t
    label,u=request_unit(ask)
    trace=(f'rooted topology={f["tree"]}; terminal taxa={tuple(tips)}',)
    m=re.fullmatch(r'(?:which taxon is the sister of|which taxon is the closest relative to) ([A-Za-z][A-Za-z0-9_]*)',label,re.I)
    if m and m[1] in tips and 'leaf character states' not in f and u is None:
        x=tips[m[1]];siblings=[i for i in children[parents[x]] if i!=x]
        if len(siblings)!=1 or len(desc[siblings[0]])!=1:return ()
        a=next(iter(desc[siblings[0]]))
        return _single([i for i,c in enumerate(cs) if c.strip().rstrip('.')==a],'rooted_tree_single_tip_sister',a,trace+(f'direct common parent={parents[x]}',))
    if label.casefold() in ('which taxon set forms a clade','which set is monophyletic','which taxon set is monophyletic') and 'leaf character states' not in f and u is None:
        hits=[]
        for i,c in enumerate(cs):
            names=tuple(x.strip() for x in re.split(r',| and ',c.strip().rstrip('.').strip('[]{}')))
            if not names or len(names)!=len(set(names)) or not set(names)<=tips.keys():return ()
            if frozenset(names) in desc.values():hits.append(i)
        return _single(hits,'rooted_tree_clade_exact_descendant_set',','.join(sorted(re.split(r',| and ',cs[hits[0]].strip().strip('[]{}')))) if len(hits)==1 else '',trace+('a clade comprises all terminal descendants of one node',))
    m=re.fullmatch(r'(patristic distance|number of edges on the path|number of terminal descendants of the common ancestor) (?:between|of) ([A-Za-z][A-Za-z0-9_]*) and ([A-Za-z][A-Za-z0-9_]*)',label,re.I)
    if m and m[2] in tips and m[3] in tips and m[2]!=m[3] and 'leaf character states' not in f:
        a,b=(_ancestor_path(tips[k],parents) for k in m.groups()[1:]);lca=next(x for x in a if x in b);edges=a[:a.index(lca)]+b[:b.index(lca)]
        k=m[1].casefold()
        if k=='patristic distance':
            if any(x not in length for x in edges):return ()
            v=sum(length[x] for x in edges)
        elif k=='number of edges on the path':v=len(edges)
        else:v=len(desc[lca])
        val=result('rooted_tree_'+k.replace(' ','_'),v,_DIMLESS,'1',trace+(f'last common ancestor terminal descendant set={desc[lca]}; branch path={tuple(edges)}',),u)
    elif label.casefold() in ('minimum character state changes','fitch parsimony score','minimum number of character changes') and 'leaf character states' in f:
        if any(len(c)!=2 for c in children.values() if c):return ()
        states={}
        for s in f['leaf character states'].split(','):
            m=re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*([A-Za-z0-9]+)\s*',s)
            if not m or m[1] in states:return ()
            states[m[1]]=m[2]
        if states.keys()!=tips.keys():return ()
        inverse={i:k for k,i in tips.items()}
        count=0
        def fitch(x):
            nonlocal count
            if not children[x]:return {states[inverse[x]]}
            a,b=map(fitch,children[x]);c=a&b
            if c:return c
            count+=1;return a|b
        fitch(root)
        val=result('rooted_binary_tree_fitch_unordered_character',count,_DIMLESS,'1',trace+(f'unordered equally weighted character states={states}; Fitch postorder set intersection else union increments score',),u)
    else:return ()
    if val is None:return ()
    from .finite_science_units import match
    return match(val,cs)


def find_phylogenetic_tree_models(question,choices):
    if not isinstance(question,str) or len(question)>5000 or not 2<=len(choices)<=26:return ()
    try:return _model(question,choices)
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError):return ()
