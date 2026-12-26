# SPDX-License-Identifier: Apache-2.0
"""Independent Mendelian loci, abstract phenotype rules and exact joint events."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import re
from .bulk_observation_support import sections, result, request_unit, reader
from .quantity_laws import _DIMLESS
from .quantum_linear import _single


def _genotypes(text):
    parts=text.split()
    if not 1<=len(parts)<=8 or any(not re.fullmatch(r'[A-Za-z]{2}',x) or x[0].upper()!=x[1].upper() for x in parts):return None
    if len({x[0].upper() for x in parts})!=len(parts):return None
    return {x[0].upper():''.join(sorted(x)) for x in parts}


def _joint(a,b):
    if a.keys()!=b.keys():return None
    per=[]
    for k in sorted(a):
        d=defaultdict(Fraction)
        for x,y in product(a[k],b[k]):d[''.join(sorted(x+y))]+=Fraction(1,4)
        per.append(tuple(d.items()))
    return tuple((dict(zip(sorted(a),(x[0] for x in row))),prod(x[1] for x in row)) for row in product(*per))


def prod(xs):
    out=Fraction(1)
    for x in xs:out*=x
    return out


def _predicate(text,keys):
    # disjunctive normal form, e.g. "A_ and bb or aa and B_"
    p=[]
    for clause in re.split(r'\s+or\s+',text):
        literals=re.split(r'\s+and\s+',clause)
        if not literals or len(literals)>len(keys):return None
        terms={}
        for lit in literals:
            if not re.fullmatch(r'[A-Za-z][A-Za-z_]',lit):return None
            k=lit[0].upper()
            if k not in keys or k in terms:return None
            if lit[1]=='_':
                if lit[0]!=k:return None
            elif lit[1].upper()!=k:return None
            else:lit=''.join(sorted(lit))
            terms[k]=lit
        p.append(terms)
    if not p:return None
    return lambda g:any(all(g[k][0]==k if v[1]=='_' else g[k]==v for k,v in c.items()) for c in p)


def _cross(question):
    p=sections(question,('independent mendelian loci model','independent assortment model','independent loci cross model'),
               ('parent 1 genotypes','parent 2 genotypes'),('phenotype condition','given condition'))
    if not p:return None
    f,ask=p;a=_genotypes(f['parent 1 genotypes']);b=_genotypes(f['parent 2 genotypes'])
    if not a or not b:return None
    outcomes=_joint(a,b)
    if not outcomes or sum(w for _,w in outcomes)!=1:return None
    label,u=request_unit(ask);p1=None
    if label.casefold() in ('phenotype probability','probability of phenotype','conditional phenotype probability'):
        if 'phenotype condition' not in f:return None
        p1=_predicate(f['phenotype condition'],a)
    elif label.casefold().startswith('probability of genotype '):
        if 'phenotype condition' in f:return None
        p1=_predicate(' and '.join(label[len('probability of genotype '):].split()),a)
    else:return None
    if p1 is None:return None
    p2=_predicate(f['given condition'],a) if 'given condition' in f else lambda g:True
    if p2 is None:return None
    d=sum(w for g,w in outcomes if p2(g));n=sum(w for g,w in outcomes if p1(g) and p2(g))
    if d==0:return None
    return result('finite_independent_mendelian_predicate_probability',n/d,_DIMLESS,'1',
         (f'parents={a},{b}; independent fair segregation of each named locus; normalized genotype distribution size={len(outcomes)}',
          f'condition={f.get("phenotype condition",label)}; given={f.get("given condition","all")}; joint event={n}; conditioning probability={d}'),u)


def _complementation(question,choices):
    # Direct inference only in the explicitly ideal recessive, single-locus
    # mutant complementation model; exceptions are not inferred.
    q=' '.join(question.strip().rstrip('?.').split())
    p=re.fullmatch(r'In an ideal recessive complementation model with no intragenic complementation or dominant-negative effects[.:,] (?:mutants? )?([A-Z]) and ([A-Z]) have the same recessive phenotype\. Their trans-heterozygote (?:has|shows) (?:the )?(wild-type|mutant) phenotype\. (?:Do they have mutations in the same or different genes|Are the mutations in the same or different genes|What is the genetic interpretation)',q,re.I)
    if not p or p[1]==p[2]:return ()
    typ='different genes' if p[3].casefold()=='wild-type' else 'same gene'
    aliases={typ,f'mutations in {typ}',f'the {typ}'}
    return _single([i for i,c in enumerate(choices) if c.strip().rstrip('.').casefold() in aliases],
      'ideal_recessive_complementation_interpretation',typ,(f'trans-heterozygote phenotype={p[3]}',
       'ideal complementation restores function if independent recessive defects are at different genes; explicit exceptions excluded'))


def find_independent_locus_models(question,choices):
    if not isinstance(question,str) or len(question)>4000:return ()
    a=reader(question,choices,(_cross,));b=_complementation(question,choices)
    return a or b if not a or not b else ()
