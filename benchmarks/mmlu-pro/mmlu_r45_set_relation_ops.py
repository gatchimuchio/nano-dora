# SPDX-License-Identifier: Apache-2.0
"""Closed named sets, explicit binary relations and finite function operations."""
from fractions import Fraction
from itertools import product,combinations
import re
from mmlu_r45_ops_common import answer, distinct_names, pair_set, safe_infer, symbol
V=r"([a-z][a-z0-9_]{0,23})"

class Ledger:
    def __init__(self,U,sets,rel):
        self.U=U;self.sets=sets;self.rel=rel
        self.trace=f"closed universe={sorted(U)}; sets={[(k,sorted(v)) for k,v in sorted(sets.items())]}; relations={[(k,sorted(a),sorted(b),sorted(p)) for k,(a,b,p) in sorted(rel.items())]}"
    def st(self,name):
        if name=="universe":return self.U
        return self.sets[name]
    def rt(self,name):return self.rel[name]

def parse(parts):
    if not (m:=re.fullmatch(r"(?:the )?(?:complete )?universe is:? (.+)",parts[0])):return None
    U=frozenset(distinct_names(m[1],empty=True,limit=40));sets={};rels={}
    # Read named subsets first, then domain-constrained relation declarations.
    rparts=[]
    for p in parts[1:]:
        if z:=re.fullmatch(r"set "+V+r" (?:is:|is|=) (.+)",p):
            k,a=z.groups();v=frozenset(distinct_names(a,empty=True,limit=40))
            if k=="universe" or k in sets or not v<=U:return None
            sets[k]=v
        elif p.startswith("relation "):rparts.append(p)
        else:return None
    def st(k):return U if k=="universe" else sets[k]
    for p in rparts:
        if z:=re.fullmatch(r"relation "+V+" on "+V+r" (?:is:|is|=) (.+)",p):
            k,a,s=z.groups();A=B=st(a)
        elif z:=re.fullmatch(r"relation "+V+" from "+V+" to "+V+r" (?:is:|is|=) (.+)",p):
            k,a,b,s=z.groups();A=st(a);B=st(b)
        elif z:=re.fullmatch(r"relation "+V+r" (?:is:|is|=) (.+)",p):
            k,s=z.groups();A=B=U
        else:return None
        if k in rels or k in sets or k=="universe":return None
        P=pair_set(s)
        if any(x not in A or y not in B for x,y in P):return None
        rels[k]=(A,B,P)
    if not sets and not rels:return None
    return Ledger(U,sets,rels)

def closure(A,p,reflexive=False):
    out=set(p)|({(a,a) for a in A} if reflexive else set())
    # Warshall over a closed domain.
    for a in sorted(A):
        out|={(x,y) for x in A if (x,a) in out for y in A if (a,y) in out}
    return frozenset(out)

def is_transitive(p):return all((a,d) in p for a,b in p for c,d in p if b==c)
def composition(p,q):return frozenset((a,d) for a,b in p for c,d in q if b==c)
def inverse(p):return frozenset((b,a) for a,b in p)
def functionality(A,B,p):
    return all(sum(x==a for x,y in p)==1 for a in A)
def partial_function(A,B,p):return all(sum(x==a for x,y in p)<=1 for a in A)
def equivalence(A,p):return all((a,a) in p for a in A) and p==inverse(p) and is_transitive(p)

