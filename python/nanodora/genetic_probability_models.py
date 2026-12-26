# SPDX-License-Identifier: Apache-2.0
"""Finite educational inheritance and observation probability models.

Named abstract loci and explicitly supplied recombination probabilities
determine an exact finite distribution. These models contain no real
organism traits, genetic intervention methods or population engineering.
"""
from collections import defaultdict
from fractions import Fraction
import math
import re
from .chemical_model_input import role,read_state,checked_value,reader
from .finite_science_units import Value
from .quantity_laws import _DIMLESS
from .inheritance_laws import _number

_HAP=r"(?-i:[A-Za-z]{2})"
_FRACTION=r"(?:\d+(?:\.\d*)?|\.\d+)(?:\s*(?:%|percent|/\s*\d+))?"
_FORBIDDEN=re.compile(r"\b(?:not|except|unless|lethal|penetrance|viability|mutation|drive|pathogen|engineer|virus|conditional)\b",re.I)

def _phase(a,b):
    if a[0].upper()==a[1].upper() or any(x.upper()!=y.upper() for x,y in zip(a,b)):
        return None
    return a,b

def gametes(hap1,hap2,recombination):
    """Meiotic segregation under the declared symmetric two-locus model."""
    phases=_phase(hap1,hap2)
    if not phases or not 0<=recombination<=Fraction(1,2):return None
    out=defaultdict(Fraction)
    a,b=phases
    for hap,weight in ((a,(1-recombination)/2),(b,(1-recombination)/2),
                      (a[0]+b[1],recombination/2),(b[0]+a[1],recombination/2)):
        out[hap]+=weight
    if sum(out.values())!=1:return None
    return dict(out)

def _gamete(question):
    q=" ".join(question.strip().split())
    if _FORBIDDEN.search(q):return None
    p=re.fullmatch(rf"(?:(?:for|in|given)\s+)?(?:(?:an?|the)\s+)?(?:two-locus linked diploid gamete model|"
        rf"linked two-locus gamete model)\s*(?:with|has|:)\s*(?:parental )?haplotypes\s*(?:=|:|are)?\s*"
        rf"({_HAP})\s*/\s*({_HAP})\s*(?:,|;|and)\s*recombination fraction\s*(?:=|:|is)\s*({_FRACTION})\s*[.]\s*"
        rf"(?:calculate|determine|find|what is)\s+(?:the\s+)?probability of (?:the )?gamete\s+({_HAP})\s*[?.]?",q,re.I)
    if not p:return None
    r=_number(p[3])
    if r is None:return None
    distribution=gametes(p[1],p[2],r)
    target=p[4]
    if distribution is None or tuple(x.upper() for x in target)!=tuple(x.upper() for x in p[1]):return None
    return Value("linked_two_locus_gamete_probability",float(distribution.get(target,0)),_DIMLESS,"1",
                 (f"parental haplotypes={p[1]}/{p[2]}; recombination={r}",
                  "symmetric parental and recombinant gamete weights: "+str(distribution),
                  f"target gamete={target}"))


def _cross(question):
    q=" ".join(question.strip().split())
    if _FORBIDDEN.search(q):return None
    # Phase is never reconstructed from unphased AaBb alone.
    p=re.fullmatch(rf"(?:(?:for|in|given)\s+)?(?:(?:an?|the)\s+)?(?:two-locus linked diploid cross model|"
        rf"linked two-locus cross model)\s*[:.]?\s*parent 1 haplotypes\s*(?:=|:|are)?\s*({_HAP})\s*/\s*({_HAP})\s*[,;]\s*"
        rf"(?:parent 1 )?recombination fraction(?: 1)?\s*(?:=|:|is)\s*({_FRACTION})\s*[.;]\s*"
        rf"parent 2 haplotypes\s*(?:=|:|are)?\s*({_HAP})\s*/\s*({_HAP})\s*[,;]\s*"
        rf"(?:parent 2 )?recombination fraction(?: 2)?\s*(?:=|:|is)\s*({_FRACTION})\s*[.]\s*"
        rf"(?:calculate|determine|find|what is)\s+(?:the\s+)?probability of (?:the )?offspring genotype\s+"
        rf"({_HAP})\s*({_HAP})\s*[?.]?",q,re.I)
    if p is None:return None
    r1,r2=_number(p[3]),_number(p[6])
    if r1 is None or r2 is None:return None
    g1,g2=gametes(p[1],p[2],r1),gametes(p[4],p[5],r2)
    loci=tuple(x.upper() for x in p[1])
    if not g1 or not g2 or tuple(x.upper() for x in p[4])!=loci:return None
    target=tuple("".join(sorted(x)) for x in (p[7],p[8]))
    if any(pair[0].upper()!=pair[1].upper() for pair in target) or tuple(x[0].upper() for x in target)!=loci:return None
    outcomes=defaultdict(Fraction)
    for a,w1 in g1.items():
        for b,w2 in g2.items():
            gt=tuple("".join(sorted((x,y))) for x,y in zip(a,b))
            outcomes[gt]+=w1*w2
    if sum(outcomes.values())!=1:return None
    return Value("linked_two_locus_offspring_probability",float(outcomes.get(target,0)),_DIMLESS,"1",
                 (f"phased parents={p[1]}/{p[2]},{p[4]}/{p[5]}",f"recombination fractions={r1},{r2}",
                  f"gamete distributions={g1};{g2}",f"offspring genotype={target}; probability={outcomes.get(target,0)}"))


