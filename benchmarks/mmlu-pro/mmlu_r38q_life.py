# SPDX-License-Identifier: Apache-2.0
"""Abstract chemical, biological, population, and health-statistics models.
No laboratory procedures or treatment recommendations are encoded.
"""
from mmlu_r38q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

def serial_decay(n,p,steps):
    n=integer(n,0,10**9);probability(p);steps=integer(steps,0,60)
    surviving=n*pow_bounded(p,steps)
    return surviving,n-surviving
add("abstract population undergoing repeated independent survival periods with no additions",
    {"n":S("initial population"),"p":rate_fraction("per period survival probability"),"steps":S("period count")},
    "repeated_population_survival","Apply the same survival probability for every period.",serial_decay,
    ("expected surviving population","expected cumulative lost population"))

def genotype_selection(p,w):
    probability(p);nonnegative(*w)
    if len(w)!=3:raise ValueError("three genotype weights required")
    q=1-p; f=(p*p,2*p*q,q*q);fit=dot(f,w);positive(fit)
    after=tuple(a*b/fit for a,b in zip(f,w))
    pa=after[0]+after[1]/2
    return fit,after,pa,pa-p
add("abstract diploid random mating allele frequencies followed by one viability selection step",
    {"p":rate_fraction("initial first allele frequency"),"w":V("relative genotype fitness vector first homozygote heterozygote second homozygote order")},
    "diploid_selection_step","Apply genotype fitness to Hardy-Weinberg proportions and renormalize.",genotype_selection,
    ("mean population fitness",("post selection genotype proportions","vector"),"post selection first allele frequency","signed change in first allele frequency"))

def founder_pairs(n,p):
    n=integer(n,1,30);probability(p)
    # Independent copies sampled from an abstract source pool.
    copies=2*n;all_a=p**copies;all_b=(1-p)**copies
    return all_a,all_b,1-all_a-all_b
add("abstract diploid founder group independently sampled from an allele pool",
    {"n":S("founder count"),"p":rate_fraction("source first allele frequency")},
    "founder_allele_presence","Binomial sampling of 2n independent copies; monomorphic probabilities are the endpoints.",founder_pairs,
    ("probability of only first allele","probability of only second allele","probability both alleles present"))

def fecundity(s,f):
    same_length(s,f);probability(*s);nonnegative(*f)
    if any(x<y for x,y in zip(s,s[1:])):raise ValueError("cohort survival cannot increase")
    if not s or s[0]!=1:raise ValueError("starting survival must be one")
    r=dot(s,f);positive(r)
    t=sum(i*x*y for i,(x,y) in enumerate(zip(s,f)))
    return r,t/r
add("discrete cohort life table with age zero first and unit age intervals",
    {"s":V("survival fraction by age"),"f":V("fecundity by age")},
    "cohort_generation_time","Net reproduction is age-weighted survival times fecundity; mean age divides by net reproduction.",fecundity,
    ("net reproductive rate","mean reproduction age"))

def population_mixture(n,f):
    same_length(n,f);positive(*n);probability(*f)
    p=dot(n,f)/sum(n);hs=dot(n,tuple(2*x*(1-x) for x in f))/sum(n);ht=2*p*(1-p)
    positive(ht);return p,hs,ht,(ht-hs)/ht
add("weighted biallelic subpopulations with expected heterozygosity under random mating",
    {"n":V("subpopulation size vector"),"f":V("first allele frequency vector")},
    "biallelic_population_structure","Weighted within-group heterozygosity and pooled heterozygosity yield fixation index.",population_mixture,
    ("pooled allele frequency","average within population heterozygosity","pooled heterozygosity","fst statistic"))

def occupancy(n,p,k):
    n=integer(n,1,200);k=integer(k,0,n);probability(p)
    return (1-p)**n,1-(1-p)**n,F(math.comb(n,k))*p**k*(1-p)**(n-k),n*p
add("abstract independent observation sites with identical presence probability",
    {"n":S("site count"),"p":rate_fraction("site presence probability"),"k":S("requested presence count")},
    "occupancy_binomial_sites","Evaluate binomial presence counts for independent sites.",occupancy,
    ("probability no presence","probability at least one presence","probability requested count","expected occupied site count"))

def allocation(e,r,b):
    nonnegative(e,r,b);total=e+r+b;positive(total)
    return b/total,e/total,r/total,total
add("abstract organism energy allocation with exclusive assimilation loss categories",
    {"e":S("excreted energy"),"r":S("respired energy"),"b":S("biomass energy gain")},
    "organism_energy_partition","Conserve assimilated-plus-excreted energy across specified categories.",allocation,
    ("biomass fraction of accounted energy","excreted fraction of accounted energy","respired fraction of accounted energy","total accounted energy"))

def chemistry_basic(c,s):
    same_length(c,s);nonnegative(*c);s=ints(s,-20,20);nz(*s)
    vals=tuple(a*b*b/2 for a,b in zip(c,s))
    return sum(vals),dot(c,s)