def solve(parts,q):
    l=parse(parts)
    if l is None:return None
    def ret(rule,v,kind="number"):return answer("setrel_"+rule,v,kind,l.trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |give the |find the )","",q)
    count=bool(re.match(r"(?:cardinality|size|number of elements) of ",query))
    base=re.sub(r"^(?:cardinality|size|number of elements) of ","",query) if count else query
    if z:=re.fullmatch(r"(?:set )?"+V,base):
        if z[1] in l.sets or z[1]=="universe":
            s=l.st(z[1]);return ret("cardinality" if count else "set_value",len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"(union|intersection|difference|symmetric difference) of (?:sets? )?"+V+" and "+V,base):
        op,a,b=z.groups();A=l.st(a);B=l.st(b)
        s={"union":lambda:A|B,"intersection":lambda:A&B,"difference":lambda:A-B,"symmetric difference":lambda:A^B}[op]()
        return ret(op.replace(" ","_")+("_count" if count else ""),len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"complement of (?:set )?"+V,base):
        s=l.U-l.st(z[1]);return ret("complement_count" if count else "complement",len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"(union|intersection) of (?:all declared sets|all sets)",base):
        if not l.sets:return None
        s=frozenset.union(*l.sets.values()) if z[1]=="union" else frozenset.intersection(*l.sets.values())
        return ret(z[1]+"_family"+("_count" if count else ""),len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"(?:elements appearing in exactly|elements in exactly) (\d{1,2}) (?:declared )?sets",base):
        k=int(z[1])
        s=frozenset(a for a in l.U if sum(a in A for A in l.sets.values())==k)
        return ret("coverage_exact_count" if count else "coverage_exact",len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"(?:elements appearing in at least|elements in at least) (\d{1,2}) (?:declared )?sets",base):
        k=int(z[1]);s=frozenset(a for a in l.U if sum(a in A for A in l.sets.values())>=k)
        return ret("coverage_at_least_count" if count else "coverage_at_least",len(s) if count else s,"number" if count else "set")
    if z:=re.fullmatch(r"number of (?:all )?subsets of (?:set )?"+V,query):return ret("power_set_count",2**len(l.st(z[1])))
    if z:=re.fullmatch(r"number of proper subsets of (?:set )?"+V,query):return ret("proper_subset_count",2**len(l.st(z[1]))-1)
    if z:=re.fullmatch(r"number of nonempty subsets of (?:set )?"+V,query):return ret("nonempty_subset_count",2**len(l.st(z[1]))-1)
    if z:=re.fullmatch(r"(?:size|cardinality) of the cartesian product of (?:sets? )?"+V+" and "+V,query):
        return ret("cartesian_product_count",len(l.st(z[1]))*len(l.st(z[2])))
    if z:=re.fullmatch(r"(?:cartesian product|ordered cartesian product) of (?:sets? )?"+V+" and "+V,query):
        return ret("cartesian_product",frozenset(product(l.st(z[1]),l.st(z[2]))),"pairs")
    if z:=re.fullmatch(r"(?:number of|count of) elements belonging to (?:neither|none of) "+V+" and "+V,query):
        return ret("neither_count",len(l.U-(l.st(z[1])|l.st(z[2]))))
    if z:=re.fullmatch(r"(jaccard similarity|overlap coefficient|dice coefficient) (?:of|between) "+V+" and "+V,query):
        op,a,b=z.groups();A=l.st(a);B=l.st(b);I=len(A&B)
        v={"jaccard similarity":lambda:Fraction(I,len(A|B)),"overlap coefficient":lambda:Fraction(I,min(len(A),len(B))),
           "dice coefficient":lambda:Fraction(2*I,len(A)+len(B))}[op]()
        return ret(op.replace(" ","_"),v)
    if z:=re.fullmatch(r"is (?:set )?"+V+r" (?:a )?(subset|proper subset|superset|proper superset) of (?:set )?"+V,q):
        a,op,b=z.groups();A=l.st(a);B=l.st(b)
        return ret(op.replace(" ","_"),{"subset":A<=B,"proper subset":A<B,"superset":A>=B,"proper superset":A>B}[op],"bool")
    if z:=re.fullmatch(r"are (?:sets? )?"+V+" and "+V+" (equal|disjoint|complements)",q):
        a,b,op=z.groups();A=l.st(a);B=l.st(b)
        return ret(op,{"equal":A==B,"disjoint":not A&B,"complements":not A&B and A|B==l.U}[op],"bool")
    if z:=re.fullmatch(r"is "+V+" (?:an element|a member) of (?:set )?"+V,q):
        x,a=z.groups()
        if x not in l.U:return None
        return ret("membership",x in l.st(a),"bool")
    check={
       "do all declared sets form a partition of the universe":lambda:bool(l.sets) and all(l.sets.values()) and frozenset.union(*l.sets.values())==l.U and all(not A&B for A,B in combinations(l.sets.values(),2)),
       "are all declared sets pairwise disjoint":lambda:len(l.sets)>=2 and all(not A&B for A,B in combinations(l.sets.values(),2)),
       "do the declared sets cover the universe":lambda:bool(l.sets) and frozenset.union(*l.sets.values())==l.U,
       "are all declared sets nonempty":lambda:bool(l.sets) and all(l.sets.values()),
    }
    if q in check:return ret(q.replace(" ","_"),bool(check[q]()),"bool")
    if z:=re.fullmatch(r"(?:number of|count of) possible (functions|injective functions|surjective functions|bijections) from "+V+" to "+V,query):
        from math import factorial,comb
        op,a,b=z.groups();n=len(l.st(a));m=len(l.st(b))
        if op=="functions":v=m**n
        elif op=="injective functions":v=factorial(m)//factorial(m-n) if n<=m else 0
        elif op=="bijections":v=factorial(n) if n==m else 0
        else:v=sum((-1)**i*comb(m,i)*(m-i)**n for i in range(m+1))
        return ret(op.replace(" ","_")+"_count",v)
    if z:=re.fullmatch(r"number of possible binary relations from "+V+" to "+V,query):
        return ret("binary_relation_count",2**(len(l.st(z[1]))*len(l.st(z[2]))))
    # Binary relations with explicit source and target sets.
    if z:=re.fullmatch(r"(?:number of ordered pairs|size|cardinality) (?:in|of) relation "+V,query):
        return ret("relation_pair_count",len(l.rt(z[1])[2]))
    if z:=re.fullmatch(r"(?:set of ordered pairs of |relation )"+V,query):
        if z[1] in l.rel:return ret("relation_pairs",l.rt(z[1])[2],"pairs")
    if z:=re.fullmatch(r"(domain|range) of relation "+V,base):
        op,r=z.groups();A,B,P=l.rt(r);S=frozenset(a if op=="domain" else b for a,b in P)
        return ret("relation_"+op+("_count" if count else ""),len(S) if count else S,"number" if count else "set")
    if z:=re.fullmatch(r"(?:image of|set of outputs for) "+V+" under relation "+V,base):
        x,r=z.groups();A,B,P=l.rt(r)
        if x not in A:return None
        S=frozenset(b for a,b in P if a==x)
        return ret("relation_image_count" if count else "relation_image",len(S) if count else S,"number" if count else "set")
    if z:=re.fullmatch(r"(?:preimage of|set of inputs for) "+V+" under relation "+V,base):
        x,r=z.groups();A,B,P=l.rt(r)
        if x not in B:return None
        S=frozenset(a for a,b in P if b==x)
        return ret("relation_preimage_count" if count else "relation_preimage",len(S) if count else S,"number" if count else "set")
    if z:=re.fullmatch(r"(inverse relation|complement relation|reflexive closure|symmetric closure|transitive closure|reflexive transitive closure|square relation) of (?:relation )?"+V,base):
        op,r=z.groups();A,B,P=l.rt(r)
        if op in ("reflexive closure","symmetric closure","transitive closure","reflexive transitive closure","square relation") and A!=B:return None
        S={"inverse relation":lambda:inverse(P),"complement relation":lambda:frozenset(product(A,B))-P,
           "reflexive closure":lambda:P|frozenset((x,x) for x in A),
           "symmetric closure":lambda:P|inverse(P),"transitive closure":lambda:closure(A,P),
           "reflexive transitive closure":lambda:closure(A,P,True),
           "square relation":lambda:composition(P,P)}[op]()
        return ret(op.replace(" ","_")+("_count" if count else ""),len(S) if count else S,"number" if count else "pairs")
    if z:=re.fullmatch(r"composition of relation "+V+" then relation "+V,base):
        a,b=z.groups();A,B,P=l.rt(a);C,D,Q=l.rt(b)
        if B!=C:return None
        S=composition(P,Q);return ret("composition_count" if count else "composition",len(S) if count else S,"number" if count else "pairs")
    if z:=re.fullmatch(r"(union|intersection|difference|symmetric difference) of relations? "+V+" and "+V,base):
        op,a,b=z.groups();A,B,P=l.rt(a);C,D,Q=l.rt(b)
        if A!=C or B!=D:return None
        S={"union":P|Q,"intersection":P&Q,"difference":P-Q,"symmetric difference":P^Q}[op]
        return ret("relation_"+op.replace(" ","_")+("_count" if count else ""),len(S) if count else S,"number" if count else "pairs")
    if z:=re.fullmatch(r"is relation "+V+r" (reflexive|irreflexive|symmetric|asymmetric|antisymmetric|transitive|an equivalence relation|a partial order|a strict partial order|a total order|connex on distinct elements|serial)",q):
        r,op=z.groups();A,B,P=l.rt(r)
        if A!=B:return None
        refl=lambda:all((x,x) in P for x in A)
        irrefl=lambda:all((x,x) not in P for x in A)
        sym=lambda:P==inverse(P)
        anti=lambda:all(x==y or (y,x) not in P for x,y in P)
        trans=lambda:is_transitive(P)
        total=lambda:all((x,y) in P or (y,x) in P for x,y in combinations(A,2))
        f={"reflexive":refl,"irreflexive":irrefl,"symmetric":sym,"asymmetric":lambda:not P&inverse(P),
           "antisymmetric":anti,"transitive":trans,"an equivalence relation":lambda:refl() and sym() and trans(),
           "a partial order":lambda:refl() and anti() and trans(),
           "a strict partial order":lambda:irrefl() and trans(),
           "a total order":lambda:refl() and anti() and trans() and total(),
           "connex on distinct elements":total,"serial":lambda:all(any(x==a for x,y in P) for a in A)}[op]
        return ret(op.replace(" ","_"),bool(f()),"bool")
    if z:=re.fullmatch(r"is relation "+V+r" (a function|a partial function|an injective function|a surjective function|a bijection)",q):
        r,op=z.groups();A,B,P=l.rt(r);f=functionality(A,B,P)
        inj=lambda:all(sum(y==b for x,y in P)<=1 for b in B)
        sur=lambda:all(any(y==b for x,y in P) for b in B)
        v={"a function":f,"a partial function":partial_function(A,B,P),"an injective function":f and inj(),
           "a surjective function":f and sur(),"a bijection":f and inj() and sur()}[op]
        return ret(op.replace(" ","_"),v,"bool")
    if z:=re.fullmatch(r"function value of "+V+" under relation "+V,query):
        x,r=z.groups();A,B,P=l.rt(r)
        if x not in A or not functionality(A,B,P):return None
        return ret("function_value",next(b for a,b in P if a==x),"symbol")
    if z:=re.fullmatch(r"number of equivalence classes of relation "+V,query):
        A,B,P=l.rt(z[1])
        if A!=B or not equivalence(A,P):return None
        return ret("equivalence_class_count",len({frozenset(y for x,y in P if x==a) for a in A}))
    if z:=re.fullmatch(r"equivalence class of "+V+" under relation "+V,base):
        x,r=z.groups();A,B,P=l.rt(r)
        if A!=B or x not in A or not equivalence(A,P):return None
        S=frozenset(b for a,b in P if a==x);return ret("equivalence_class_size" if count else "equivalence_class",len(S) if count else S,"number" if count else "set")
    if z:=re.fullmatch(r"(minimal elements|maximal elements|least element|greatest element) of relation "+V,query):
        op,r=z.groups();A,B,P=l.rt(r)
        if A!=B or not all((x,x) in P for x in A) or any(x!=y and (y,x) in P for x,y in P) or not is_transitive(P):return None
        if op=="minimal elements":S=frozenset(x for x in A if not any(a!=x and b==x for a,b in P))
        elif op=="maximal elements":S=frozenset(x for x in A if not any(a==x and b!=x for a,b in P))
        elif op=="least element":S=frozenset(x for x in A if all((x,y) in P for y in A))
        else:S=frozenset(x for x in A if all((y,x) in P for y in A))
        if op.endswith(" element"):
            if len(S)!=1:return None
            return ret(op.replace(" ","_"),next(iter(S)),"symbol")
        return ret(op.replace(" ","_"),S,"set")
    if z:=re.fullmatch(r"is ordered pair \("+V+r",\s*"+V+r"\) in relation "+V,q):
        a,b,r=z.groups();A,B,P=l.rt(r)
        if a not in A or b not in B:return None
        return ret("pair_membership",(a,b) in P,"bool")
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
