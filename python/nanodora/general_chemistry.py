# SPDX-License-Identifier: Apache-2.0
"""Conservation of atoms for explicitly supplied neutral chemical equations.

An element inventory and a rational nullspace determine all coefficients.
Nothing in this module identifies any benchmark or individual reaction.
"""
from collections import Counter
from fractions import Fraction
from functools import reduce
from math import gcd, lcm
import re

_ELEMENTS = frozenset("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split())
_TOKEN = re.compile(r"[A-Z][a-z]?|[1-9]\d{0,3}|[()]")
_REQUEST = re.compile(r"^(?:balance(?: the)?(?: chemical| reaction)? equation|find(?: the)?(?: smallest positive integer| stoichiometric)? coefficients(?: for)?)\s*:?\s*(.+?)\s*[?.!]?\s*$", re.I)
_STATE = re.compile(r"\((?:s|l|g|aq)\)$")
_SUBS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def atoms(formula):
    formula = _STATE.sub("", formula.strip().translate(_SUBS))
    if not formula or len(formula)>200:
        return None
    ts = _TOKEN.findall(formula)
    if "".join(ts)!=formula or len(ts)>120:
        return None
    stack = [Counter()]
    i = 0
    def multiplier(pos):
        if pos<len(ts) and ts[pos].isdigit():
            return int(ts[pos]),pos+1
        return 1,pos
    while i<len(ts):
        t=ts[i]; i+=1
        if t=="(":
            if len(stack)>8:
                return None
            stack.append(Counter())
        elif t==")":
            if len(stack)==1 or not stack[-1]:
                return None
            inner=stack.pop()
            n,i=multiplier(i)
            for element,count in inner.items():
                stack[-1][element]+=n*count
        elif t in _ELEMENTS:
            n,i=multiplier(i)
            stack[-1][t]+=n
        else:
            return None
        if any(c>1000000 for c in stack[-1].values()):
            return None
    return dict(stack[0]) if len(stack)==1 and stack[0] else None


def _equation(text):
    parts=re.split(r"\s*(?:->|→|⟶|=)\s*",text)
    if len(parts)!=2:
        return None
    sides=[]
    for side in parts:
        entries=tuple(x.strip() for x in side.split("+"))
        if not entries or any(not x for x in entries):
            return None
        sides.append(entries)
    species=(*sides[0],*sides[1])
    if not 2<=len(species)<=16 or len(set(species))!=len(species):
        return None
    inventories=tuple(atoms(s) for s in species)
    if not all(inventories):
        return None
    return species,len(sides[0]),inventories


def balance(species, left_count, inventories):
    elements=sorted(set().union(*(set(x) for x in inventories)))
    n=len(species)
    rows=[[Fraction(inventories[i].get(e,0)*(1 if i<left_count else -1)) for i in range(n)] for e in elements]
    originals=[r[:] for r in rows]
    pivots=[]
    for col in range(n):
        k=len(pivots)
        found=next((i for i in range(k,len(rows)) if rows[i][col]),None)
        if found is None:
            continue
        rows[k],rows[found]=rows[found],rows[k]
        v=rows[k][col];rows[k]=[x/v for x in rows[k]]
        for i,row in enumerate(rows):
            if i!=k and row[col]:
                v=row[col];rows[i]=[x-v*y for x,y in zip(row,rows[k])]
        pivots.append(col)
        if len(pivots)==len(rows):
            break
    free=[i for i in range(n) if i not in pivots]
    # A conservation problem with multiple independent reaction vectors is
    # underdetermined. No arbitrary ratio or candidate-driven solution.
    if len(free)!=1:
        return None
    x=[Fraction(0)]*n;x[free[0]]=Fraction(1)
    for i,j in enumerate(pivots):
        x[j]=-rows[i][free[0]]
    if any(v<=0 for v in x):
        return None
    m=reduce(lcm,(v.denominator for v in x),1)
    z=[int(v*m) for v in x]
    g=reduce(gcd,z);z=tuple(v//g for v in z)
    if max(z)>1000000 or any(sum(a*b for a,b in zip(row,z)) for row in originals):
        return None
    return z


def observe(question):
    """No candidates enter the equation solution."""
    if len(question)>2000 or not (m:=_REQUEST.fullmatch(question.strip())):
        return None
    data=_equation(m[1])
    if data is None:
        return None
    species,left_count,inventories=data
    result=balance(*data)
    if result is None:
        return None
    trace=tuple(f"{s}: "+",".join(f"{k}={v}" for k,v in sorted(a.items())) for s,a in zip(species,inventories))
    return result,species,left_count,(*trace,"unique one-dimensional integer nullspace; primitive positive vector; substituted atom conservation")


def _candidate(text,species,left_count):
    text=text.strip()
    if text.startswith("(") and text.endswith(")"):
        text=text[1:-1].strip()
    if re.fullmatch(r"[1-9]\d{0,6}(?:\s*[,;:]\s*[1-9]\d{0,6})+",text):
        return tuple(map(int,re.split(r"\s*[,;:]\s*",text)))
    sides=re.split(r"\s*(?:->|→|⟶|=)\s*",text)
    if len(sides)!=2:
        return None
    left=tuple(x.strip() for x in sides[0].split("+"))
    right=tuple(x.strip() for x in sides[1].split("+"))
    if len(left)!=left_count or len(left)+len(right)!=len(species):
        return None
    result=[]
    for s,t in zip(species,(*left,*right)):
        m=re.fullmatch(r"(?:(\d{1,7})\s*)?(.+)",t)
        if m is None or m[2].translate(_SUBS)!=s.translate(_SUBS):
            return None
        result.append(int(m[1] or 1))
    return tuple(result)


def match(question, choices):
    observed=observe(question)
    if observed is None:
        return None
    vector,species,left_count,trace=observed
    matches=[i for i,c in enumerate(choices) if _candidate(c,species,left_count)==vector]
    return (matches[0],"atom_conservation_nullspace",",".join(map(str,vector)),None,"integer-vector",trace) if len(matches)==1 else None
