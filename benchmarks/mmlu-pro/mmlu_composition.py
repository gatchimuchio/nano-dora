# SPDX-License-Identifier: Apache-2.0
"""Formal oxidation-number conservation and formula stoichiometry.

Only composition and arithmetic are evaluated. No reaction conditions or
synthesis guidance is produced. Unknown or exceptional valence is withheld.
"""
import re
from fractions import Fraction as F

_ELEMENTS=set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U".split())
_FIXED={"Li":1,"Na":1,"K":1,"Rb":1,"Cs":1,"Be":2,"Mg":2,"Ca":2,"Sr":2,"Ba":2,"Al":3,"F":-1}
_N= r"(?:[1-9]\d{0,2})"
_ELEMENT=r"[A-Z][a-z]?"

def _formula(s):
    s=s.strip().strip("$")
    s=re.sub(r"\\(?:mathrm|text)\{([^{}]+)\}",r"\1",s)
    s=s.replace(" ","")
    # Explicit caret charge avoids ambiguity between count and charge.
    charge=0
    m=re.search(r"\^\{?(\d{0,2})([+-])\}?$",s)
    if m:
        charge=(int(m[1]) if m[1] else 1)*(1 if m[2]=="+" else -1)
        s=s[:m.start()]
    if not s or len(s)>120:return None
    # Preserve braces strictly; whole expression must be atom/parenthesis grammar.
    s=re.sub(r"_\{([1-9]\d{0,2})\}",r"\1",s)
    s=re.sub(r"_([1-9]\d{0,2})",r"\1",s)
    if "{" in s or "}" in s:return None
    tokens=re.findall(r"[A-Z][a-z]?|[1-9]\d{0,2}|[()]",s)
    if "".join(tokens)!=s:return None
    stack=[{}]
    i=0
    def consume_count():
        nonlocal i
        if i<len(tokens) and tokens[i].isdigit():
            n=int(tokens[i]);i+=1;return n
        return 1
    while i<len(tokens):
        t=tokens[i];i+=1
        if t=="(":
            if len(stack)>3:return None
            stack.append({})
        elif t==")":
            if len(stack)==1 or not stack[-1]:return None
            group=stack.pop();mult=consume_count()
            for e,n in group.items():stack[-1][e]=stack[-1].get(e,0)+mult*n
        elif t in _ELEMENTS:
            n=consume_count();stack[-1][t]=stack[-1].get(t,0)+n
        else:return None
    if len(stack)!=1 or not stack[0] or sum(stack[0].values())>10000:return None
    return stack[0],charge

def _pick(c,rule,trace,value):
    def parse(s):
        s=s.strip().replace("−","-").strip("$")
        if re.fullmatch(r"[+-]?\d{1,5}(?:/\d{1,5})?",s):
            return F(s)
        if re.fullmatch(r"\d{1,2}[+-]",s):
            return F(s[-1]+s[:-1])
    try:
        hits=[i for i,s in enumerate(c) if parse(s)==value]
    except (ValueError,ArithmeticError):return None
    if len(hits)==1:return hits[0],"composition_"+rule,trace,str(value)

def infer(question,choices):
    if not isinstance(question,str) or len(question)>1024 or not 2<=len(choices)<=26:return None
    q=" ".join(question.split()).rstrip("?.:")
    m=re.fullmatch(r"(?i:(?:what is|determine|find|calculate) (?:the )?(average )?oxidation (?:number|state) of) ([A-Z][a-z]?) (?i:in) (.+)",q)
    if m:
        avg,target,raw=m.groups()
        parsed=_formula(raw)
        if parsed is None:return None
        counts,charge=parsed
        if target not in counts:return None
        if len(counts)==1:
            if charge==0:return _pick(choices,"elemental","elemental substance, oxidation number zero",F(0))
            if counts[target]==1:return _pick(choices,"monatomic","monatomic ion: oxidation number equals charge",F(charge))
            return None
        if counts[target]>1 and not avg:return None
        # Ambiguous peroxide/superoxide and oxygen-fluorine compounds:
        # only allow oxygen with one atom, or explicitly known oxoanions
        # containing one central atom with no other non-fixed elements.
        other=_FIXED.copy()
        if "H" in counts:
            if set(counts)-{"H"} <= set(_FIXED)-{"F","Al"}:
                other["H"]=-1
            elif set(counts)&{"C","N","O","S","P","Cl","Br","I","F"}:
                other["H"]=1
            else:return None
        if "O" in counts and target!="O":
            if "F" in counts:return None
            central=set(counts)-set(other)-{"O"}
            if counts["O"]!=1 and not (central=={target} and target in {"N","S","P","Cl","Br","I","Cr","Mn"} and counts[target]==1 and charge<0):
                return None
            other["O"]=-2
        if any(e!=target and e not in other for e in counts):return None
        total=sum(n*other[e] for e,n in counts.items() if e!=target)
        v=F(charge-total,counts[target])
        if not -8<=v<=8:return None
        if target in other and v!=other[target]:return None
        return _pick(choices,"oxidation",f"sum of formal oxidation numbers equals charge {charge}; counts={sorted(counts.items())}; known contribution={total}",v)
    m=re.fullmatch(r"(?i:how many (?:atoms of) )([A-Z][a-z]?)(?i: (?:are present|are there) in (?:one |a )?(?:formula unit|molecule) of )(.+)",q)
    if m:
        parsed=_formula(m[2])
        if parsed is not None and m[1] in _ELEMENTS:
            counts,charge=parsed
            return _pick(choices,"atom_count",f"expand formula groups: {sorted(counts.items())}",F(counts.get(m[1],0)))
    m=re.fullmatch(r"(?i:how many (?:total )?atoms (?:are present|are there) in (?:one |a )?(?:formula unit|molecule) of )(.+)",q)
    if m:
        parsed=_formula(m[1])
        if parsed is not None:
            counts,charge=parsed
            return _pick(choices,"total_atoms",f"sum expanded atom counts {sorted(counts.items())}",F(sum(counts.values())))