def _x_linked(question):
    q=" ".join(question.strip().split())
    if _FORBIDDEN.search(q):return None
    p=re.fullmatch(r"(?:(?:for|in|given)\s+)?(?:(?:an?|the)\s+)?(?:mendelian x-linked inheritance model|"
         r"x-linked recessive inheritance model)\s*(?:with|has|:)\s*mother(?:'s)? alleles\s*(?:=|:|are)?\s*"
         r"(?-i:([A-Za-z]{2}))\s*[,;]\s*father(?:'s)? x allele\s*(?:=|:|is)?\s*(?-i:([A-Za-z]))\s*[.]\s*"
         r"(?:calculate|determine|find|what is)\s+(?:the\s+)?probability (?:of )?(.+?)\s*[?.]?",q,re.I)
    if not p:return None
    maternal,paternal,request=p.groups()
    locus=maternal[0].upper()
    if locus!=maternal[1].upper() or locus!=paternal.upper():return None
    # Conditional on the sex declared in the request. No assumption about
    # sex ratio or unspecified penetrance is made.
    m=re.fullmatch(r"that a (son|daughter) (?:has|inherits) genotype\s+(?-i:([A-Za-z]{1,2}))",request,re.I)
    if not m:return None
    sex,gt=m.groups()
    if any(x.upper()!=locus for x in gt):return None
    son=sex.casefold()=="son"
    if len(gt)!=(1 if son else 2):return None
    expected="".join(sorted(gt))
    outcomes=[a if son else "".join(sorted(a+paternal)) for a in maternal]
    prob=Fraction(outcomes.count(expected),2)
    return Value("x_linked_conditional_genotype_probability",float(prob),_DIMLESS,"1",
                 (f"maternal X alleles={maternal}; paternal X allele={paternal}",
                  f"conditional offspring sex={sex}; equifrequent genotypes={outcomes}",
                  f"target={expected}; probability={prob}"))


def _assay(question):
    roles={
       "prior":role(_DIMLESS,"1","prior positive-state probability","positive-state prevalence","prevalence","prior probability"),
       "se":role(_DIMLESS,"1","sensitivity","true positive rate"),
       "sp":role(_DIMLESS,"1","specificity","true negative rate"),
    }
    targets={
       "ppv":role(_DIMLESS,"1","positive predictive value","posterior positive-state probability after positive observation"),
       "npv":role(_DIMLESS,"1","negative predictive value","posterior negative-state probability after negative observation"),
       "pos":role(_DIMLESS,"1","positive observation probability","probability of positive observation"),
       "neg":role(_DIMLESS,"1","negative observation probability","probability of negative observation"),
       "false_pos":role(_DIMLESS,"1","joint false positive probability"),
       "false_neg":role(_DIMLESS,"1","joint false negative probability"),
    }
    parsed=read_state(question,("binary observation probability model","binary assay probability model"),roles,targets)
    if not parsed:return None
    s,target,spec,display=parsed
    if set(s)!=set(roles) or not all(0<=x<=1 for x in s.values()):return None
    p,se,sp=(s[x] for x in ("prior","se","sp"))
    tp,fn,fp,tn=p*se,p*(1-se),(1-p)*(1-sp),(1-p)*sp
    pos,neg=tp+fp,tn+fn
    out={"pos":pos,"neg":neg,"false_pos":fp,"false_neg":fn}
    if pos>0:out["ppv"]=tp/pos
    if neg>0:out["npv"]=tn/neg
    if target not in out:return None
    return checked_value("binary_observation_"+target,out[target],target,spec,display,s,
                         f"joint true positive={tp}; false positive={fp}; true negative={tn}; false negative={fn}")


def _binomial(question):
    roles={
       "p":role(_DIMLESS,"1","per-trial event probability","event probability per offspring","per-offspring event probability"),
       "n":role(_DIMLESS,"1","number of independent trials","number of independent offspring","number of offspring","trial count"),
       "k":role(_DIMLESS,"1","specified event count","target event count","specified offspring count"),
    }
    target_roles={
        "exact":role(_DIMLESS,"1","probability of exactly the specified count","probability of exactly the specified event count"),
        "lower":role(_DIMLESS,"1","probability of at most the specified count","probability of at most the specified event count"),
        "upper":role(_DIMLESS,"1","probability of at least the specified count","probability of at least the specified event count"),
    }
    p=read_state(question,("independent offspring event model","independent binomial event model"),roles,target_roles)
    if not p:return None
    s,target,spec,display=p
    if set(s)!=set(roles):return None
    r,n,k=(s[x] for x in ("p","n","k"))
    if not 0<=r<=1 or not n.is_integer() or not k.is_integer() or not 0<=k<=n<=2000:return None
    n,k=int(n),int(k)
    if r==0 or r==1:
        count=0 if r==0 else n
        result=float({"exact":count==k,"lower":count<=k,"upper":count>=k}[target])
    else:
        indices={"exact":range(k,k+1),"lower":range(k+1),"upper":range(k,n+1)}[target]
        ln,lnq=math.log(r),math.log1p(-r)
        # Compute log combinations via positive exact integer coefficients,
        # then sum terms with fsum. Underflow never asserts impossible.
        result=math.fsum(math.exp(math.log(math.comb(n,j))+j*ln+(n-j)*lnq) for j in indices)
        if result<=0 or result>1+1e-12:return None
        result=min(result,1)
    return checked_value("independent_binomial_events_"+target,result,target,spec,display,s,
                         "independent Bernoulli probabilities summed over declared event count")


def find_genetic_probability_models(question,choices):
    return reader(question,choices,(_gamete,_cross,_x_linked,_assay,_binomial))