add("ideal dilute electrolyte solution with explicit ionic concentrations and signed valences",
    {"c":V("ion molar concentration vector"),"s":V("signed ion valence vector")},
    "ionic_strength_and_charge","Ionic strength sums half concentration times squared charge; net signed concentration tests charge balance.",chemistry_basic,
    ("ionic strength","net signed charge concentration"))

def gas_mix(x,m):
    same_length(x,m);total_prob(x);positive(*m)
    molar=dot(x,m);fractions=tuple(a*b/molar for a,b in zip(x,m))
    return molar,fractions
add("ideal gas mixture with mole fractions and molar masses in consistent units",
    {"x":V("component mole fraction vector"),"m":V("component molar mass vector")},
    "mole_mass_fraction_conversion","Molar mass is mole-fraction weighted; convert to mass fractions by mass contribution.",gas_mix,
    ("mixture molar mass",("component mass fraction vector","vector")))

def partition(x,k,va,vb):
    nonnegative(x,k);positive(va,vb);c=x/(va+k*vb)
    return c,k*c,va*c,vb*k*c
add("two ideal immiscible phases with equilibrium concentration ratio second over first",
    {"x":S("total solute amount"),"k":S("second over first partition coefficient|partition coefficient"),"va":S("first phase volume"),"vb":S("second phase volume")},
    "partition_mass_balance_two","Enforce total inventory and equilibrium concentration ratio without chemical process instructions.",partition,
    ("first phase concentration","second phase concentration","first phase amount","second phase amount"))

def absorb(a,b,c):
    same_length(a,b);positive(c);nonnegative(*a,*b)
    # Two contributions in generic additive linear attenuation with known path length.
    return c*dot(a,b)
add("abstract independent additive absorbers obeying linear attenuation law",
    {"a":V("attenuation coefficient vector"),"b":V("concentration vector"),"c":S("optical path length")},
    "multicomponent_linear_absorbance","Sum component coefficients times concentrations and multiply by path length.",lambda a,b,c:(absorb(a,b,c),),
    ("total linear absorbance",))

def equilibrium_extent(n1,n2,n3,xi):
    nonnegative(n1,n2,n3);positive(n1,n2)
    a=n1-xi;b=n2-xi;p=n3+xi
    nonnegative(a,b,p)
    if not a or not b:raise ValueError("quotient denominator zero")
    return a,b,p,p/(a*b)
add("abstract closed constant volume chemical equilibrium a plus b reversibly forms c with unit stoichiometry",
    {"n1":S("initial a concentration"),"n2":S("initial b concentration"),"n3":S("initial c concentration"),"xi":S("concentration extent")},
    "reversible_abc_quotient","Concentration extent removes one of each reactant and adds one product.",equilibrium_extent,
    ("remaining a concentration","remaining b concentration","final c concentration","concentration reaction quotient"))

def screening(p,sens,spec):
    probability(p,sens,spec)
    tp=p*sens;fp=(1-p)*(1-spec);tn=(1-p)*spec;fn=p*(1-sens);positive(tp+fp,tn+fn)
    return tp/(tp+fp),tn/(tn+fn),tp+tn
add("hypothetical population screening model with prevalence and conditional test performance",
    {"p":rate_fraction("underlying prevalence|prevalence"),"sens":rate_fraction("sensitivity"),"spec":rate_fraction("specificity")},
    "screening_predictive_values","Apply Bayes rule to abstract conditional test rates; no patient-level decision.",screening,
    ("positive predictive value","negative predictive value","expected classification accuracy"))

def person_time(n,t,c):
    same_length(n,t,c);n=ints(n,1,10**9);c=ints(c,0,10**9);nonnegative(*t);positive(sum(n))
    for x,y in zip(n,c):between(y,0,x)
    exposure=dot(n,t);positive(exposure)
    return sum(c)/exposure,sum(c)/sum(n),exposure
add("hypothetical disjoint cohorts with equal within cohort follow up and first incident counts",
    {"n":V("cohort sizes"),"t":V("follow up times by cohort"),"c":V("first incident counts by cohort")},
    "pooled_person_time","Sum group person-time exposures and event counts using their actual denominators.",person_time,
    ("pooled crude incidence rate","pooled crude incidence fraction","total follow up exposure"))

def weighted_standardization(w,r1,r2):
    same_length(w,r1,r2);total_prob(w);nonnegative(*r1,*r2)
    a,b=dot(w,r1),dot(w,r2);positive(b)
    return a,b,a-b,a/b
add("hypothetical comparison of two populations directly standardized to common fixed strata fractions",
    {"w":V("standard population fraction vector"),"r1":V("first population stratum rate vector"),"r2":V("second population stratum rate vector")},
    "direct_rate_comparison","Apply same population weights separately before computing standardized difference and ratio.",weighted_standardization,
    ("first standardized rate","second standardized rate","first minus second standardized rate","first over second standardized rate"))

MODELS=tuple(MODELS)
