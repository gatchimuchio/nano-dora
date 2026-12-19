# SPDX-License-Identifier: Apache-2.0
"""Conservation equations for closed symbolic chemistry tasks.

No reaction products are predicted. The input specifies both sides; only
integer coefficients satisfying elemental conservation are computed.
"""
from fractions import Fraction as F
from math import gcd,lcm
from functools import reduce
import re

_SYMBOLS=set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split())

def normalize(s):
    s=s.strip().replace("$","").replace("→","->").replace(r"\rightarrow","->").replace(r"\longrightarrow","->")
    s=re.sub(r"_\{([0-9]+)\}",r"\1",s)
    s=re.sub(r"_(\d+)",r"\1",s)
    s=re.sub(r"\\mathrm\{([^{}]+)\}",r"\1",s)
    return s

def formula(s):
    s=re.sub(r"\s+","",s)
    s=re.sub(r"\((?:s|l|g|aq)\)$","",s)
    if not 1<=len(s)<=90:return None
    tokens=re.findall(r"[A-Z][a-z]?|\d+|[()]",s)
    if "".join(tokens)!=s:return None
    stack=[{}];i=0
    def multiplier():
        nonlocal i
        if i<len(tokens) and tokens[i].isdigit():
            k=int(tokens[i]);i+=1
            if not 1<=k<=99:raise ValueError
            return k
        return 1
    while i<len(tokens):
        t=tokens[i];i+=1
        if t=="(":
            if len(stack)>4:return None
            stack.append({})
        elif t==")":
            if len(stack)==1:return None
            group=stack.pop()
            if not group:return None
            k=multiplier()
            for e,n in group.items():stack[-1][e]=stack[-1].get(e,0)+k*n
        elif t in _SYMBOLS:
            k=multiplier()
            stack[-1][t]=stack[-1].get(t,0)+k
        else:return None
    return stack[0] if len(stack)==1 and stack[0] and max(stack[0].values())<=10000 else None

def balance(equation):
    halves=equation.split("->")
    if len(halves)!=2:return None
    left,right=([x.strip() for x in h.split("+")] for h in halves)
    species=left+right
    if not 2<=len(species)<=10 or len(set(species))!=len(species):return None
    atoms=[formula(x) for x in species]
    if any(a is None for a in atoms):return None
    elements=sorted(set().union(*(a.keys() for a in atoms)))
    n=len(atoms)
    original=[[a.get(e,0)*(1 if i<len(left) else -1) for i,a in enumerate(atoms)] for e in elements]
    mat=[list(map(F,row)) for row in original]
    pivots=[];r=0
    for col in range(n):
        pivot=next((i for i in range(r,len(mat)) if mat[i][col]),None)
        if pivot is None:continue
        mat[r],mat[pivot]=mat[pivot],mat[r]
        scale=mat[r][col];mat[r]=[a/scale for a in mat[r]]
        for i in range(len(mat)):
            if i!=r and (f:=mat[i][col]):
                mat[i]=[a-f*b for a,b in zip(mat[i],mat[r])]
        pivots.append(col);r+=1
    free=set(range(n))-set(pivots)
    if len(free)!=1:return None
    j=free.pop();v=[F(0)]*n;v[j]=F(1)
    for i,col in enumerate(pivots):v[col]=-mat[i][j]
    if min(v)<=0:return None
    scale=lcm(*(x.denominator for x in v));ints=[int(x*scale) for x in v]
    g=reduce(gcd,ints);ints=tuple(x//g for x in ints)
    if max(ints)>10000 or any(sum(a*b for a,b in zip(row,ints)) for row in original):return None
    return species,ints,original

def vector(s):
    s=s.strip()
    if (s.startswith("(") and s.endswith(")")) or (s.startswith("[") and s.endswith("]")):
        s=s[1:-1].strip()
    if not re.fullmatch(r"[1-9]\d{0,4}(?:[,; ]+ [1-9]\d{0,4}|[,; ]+[1-9]\d{0,4})+",s):return None
    return tuple(map(int,re.findall(r"\d+",s)))

def infer(question,choices):
    if len(question)>1800 or not re.search(r"balanc",question,re.I):return
    q=" ".join(normalize(question).split()).rstrip("?.")
    try:
        m=re.fullmatch(r"(?:balance (?:the )?(?:following )?(?:chemical )?equation|what are the (?:smallest )?(?:whole[- ]number |integer )?coefficients (?:in|for) (?:the )?(?:balanced )?(?:chemical )?equation)[: ]+(.+?)(?:\. (?:what are|give) the (?:smallest )?(?:whole[- ]number |integer )?coefficients(?: in order)?)?",q,re.I)
        if not m:
            m=re.fullmatch(r"(?:for |consider )?(?:the )?(?:following )?(?:chemical )?equation[: ]+(.+?)[.,] (?:what is|find|calculate) the sum of (?:the )?(?:smallest )?(?:whole[- ]number |integer )?coefficients (?:when balanced|in the balanced equation)",q,re.I)
            if not m:return
            mode="sum"
        else:mode="vector"
        result=balance(m[1].strip())
        if not result:return
        species,v,mat=result
        if mode=="sum":
            target=sum(v);parsed=[int(s) if re.fullmatch(r"\d{1,6}",s.strip()) else None for s in choices]
        else:
            target=v;parsed=[vector(normalize(s)) for s in choices]
        hits=[i for i,x in enumerate(parsed) if x==target]
        if len(hits)==1:return hits[0],"chemical_balance_"+mode,f"element rows={mat}; primitive null vector={v}; exact conservation checked",str(target)
    except (ValueError,ArithmeticError,IndexError,TypeError):return None
