# SPDX-License-Identifier: Apache-2.0
"""R44: independent finite deductive model operations.

Every accepted input supplies all premises or a complete finite model.  The
reader never reads external labels, dataset identifiers or other questions.
Categorical existential witnesses, propositional truth models, bijective
arrangements and closed random experiments are distinct model types.
No result is inferred from a missing observation or inconsistent premises.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import re


def _norm(x):
    if not isinstance(x, str):
        raise ValueError("text required")
    return " ".join(x.casefold().strip().split())


def _parts(question):
    if not isinstance(question, str) or not 5 <= len(question) <= 6000 or not question.strip().endswith("?"):
        raise ValueError("complete request required")
    a=tuple(x.strip(" .;?") for x in re.split(r"(?<=[.;])\s+|\n+", question.strip()) if x.strip())
    if not 2 <= len(a) <= 49 or any(not x or len(x)>800 for x in a):
        raise ValueError("incomplete or oversized premises")
    return a[:-1],_norm(a[-1])


def _entity(x):
    s=_norm(x).removeprefix("the ")
    if not re.fullmatch(r"[a-z0-9][a-z0-9 _'-]{0,79}",s) or re.search(r"\b(?:and|or|not|neither|nor|except|unless|unknown)\b",s):
        raise ValueError("ambiguous entity")
    return s


def _list(x):
    # A complete list, with an optional Oxford comma and final conjunction.
    s=re.sub(r",?\s+and\s+",",",x.strip(),flags=re.I)
    values=tuple(_entity(i) for i in s.split(","))
    if not 1 <= len(values) <= 12 or len(set(values)) != len(values):
        raise ValueError("distinct complete list required")
    return values


def _number(x):
    s=_norm(x)
    if re.fullmatch(r"[+-]?\d{1,12}(?:\.\d{1,12})?",s):
        return Fraction(s)
    m=re.fullmatch(r"([+-]?\d{1,12})\s*/\s*([1-9]\d{0,11})",s)
    if m:
        return Fraction(int(m[1]),int(m[2]))
    m=re.fullmatch(r"([+-]?\d{1,12}(?:\.\d{1,12})?)\s*(?:%|percent)",s)
    if m:
        return Fraction(m[1])/100
    raise ValueError("not an exact number")


def _count(x):
    s=_norm(x)
    if not re.fullmatch(r"\d{1,12}",s):raise ValueError("integer count required")
    return int(s)


def _match_values(choices, value, decoder):
    matches=[i for i,c in enumerate(choices) if decoder(c)==value]
    return matches


def _one(choices, matches, rule, trace, value):
    if len(matches) != 1:
        return None
    return matches[0],"r44_finite_"+rule,trace,str(value)


_MODES=(
    ("must_true", r"which(?: of the following)? (?:statement|conclusion|proposition|claim|option|assertion)?\s*(?:is necessarily true|must be true|is logically entailed|necessarily follows|follows logically|logically follows|can be logically deduced|must logically follow|follows from (?:the )?(?:given )?premises|is a valid conclusion)"),
    ("must_false",r"which(?: of the following)? (?:statement|conclusion|proposition|claim|option|assertion)?\s*(?:is necessarily false|must be false|cannot be true|is contradicted by the premises|is inconsistent with (?:the )?(?:given )?premises)"),
    ("may_true",r"which(?: of the following)? (?:statement|conclusion|proposition|claim|option|assertion)?\s*(?:could be true|can be true|is possible|is consistent with (?:the )?(?:given )?premises)"),
    ("may_false",r"which(?: of the following)? (?:statement|conclusion|proposition|claim|option|assertion)?\s*(?:could be false|can be false|need not be true|is not necessarily true)"),
    ("undetermined",r"which(?: of the following)? (?:statement|conclusion|proposition|claim|option|assertion)?\s*(?:can neither be established nor ruled out|is neither entailed nor contradicted|has an undetermined truth value)"),
)


def _mode(q):
    for mode,pattern in _MODES:
        if re.fullmatch(pattern,q):
            return mode
    return None


def _qualifies(t,f,mode):
    # t/f respectively mean there exists an admissible model making true/false.
    if mode=="must_true":return t and not f
    if mode=="must_false":return f and not t
    if mode=="may_true":return t
    if mode=="may_false":return f
    if mode=="undetermined":return t and f
    raise ValueError("unknown model query")


# -----------------------------------------------------------------------
# Categorical first-order unary logic.  A domain may have zero instances
# of a named class unless an existential premise requires a witness.
# A type is one assignment of unary class membership to a generic object.

def _class_expr(s,depth=0):
    s=re.sub(r"^(?:the|an|a) ","",_norm(s))
    if depth>6:
        raise ValueError("class expression too deep")
    if m:=re.fullmatch(r"both (.+) and (.+)",s):
        return ("and",_class_expr(m[1],depth+1),_class_expr(m[2],depth+1))
    if m:=re.fullmatch(r"either (.+) or (.+)",s):
        return ("or",_class_expr(m[1],depth+1),_class_expr(m[2],depth+1))
    if s.startswith("not "):
        return ("not",_class_expr(s[4:],depth+1))
    return ("atom",_entity(s))


def _categorical(s):
    s=_norm(s).strip(".")
    # Quantifier, subject and predicate are retained, rather than lexical overlap.
    # Universal negation is disjointness, while a negative existential is a witness.
    if m:=re.fullmatch(r"(all|every|each|no|some|at least one|not all|not every|not each) (.+?) (?:are|is) (.+)",s):
        quant,subject,predicate=m.groups()
        a,b=_class_expr(subject),_class_expr(predicate)
        if quant=="no":
            return ("all",a,("not",b))
        if quant in ("not all","not every","not each"):
            return ("some",a,("not",b))
        return ("some" if quant in ("some","at least one") else "all",a,b)
    if m:=re.fullmatch(r"only (.+?) (?:are|is) (.+)",s):
        return ("all",_class_expr(m[2]),_class_expr(m[1]))
    if m:=re.fullmatch(r"there (?:exists|exist) at least one (.+?) (?:that is|which is|who is) (.+)",s):
        return ("some",_class_expr(m[1]),_class_expr(m[2]))
    raise ValueError("not a categorical premise")


def _neg_cat(c):
    return ("some" if c[0]=="all" else "all",c[1],("not",c[2]))


def _atoms(e):
    if e[0]=="atom":
        return {e[1]}
    if e[0] in {"all","some","not","and","or","xor","implies","iff"}:
        return set().union(*(_atoms(x) for x in e[1:]))
    if e[0]=="card":
        return set().union(*(_atoms(x) for x in e[3]))
    if e[0]=="lit":
        return set()
    raise ValueError("not a logical expression")


def _eval(e,assignment):
    op=e[0]
    if op=="atom":return assignment[e[1]]
    if op=="lit":return e[1]
    if op=="not":return not _eval(e[1],assignment)
    if op=="card":
        n=sum(_eval(a,assignment) for a in e[3])
        return {"exactly":n==e[2],"at least":n>=e[2],"at most":n<=e[2]}[e[1]]
    a,b=_eval(e[1],assignment),_eval(e[2],assignment)
    return {"and":a and b,"or":a or b,"xor":a!=b,
            "implies":not a or b,"iff":a==b}[op]


def _sat_cat(clauses,terms):
    # All universal restrictions must hold for every possible witness type.
    # Every required existential needs at least one such type; these witnesses
    # can inhabit distinct objects. Domain non-emptiness is separately checked.
    universals=[(a,b) for q,a,b in clauses if q=="all"]
    existentials=[(a,b) for q,a,b in clauses if q=="some"]
    types=[]
    for bits in product((False,True),repeat=len(terms)):
        model=dict(zip(terms,bits))
        if all(not _eval(a,model) or _eval(b,model) for a,b in universals):
            types.append(model)
    return bool(types) and all(any(_eval(a,m) and _eval(b,m) for m in types) for a,b in existentials)


def _cat_reader(parts,q,choices,numeric_only):
    if numeric_only or not _mode(q):
        return None
    # Explicit premise labels are optional. A non-categorical premise is not
    # discarded, and no inference is attempted on partially parsed input.
    clauses=tuple(_categorical(re.sub(r"^(?:premise\s+[1-9][0-9]?\s*:\s*)","",s,flags=re.I)) for s in parts)
    terms=sorted(set().union(*(_atoms(a) for a in clauses)))
    if not 1 <= len(terms) <= 10 or not _sat_cat(clauses,terms):
        return None
    opts=tuple(_categorical(c) for c in choices)
    if any(not _atoms(c)<=set(terms) for c in opts) or len(set(opts))!=len(opts):
        return None
    possibilities=[(_sat_cat(clauses+(c,),terms),_sat_cat(clauses+(_neg_cat(c),),terms)) for c in opts]
    mode=_mode(q)
    matches=[i for i,(t,f) in enumerate(possibilities) if _qualifies(t,f,mode)]
    if len(matches)!=1:
        return None
    i=matches[0]
    return _one(choices,matches,"categorical_"+mode,
                f"{len(clauses)} premises; {len(terms)} classes; admissible witness types; no existential import",repr(opts[i]))


# -----------------------------------------------------------------------
# Propositional deduction via exhaustive assignments, independent of answers.

_P_ATOM=re.compile(r"(?:[A-Z][A-Z0-9_]{0,11}|[a-z][a-z0-9 _'-]{1,100})\Z",re.I)

def _formula(s,domain=None,depth=0):
    if depth>10:raise ValueError("formula too deep")
    s=_norm(s).strip(".")
    if s.startswith("(") and s.endswith(")") and "(" not in s[1:-1] and ")" not in s[1:-1]:
        s=s[1:-1].strip()
    # Explicit syntax; distinct ambiguous mixed operators are not guessed.
    def rec(x):return _formula(x,domain,depth+1)
    if m:=re.fullmatch(r"if (.+?)(?:, then | then |, )(.+)",s):
        return ("implies",rec(m[1]),rec(m[2]))
    if m:=re.fullmatch(r"(.+?) (?:if and only if|iff|is logically equivalent to) (.+)",s):
        return ("iff",rec(m[1]),rec(m[2]))
    if m:=re.fullmatch(r"(.+?) (?:only if|implies|is sufficient for) (.+)",s):
        return ("implies",rec(m[1]),rec(m[2]))
    if m:=re.fullmatch(r"(.+?) (?:if|is necessary for) (.+)",s):
        return ("implies",rec(m[2]),rec(m[1]))
    if m:=re.fullmatch(r"(exactly|at least|at most) (\d{1,2}) of (.+?) (?:is|are) true",s):
        members=tuple(rec(x) for x in _list(m[3])); n=int(m[2])
        if not 0<=n<=len(members) or len(set(members))!=len(members):
            raise ValueError("invalid cardinality")
        return ("card",m[1],n,members)
    if m:=re.fullmatch(r"(?:either )?(.+?) or (.+?),? but not both",s):
        return ("xor",rec(m[1]),rec(m[2].rstrip(",")))
    if m:=re.fullmatch(r"neither (.+?) nor (.+)",s):
        return ("not",("or",rec(m[1]),rec(m[2])))
    if m:=re.fullmatch(r"not both (.+?) and (.+)",s):
        return ("not",("and",rec(m[1]),rec(m[2])))
    if m:=re.fullmatch(r"both (.+?) and (.+)",s):
        return ("and",rec(m[1]),rec(m[2]))
    if m:=re.fullmatch(r"either (.+?) or (.+?),? or both",s):
        return ("or",rec(m[1]),rec(m[2].rstrip(",")))
    if s.startswith("either "):raise ValueError("ambiguous natural either/or")
    if " and " in s and " or " in s:
        raise ValueError("ambiguous mixed connectives")
    if m:=re.fullmatch(r"(.+?) and (.+)",s):
        return ("and",rec(m[1]),rec(m[2]))
    if m:=re.fullmatch(r"(.+?) or (.+)",s):
        return ("or",rec(m[1]),rec(m[2]))
    if s.startswith("it is not the case that "):return ("not",rec(s[24:]))
    if s.startswith("not "):return ("not",rec(s[4:]))
    if m:=re.fullmatch(r"(.+?) (?:is|are) (true|false)",s):
        a=rec(m[1])
        return a if m[2]=="true" else ("not",a)
    if m:=re.fullmatch(r"(.+? (?:is|are|was|were|does|do|did|has|have|had)) not (.+)",s):
        return ("not",rec(m[1]+" "+m[2]))
    if s=="true":return ("lit",True)
    if s=="false":return ("lit",False)
    if not _P_ATOM.fullmatch(s) or re.search(r"\b(?:if|then|only|either|neither|nor|unless|not|some|all|every|each|possibly|probably|may|might|must|can|could)\b",s):
        raise ValueError("unrecognized proposition")
    if domain is not None and s not in domain:
        raise ValueError("proposition outside declared universe")
    # Without a declared domain, require a grammatical finite copular/verb
    # sentence or a simple one-letter symbolic variable. No fuzzy atom aliases.
    if domain is None and not (re.fullmatch(r"[a-z][0-9]?",s) or re.fullmatch(r".+ (?:is|are|was|were|has|have|does|do|did) .+",s)):
        raise ValueError("untyped free proposition")
    return ("atom",s)


def _prop_reader(parts,q,choices,numeric_only):
    domain=None
    p=[re.sub(r"^(?:premise\s+[1-9][0-9]?\s*:\s*)","",x,flags=re.I) for x in parts]
    # A declared variable list closes the assignment domain for counting.
    if m:=re.fullmatch(r"(?:the (?:propositions|propositional variables|boolean variables) are|let) (.+?)(?: be (?:propositions|propositional variables|boolean variables))?",_norm(p[0])):
        domain=frozenset(_list(m[1]))
        p=p[1:]
    if not p: return None
    # Distinguish this reader from categorical grammar and ordinary simple
    # records: require a formal connective or explicit variable declaration.
    if domain is None and not any(re.search(r"\b(?:if|then|iff|implies|sufficient|necessary|neither|either|both|and|or|not)\b",s,re.I) for s in p):
        return None
    premises=tuple(_formula(s,domain) for s in p)
    terms=sorted(set().union(*(_atoms(a) for a in premises)) if domain is None else domain)
    if not 1<=len(terms)<=12:return None
    models=[dict(zip(terms,bits)) for bits in product((False,True),repeat=len(terms))]
    models=[m for m in models if all(_eval(a,m) for a in premises)]
    if not models:return None
    trace=f"{len(premises)} propositional premises; {len(terms)} variables; {len(models)} satisfying assignments"
    if re.fullmatch(r"how many (?:truth assignments|assignments|satisfying assignments|models) (?:satisfy|are consistent with) (?:all )?(?:the )?(?:given )?(?:premises|conditions|formulas|constraints)",q):
        if domain is None:return None
        return _one(choices,_match_values(choices,len(models),_count),"propositional_model_count",trace,len(models))
    if numeric_only:return None
    if m:=re.fullmatch(r"what is the truth value of (.+)",q):
        f=_formula(m[1],domain)
        if not _atoms(f)<=set(terms):return None
        outcomes={_eval(f,m) for m in models}
        value="undetermined" if len(outcomes)==2 else "true" if True in outcomes else "false"
        aliases={"true":"true","false":"false","undetermined":"undetermined","unknown":"undetermined","cannot be determined":"undetermined"}
        if any(_norm(c) not in aliases for c in choices):return None
        return _one(choices,_match_values(choices,value,lambda c:aliases[_norm(c)]),"propositional_truth_value",trace,value)
    mode=_mode(q)
    if mode is None:return None
    opts=tuple(_formula(c,domain) for c in choices)
    if any(not _atoms(c)<=set(terms) for c in opts) or len(set(opts))!=len(opts):return None
    outcomes=[{_eval(c,m) for m in models} for c in opts]
    matches=[i for i,s in enumerate(outcomes) if _qualifies(True in s,False in s,mode)]
    if len(matches)!=1:return None
    return _one(choices,matches,"propositional_"+mode,trace,repr(opts[matches[0]]))


# -----------------------------------------------------------------------
# Exact finite all-different arrangement/position constraint satisfaction.

def _position(s,n):
    s=_norm(s)
    words={"first":1,"last":n,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,"seventh":7,"eighth":8}
    if s in words:v=words[s]
    elif re.fullmatch(r"\d{1,2}",s):v=int(s)
    else:raise ValueError("invalid position")
    if not 1<=v<=n:raise ValueError("position outside arrangement")
    return v


def _arr_constraint(s,entities,oriented=False):
    s=_norm(s).strip("."); n=len(entities)
    def ent(x):
        a=_entity(x)
        if a not in entities:raise ValueError("unknown arranged item")
        return a
    if m:=re.fullmatch(r"(.+?) (?:is|stands|sits|comes|appears) (not )?(?:at |in )?(?:position )?(first|last|second|third|fourth|fifth|sixth|seventh|eighth|\d{1,2})",s):
        return ("not_pos" if m[2] else "pos",ent(m[1]),_position(m[3],n))
    if m:=re.fullmatch(r"(.+?) (?:occupies|does not occupy) position (\d{1,2})",s):
        return ("not_pos" if " does not occupy " in s else "pos",ent(m[1]),_position(m[2],n))
    if m:=re.fullmatch(r"(.+?) (?:is|stands|sits|comes|appears) (not )?(immediately )?(before|after|to the left of|to the right of) (.+)",s):
        a,b=ent(m[1]),ent(m[5]);
        if "left" in m[4] or "right" in m[4]:
            if not oriented:raise ValueError("no left-to-right orientation")
        op="before" if m[4] in {"before","to the left of"} else "after"
        return (("not_" if m[2] else "")+("adj_" if m[3] else "")+op,a,b)
    if m:=re.fullmatch(r"(.+?) (?:is|stands|sits|appears) (not )?(?:next to|adjacent to|beside) (.+)",s):
        return ("not_adjacent" if m[2] else "adjacent",ent(m[1]),ent(m[3]))
    if m:=re.fullmatch(r"(.+?) (?:is|stands|sits|comes|appears) exactly (\d{1,2}) positions? (before|after) (.+)",s):
        return ("offset",ent(m[1]),ent(m[4]),int(m[2])*(-1 if m[3]=="before" else 1))
    if m:=re.fullmatch(r"(?:there (?:is|are) )?(?:exactly )?(\d{1,2}) (?:people|items|objects|positions) between (.+?) and (.+)",s):
        return ("gap",ent(m[2]),ent(m[3]),int(m[1])+1)
    if m:=re.fullmatch(r"(.+?) (?:is|stands|sits|comes|appears) strictly between (.+?) and (.+)",s):
        return ("between",ent(m[1]),ent(m[2]),ent(m[3]))
    raise ValueError("unsupported arrangement constraint")


def _arr_holds(c,p):
    op=c[0]
    if op in {"pos","not_pos"}:return (p[c[1]]==c[2]) == (op=="pos")
    neg=op.startswith("not_")
    op=op.removeprefix("not_"); a,b=p[c[1]],p[c[2]]
    if op=="before":yes=a<b
    elif op=="after":yes=a>b
    elif op=="adj_before":yes=a+1==b
    elif op=="adj_after":yes=a==b+1
    elif op=="adjacent":yes=abs(a-b)==1
    elif op=="offset":yes=a-b==c[3]
    elif op=="gap":yes=abs(a-b)==c[3]
    elif op=="between":yes=min(b,p[c[3]])<a<max(b,p[c[3]])
    else:raise ValueError("unknown arrangement relation")
    return not yes if neg else yes


def _arr_reader(parts,q,choices,numeric_only):
    m=re.fullmatch(r"(.+?) (?:occupy|are assigned to) (?:the )?distinct positions (?:1|one) (?:through|to) (\d{1,2})",_norm(parts[0]))
    oriented=False
    if m:
        members=_list(m[1])
        if int(m[2])!=len(members):return None
    else:
        m=re.fullmatch(r"(.+?) are arranged in a (?:single )?(?:row|line|sequence) (?:from left to right|from first to last)",_norm(parts[0]))
        if not m:return None
        members=_list(m[1]); oriented="left to right" in m[0]
    if not 2<=len(members)<=8:return None
    constraints=tuple(_arr_constraint(s,members,oriented) for s in parts[1:])
    if not constraints:return None
    models=[]
    for order in permutations(members):
        pos={item:i+1 for i,item in enumerate(order)}
        if all(_arr_holds(c,pos) for c in constraints):models.append(pos)
    if not models:return None
    trace=f"{len(members)} distinct slots and items; {len(constraints)} explicit constraints; {len(models)} admissible permutations"
    if re.fullmatch(r"how many (?:valid |possible |admissible )?(?:arrangements|orders|permutations) (?:are (?:possible|consistent with the constraints)|satisfy (?:all )?(?:the )?(?:given )?constraints)",q):
        return _one(choices,_match_values(choices,len(models),_count),"arrangement_model_count",trace,len(models))
    if m:=re.fullmatch(r"what (?:position|slot) (?:does|must) (.+?) (?:occupy|be in)",q):
        a=_entity(m[1])
        if a not in members:return None
        vals={p[a] for p in models}
        if len(vals)!=1:return None
        v=next(iter(vals))
        return _one(choices,_match_values(choices,v,_count),"arrangement_fixed_position",trace,v)
    if numeric_only:return None
    if m:=re.fullmatch(r"(?:who|which (?:person|item|object)) (?:is|must be|occupies) (?:at |in )?(?:position )?(first|last|second|third|fourth|fifth|sixth|seventh|eighth|\d{1,2})",q):
        position=_position(m[1],len(members))
        values={a for p in models for a in members if p[a]==position}
        if len(values)!=1:return None
        v=next(iter(values))
        return _one(choices,_match_values(choices,v,_entity),"arrangement_fixed_item",trace,v)
    if m:=re.fullmatch(r"which(?: of the following)? (?:arrangement|order|sequence) (?:is (possible|impossible|consistent|inconsistent)(?: with (?:the )?constraints)?|(?:can|cannot) occur)",q):
        positive=m[1] not in {"impossible","inconsistent"} and "cannot occur" not in q
        options=tuple(_list(c.replace(" -> ",",").replace(" < ",",")) for c in choices)
        if any(set(a)!=set(members) or len(a)!=len(members) for a in options) or len(set(options))!=len(options):
            return None
        matches=[i for i,order in enumerate(options) if all(_arr_holds(c,{item:j+1 for j,item in enumerate(order)}) for c in constraints)==positive]
        if len(matches)!=1:return None
        return _one(choices,matches,"arrangement_"+("possible" if positive else "impossible"),trace,repr(options[matches[0]]))
    mode=_mode(q)
    if mode:
        opts=tuple(_arr_constraint(c,members,oriented) for c in choices)
        if len(set(opts))!=len(opts):return None
        outcomes=[{_arr_holds(c,m) for m in models} for c in opts]
        matches=[i for i,values in enumerate(outcomes) if _qualifies(True in values,False in values,mode)]
        if len(matches)!=1:return None
        return _one(choices,matches,"arrangement_"+mode,trace,repr(opts[matches[0]]))
    return None


# -----------------------------------------------------------------------
# Closed multicolour uniform sampling (ordered draws).
# A dynamic path mass uses rational arithmetic, with separate semantics for
# replacement and depletion. Event selection is independent of the candidates.

def _inventory(s):
    m=re.fullmatch(r"(?:an? |the )?(?:urn|bag|box|container) contains (.+)",_norm(s))
    if not m:raise ValueError("no explicit inventory")
    text=re.sub(r",?\s+and\s+",",",m[1]); rows={}
    for row in text.split(","):
        a=re.fullmatch(r"\s*(\d{1,3}) ([a-z][a-z0-9 -]{0,39}) (balls?|tokens?|marbles?)\s*",row)
        if not a:raise ValueError("unknown inventory row")
        color=_entity(a[2]); count=int(a[1])
        if color in rows or count<1:raise ValueError("ambiguous inventory")
        rows[color]=(count,a[3].rstrip("s"))
    if not 2<=len(rows)<=6 or len({row[1] for row in rows.values()})!=1 or sum(v[0] for v in rows.values())>500:
        raise ValueError("incomplete or oversized inventory")
    return {k:v[0] for k,v in rows.items()}, next(iter(rows.values()))[1]


def _event(q,colors,draws,item):
    m=re.fullmatch(r"what is the probability (?:of |that )(.+)",q)
    if not m:raise ValueError("not a closed random event")
    s=m[1]
    if any(a.rstrip("s")!=item for a in re.findall(r"\b(?:balls?|tokens?|marbles?)\b",s)):raise ValueError("event item differs from inventory")
    if s in {"all draws have the same color","all drawn balls have the same color","drawing all balls of the same color","drawing balls all of the same color"}:
        return "all_same",lambda path:len(set(path))==1
    if s in {"all draws have different colors","all drawn balls have different colors","drawing balls all of different colors"}:
        return "all_distinct",lambda path:len(set(path))==draws
    if m:=re.fullmatch(r"(?:drawing )?no ([a-z][a-z0-9 -]*?)(?: balls?| tokens?| marbles?)",s):
        color=_entity(m[1])
        if color not in colors:raise ValueError("unknown event color")
        return "count_none",lambda path:path.count(color)==0
    if m:=re.fullmatch(r"(?:all draws are|all drawn (?:balls?|tokens?|marbles?) are|every draw is|drawing only) (.+?)(?: balls?| tokens?| marbles?)?",s):
        color=_entity(m[1])
        if color not in colors:raise ValueError("unknown event color")
        return "count_all",lambda path:path.count(color)==draws
    if m:=re.fullmatch(r"(?:drawing )?exactly (\d{1,2}) (.+?) (?:balls?|tokens?|marbles?) and (\d{1,2}) (.+?) (?:balls?|tokens?|marbles?)",s):
        i,j=int(m[1]),int(m[3]); a,b=_entity(m[2]),_entity(m[4])
        if a not in colors or b not in colors or a==b or i+j>draws:raise ValueError("invalid joint event")
        return "joint_count",lambda path:path.count(a)==i and path.count(b)==j
    if m:=re.fullmatch(r"(?:drawing )?(exactly|at least|at most) (\d{1,2}) (.+?)(?: balls?| tokens?| marbles?)",s):
        op,k,color=m[1],int(m[2]),_entity(m[3])
        if color not in colors or k>draws:raise ValueError("invalid count event")
        return "count_"+op.replace(" ","_"),lambda path:{"exactly":path.count(color)==k,"at least":path.count(color)>=k,"at most":path.count(color)<=k}[op]
    if m:=re.fullmatch(r"the (first|last) draw is (.+)",s):
        color=_entity(m[2])
        if color not in colors:raise ValueError("unknown event color")
        i=0 if m[1]=="first" else -1
        return "ordered_position",lambda path:path[i]==color
    if m:=re.fullmatch(r"(?:drawing|draws have colors) (.+) in that order",s):
        sequence=tuple(_entity(x) for x in re.sub(r",?\s+and\s+",",",m[1]).split(","))
        if len(sequence)!=draws or any(c not in colors for c in sequence):raise ValueError("invalid ordered sequence")
        return "ordered_pattern",lambda path:tuple(path)==sequence
    raise ValueError("unsupported random event")


def _sampling_reader(parts,q,choices,numeric_only):
    if len(parts)!=2:return None
    inventory,item=_inventory(parts[0])
    # The experiment must state equal likelihood and replacement policy.
    m=re.fullmatch(r"(\d{1,2}) (balls?|tokens?|marbles?) (?:are|is) drawn (?:uniformly(?: at random)?|at random) (with|without) replacement",_norm(parts[1]))
    if not m:
        m=re.fullmatch(r"draw (\d{1,2}) (balls?|tokens?|marbles?) (?:uniformly(?: at random)?|at random) (with|without) replacement",_norm(parts[1]))
    if not m:return None
    if m[2].rstrip("s")!=item:return None
    n=int(m[1]); replace=m[3]=="with"; total=sum(inventory.values()); colors=tuple(sorted(inventory))
    if not 1<=n<=8 or len(colors)**n>200000 or not replace and n>total:return None
    mode,event=_event(q,colors,n,item)
    mass=Fraction(0); total_mass=Fraction(0)
    for path in product(colors,repeat=n):
        counts=inventory.copy(); weight=Fraction(1); remaining=total
        for draw in path:
            if counts[draw]==0:
                weight=Fraction(0);break
            weight*=Fraction(counts[draw],remaining)
            if not replace:
                counts[draw]-=1;remaining-=1
        total_mass+=weight
        if event(path):mass+=weight
    if total_mass!=1:return None
    trace=f"closed inventory {tuple(sorted(inventory.items()))!r}; {n} ordered equiprobable item draws; replacement={replace}; exact mass={mass}"
    return _one(choices,_match_values(choices,mass,_number),"sampling_"+mode,trace,mass)


_READERS=(_cat_reader,_prop_reader,_arr_reader,_sampling_reader)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26 or any(not isinstance(c,str) or not 1<=len(c)<=400 for c in choices):
        return None
    if len(set(map(_norm,choices)))!=len(choices):return None
    try:parts,q=_parts(question)
    except (ValueError,TypeError):return None
    results=[]
    for reader in _READERS:
        try:proof=reader(parts,q,tuple(choices),numeric_only)
        except (ValueError,TypeError,ArithmeticError,KeyError,IndexError,RecursionError,re.error):continue
        if proof is not None:results.append(proof)
    if not results or len({r[0] for r in results})!=1:return None
    return results[0]
