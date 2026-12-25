# SPDX-License-Identifier: Apache-2.0
"""Exact atom-conservation and stoichiometric extent for declared reactions.

Only the supplied neutral species inventory is used. Atom balance does not
assert that an equation is physically achievable, predicts no new products,
and licenses stoichiometry only when a complete specified reaction is the
model. Charge/isotope, partial reactions and non-unique nullspaces are refused.
"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import reduce
from math import gcd,lcm
import re
from unicodedata import normalize

from .quantity_laws import _QTY,_number

_ELEMENTS=set(("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn "
 "Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm "
 "Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U "
 "Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og").split())
_TOKEN=re.compile(r"[A-Z][a-z]?|\d{1,3}|\(|\)")
_ARROW=r"\s*(?:->|→|=>|⇌)\s*"
_PHASE=re.compile(r"\s*\((?:s|l|g|aq)\)\Z")
_FORMULA=r"[A-Z][A-Za-z0-9()]{0,80}"


def atom_counts(formula):
    formula=normalize("NFKC",formula.strip())
    if not 1<=len(formula)<=80:
        return None
    tokens=_TOKEN.findall(formula)
    if "".join(tokens)!=formula or len(tokens)>60:
        return None
    i=0
    def group(depth):
        nonlocal i
        if depth>4:
            raise ValueError("nesting")
        counts=Counter()
        while i<len(tokens) and tokens[i]!=")":
            token=tokens[i];i+=1
            if token=="(":
                child=group(depth+1)
                if i>=len(tokens) or tokens[i]!=")" or not child:
                    raise ValueError("group")
                i+=1
            elif token in _ELEMENTS:
                child={token:1}
            else:
                raise ValueError("element")
            count=1
            if i<len(tokens) and tokens[i].isdigit():
                raw=tokens[i];i+=1
                if raw.startswith("0"):
                    raise ValueError("count")
                count=int(raw)
            counts.update({k:n*count for k,n in child.items()})
            if sum(counts.values())>10000:
                raise ValueError("bound")
        return counts
    try:
        out=group(0)
        return out if i==len(tokens) and out else None
    except ValueError:
        return None


@dataclass(frozen=True)
class Reaction:
    reactants:tuple[str,...]
    products:tuple[str,...]
    coefficients:tuple[int,...]
    elements:tuple[str,...]

    @property
    def species(self):
        return self.reactants+self.products


def _species(raw):
    name=_PHASE.sub("",raw.strip())
    m=re.fullmatch(rf"(?:(\d{{1,3}})\s*)?({_FORMULA})",name)
    if not m or (m[1] is not None and m[1].startswith("0")):
        return None
    formula=m[2]
    counts=atom_counts(formula)
    return (formula,counts,int(m[1]) if m[1] else 1) if counts else None


def balance(equation,*,require_balanced=False):
    """Find the sole positive primitive integer nullvector, if one exists."""
    sides=re.split(_ARROW,normalize("NFKC",equation.strip()))
    if len(sides)!=2:
        return None
    groups=[tuple(_species(x) for x in part.split("+")) for part in sides]
    if any(not g or len(g)>8 or any(x is None for x in g) for g in groups):
        return None
    reactants,products=groups
    allrows=reactants+products
    names=tuple(x[0] for x in allrows)
    if len(names)<2 or len(names)>12 or len(set(names))!=len(names):
        return None
    atoms=sorted({a for _,counts,_ in allrows for a in counts})
    signs=[1]*len(reactants)+[-1]*len(products)
    matrix=[[F(sign*counts.get(a,0)) for sign,(_,counts,_) in zip(signs,allrows)] for a in atoms]
    n=len(names)
    mat=[r[:] for r in matrix]
    pivot=[]
    rank=0
    # Rational row reduction, never choose an answer to define free variables.
    for c in range(n):
        k=next((r for r in range(rank,len(mat)) if mat[r][c]),None)
        if k is None:
            continue
        mat[rank],mat[k]=mat[k],mat[rank]
        divisor=mat[rank][c]
        mat[rank]=[x/divisor for x in mat[rank]]
        for r in range(len(mat)):
            if r!=rank and mat[r][c]:
                factor=mat[r][c]
                mat[r]=[x-factor*y for x,y in zip(mat[r],mat[rank])]
        pivot.append(c)
        rank+=1
    if rank!=n-1:
        return None
    free=next(c for c in range(n) if c not in pivot)
    coeff=[F(0)]*n
    coeff[free]=F(1)
    for i,p in enumerate(pivot):
        coeff[p]=-mat[i][free]
    if any(x<=0 for x in coeff):
        return None
    common=lcm(*(x.denominator for x in coeff))
    ints=[int(x*common) for x in coeff]
    factor=reduce(gcd,ints)
    ints=[x//factor for x in ints]
    if max(ints)>10000 or any(sum(x*y for x,y in zip(row,ints)) for row in matrix):
        return None
    if require_balanced:
        supplied=tuple(x[2] for x in allrows)
        if any(sum(x*y for x,y in zip(row,supplied)) for row in matrix):
            return None
    return Reaction(tuple(x[0] for x in reactants),tuple(x[0] for x in products),tuple(ints),tuple(atoms))


@dataclass(frozen=True)
class Finding:
    law:str
    value:tuple[int,...]|int|F|str
    kind:str
    trace:tuple[str,...]


def _mol(raw):
    m=_QTY.fullmatch(raw.strip())
    if not m or m["unit"] not in {"mol","mole","moles","mmol","micromol","umol","µmol","μmol"}:
        return None
    factor={"mmol":F("0.001"),"micromol":F("1e-6"),"umol":F("1e-6"),"µmol":F("1e-6"),"μmol":F("1e-6")}.get(m["unit"],F(1))
    value,rounding=_number(m["number"])
    return (value*factor,rounding*factor) if value>=0 else None


def observe(question):
    """Interpret exact balancing or complete-reaction molar requests."""
    q=normalize("NFKC",question.strip()).replace("\n"," ")
    if not 1<=len(q)<=1000 or re.search(r"\b(?:not|except|unless|reversible|uncertain|hypothetical)\b",q,re.I):
        return None
    reaction=None
    target=None
    if m:=re.fullmatch(r"(?:balance the reaction|balance the equation|balance)\s*:?\s*(.+?)\.\s*"
                       r"(?:what is|find|determine)\s+the\s+(?:smallest|lowest|minimal) (?:positive )?(?:whole-number|integer) "
                       r"coefficient of ("+_FORMULA+r")\s*[?.]?",q,re.I):
        reaction=balance(m[1]);target=m[2]
    elif m:=re.fullmatch(r"(?:find|determine|give|what are)\s+(?:the )?(?:smallest|lowest|minimal|primitive)\s+"
                         r"(?:positive )?(?:whole-number|integer)\s+coefficients\s+(?:in|for)\s+(?:the )?"
                         r"(?:reaction|equation)\s*:?\s*(.+?)\s*[?.]?",q,re.I):
        reaction=balance(m[1]);target="vector"
    if reaction is not None:
        trace=(f"species={','.join(reaction.species)}",f"elements={','.join(reaction.elements)}",
               f"primitive_positive_nullvector={','.join(map(str,reaction.coefficients))}",
               "each element atom inventory independently conserved")
        if target=="vector":
            return Finding("reaction_primitive_integer_balance",reaction.coefficients,"vector",trace)
        if target in reaction.species:
            return Finding("reaction_primitive_stoichiometric_coefficient",
                           reaction.coefficients[reaction.species.index(target)],"integer",trace)
        return None
    # Given a fully balanced equation, compare maximum reaction extent for
    # every supplied reactant. Require exactly one amount per reactant.
    m=re.fullmatch(r"(?:given|for)\s+(?:the )?balanced\s+(?:reaction|equation)\s*:?\s*(.+?)\.\s*"
                   r"(?:the )?(?:initial )?(?:amounts|reactant amounts)\s+(?:are|of reactants are)\s+(.+?)\.\s*"
                   r"(?:assuming (?:a complete reaction|complete consumption of the limiting reactant)\s*[,;]\s*)?"
                   r"(?:what is|find|calculate|determine)\s+(?:the )?(limiting reactant|maximum amount of "+_FORMULA+r" produced)\s*[?.]?",q,re.I)
    if m is None:
        return None
    reaction=balance(m[1],require_balanced=True)
    if reaction is None:
        return None
    amounts={}
    for part in re.split(r"\s*(?:,\s*(?:and\s+)?|\s+and\s+)\s*",m[2],flags=re.I):
        item=re.fullmatch(rf"({_FORMULA})\s*(?:=|:|is)\s*(.+)",part)
        if not item or item[1] not in reaction.reactants or item[1] in amounts or (qty:=_mol(item[2])) is None:
            return None
        amounts[item[1]]=qty[0]
    if set(amounts)!=set(reaction.reactants):
        return None
    extents={s:amounts[s]/reaction.coefficients[i] for i,s in enumerate(reaction.reactants)}
    extent=min(extents.values())
    limiting=tuple(s for s,e in extents.items() if e==extent)
    trace=(f"primitive_coefficients={reaction.coefficients}",
           *(f"{s}: amount={amounts[s]} mol; extent={extents[s]} mol" for s in reaction.reactants),
           f"maximum_extent={extent} mol")
    if m[3].casefold()=="limiting reactant":
        if len(limiting)!=1:
            return None
        return Finding("reaction_limiting_reactant",limiting[0],"species",trace)
    product=re.fullmatch(r"maximum amount of ("+_FORMULA+r") produced",m[3],re.I)[1]
    if product not in reaction.products:
        return None
    return Finding("reaction_maximum_product_amount",extent*reaction.coefficients[reaction.species.index(product)],
                   "amount",trace)


def find_reaction_stoichiometry(question,choices):
    if not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>256 for c in choices):
        return ()
    try:
        finding=observe(question)
        if finding is None:
            return ()
        matches=[]
        for i,choice in enumerate(choices):
            text=normalize("NFKC",choice.strip())
            if finding.kind=="integer":
                if not re.fullmatch(r"\d{1,5}",text):
                    return ()
                compatible=int(text)==finding.value
            elif finding.kind=="vector":
                if text.startswith("(") and text.endswith(")"):
                    text=text[1:-1].strip()
                vector=re.fullmatch(r"\s*(\d{1,5}(?:\s*[:,]\s*\d{1,5})+)\s*",text)
                if not vector:
                    return ()
                compatible=tuple(map(int,re.findall(r"\d+",vector[1])))==finding.value
            elif finding.kind=="species":
                if not atom_counts(text):
                    return ()
                compatible=text==finding.value
            else:
                qty=_mol(text)
                if qty is None:
                    return ()
                number,rounding=qty
                compatible=abs(number-finding.value)<=min(rounding,abs(finding.value)/50)
            if compatible:
                matches.append(i)
        if len(matches)!=1:
            return ()
        value=finding.value if finding.kind in {"species","vector"} else float(finding.value)
        return ((matches[0],finding.law,value,"mol" if finding.kind=="amount" else None,finding.trace),)
    except (ArithmeticError,ValueError,re.error):
        return ()
