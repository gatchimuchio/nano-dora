# SPDX-License-Identifier: Apache-2.0
"""Chemistry, evolutionary biology and abstract health-statistics models."""
from mmlu_r39q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

# CHEMISTRY
def lever(z,x,y,n):
    probability(z,x,y);positive(n)
    if not x<=z<=y or x==y:raise ValueError("two-phase composition outside tie line")
    f=(z-x)/(y-x)
    return f,1-f,n*f,n*(1-f)
add("abstract binary equilibrium two phase tie line with homogeneous phase compositions",
    {"z":rate("overall component fraction"),"x":rate("low composition phase component fraction"),"y":rate("high composition phase component fraction"),"n":S("total material amount")},
    "binary_equilibrium_lever_rule","Conserve total and component amounts on a two-phase tie line.",
    lever,(ratio("high composition phase fraction"),ratio("low composition phase fraction"),"high composition phase amount","low composition phase amount"))

def isotope_delta(r,std):
    nonnegative(r);positive(std)
    return 1000*(r/std-1),r/(1+r)
add("two isotope system reporting sample heavy to light ratio against reference ratio",
    {"r":S("sample heavy to light ratio"),"std":S("reference heavy to light ratio")},
    "isotopic_delta_per_mille","Report isotopic difference as one thousand times relative ratio deviation; heavy fraction is R divided by one plus R.",
    isotope_delta,("delta value per mille",ratio("sample heavy isotope fraction")))

def conductivity(c,nu,lam):
    nonnegative(c);same_length(nu,lam);positive(*nu);nonnegative(*lam)
    nu=integral_vector(nu,1,100)
    terms=tuple(v*l for v,l in zip(nu,lam))
    return sum(terms),c*sum(terms),c*max(terms)
add("ideal limiting ionic conductivity model with specified ion stoichiometry and individual molar ionic conductivities",
    {"c":S("formula unit molar concentration"),"nu":V("ionic stoichiometric multiplicity vector"),"lam":V("individual molar ionic conductivity vector")},
    "kohlrausch_ionic_conductivity","Sum independent ionic molar conductivity contributions with explicit stoichiometric multiplicities; scale by formula unit concentration.",
    conductivity,("limiting molar conductivity","total solution conductivity","largest conductivity contribution"))

def partition_total(n,v,k):
    positive(*v);nonnegative(n,*k);same_length(v,k)
    if k[0]!=1:raise ValueError("first phase reference ratio must equal one")
    c=n/dot(v,k);cs=tuple(c*x for x in k);a=tuple(x*y for x,y in zip(v,cs))
    return cs,a
add("abstract equilibrium solute partition across multiple phases with concentration ratios to first phase",
    {"n":S("total solute amount"),"v":V("phase volume vector"),"k":V("phase relative concentration ratio vector")},
    "multiphase_solute_partition","Resolve common reference concentration from conserved amount across every phase.",
    partition_total,(vv("equilibrium concentration vector"),vv("equilibrium solute amount vector")))

# BIOLOGY
def jukes(p):
    between(p,0,F(3,4))
    if p>=F(3,4):raise ValueError("saturated substitution fraction")
    x=F(4,3)*p
    # Preserve distances both close to zero and close to saturation.
    return -.75*(math.log1p(-float(x)) if x<F(1,2) else math.log(float(1-x))),
add("ideal jukes cantor equal base frequency substitution model",
    {"p":rate("observed sequence difference fraction")},
    "jukes_cantor_substitution_distance","Correct observed mismatch proportion for repeated substitutions under the explicit symmetric model.",
    jukes,(approx("corrected substitutions per site"),))

def transect(n,L,w,A):
    n=integer(n,0,10**9);positive(L,w,A)
    area=2*L*w
    if area>A:raise ValueError("survey rectangle exceeds study area")
    d=n/area
    return area,d,A*d
add("abstract uniform ecology strip transect with complete detection within symmetric half width",
    {"n":S("observed organism count"),"L":S("survey transect length"),"w":S("strip half width"),"A":S("study area")},
    "strip_transect_density","Use the rectangular observed area and explicitly uniform density model.",
    transect,("surveyed area","estimated organism density","expected study area abundance"))

def price_equation(p,w,z,d):
    same_length(p,w,z,d);total_prob(p);nonnegative(*w);mean=dot(p,w);positive(mean)
    old=dot(p,z)
    selection=dot(p,tuple(a*(b-old) for a,b in zip(w,z)))/mean
    transmission=dot(p,tuple(a*b for a,b in zip(w,d)))/mean
    return selection,transmission,selection+transmission
add("abstract price equation with type frequencies fitness trait and within lineage trait changes",
    {"p":V("initial type frequency vector"),"w":V("relative reproductive weight vector"),"z":V("parent type trait value vector"),"d":V("within lineage mean trait change vector")},
    "evolutionary_price_identity","Separate covariance-based selection change from reproductive-weighted within-lineage transmission change.",
    price_equation,("selection component","transmission component","total population mean trait change"))

def pruning(p,A,B,x,y):
    total_prob(p);square(A);square(B);same_length(p,A,B)
    for row in (*A,*B):total_prob(row)
    x=integer(x,0,len(p)-1);y=integer(y,0,len(p)-1)
    likelihoods=tuple(a[x]*b[y] for a,b in zip(A,B));total=dot(p,likelihoods)
    return total,tuple(c*l/total for c,l in zip(p,likelihoods)) if total else None
add("abstract two leaf rooted phylogeny with independent branch transitions conditional on root state",
    {"p":V("root state prior probability vector"),"A":Mx("first branch transition probability matrix"),"B":Mx("second branch transition probability matrix"),"x":S("observed first leaf state index"),"y":S("observed second leaf state index")},
    "two_leaf_phylogenetic_pruning","Multiply conditional leaf likelihoods at each root state and sum against root prior.",
    pruning,(ratio("joint leaf observation probability"),vv("posterior root state probability vector")))

# HEALTH (non-clinical toy population statistics)
def rates(n1,x1,n0,x0):
    n1,n0=integer(n1,1,10**9),integer(n0,1,10**9)
    x1,x0=integer(x1,0,n1),integer(x0,0,n0)
    r1,r0=F(x1,n1),F(x0,n0)
    return r1,r0,r1-r0,r1/r0 if r0 else None
add("abstract two cohort incidence count comparison with complete follow up",
    {"n1":S("first cohort participant count"),"x1":S("first cohort incident count"),"n0":S("second cohort participant count"),"x0":S("second cohort incident count")},
    "two_cohort_cumulative_risk","Compute explicitly denominated incidence proportions, risk difference and risk ratio; no causal interpretation implied.",
    rates,(ratio("first cohort cumulative risk"),ratio("second cohort cumulative risk"),"signed risk difference","risk ratio"))

def serial_tests(p,se,sp):
    probability(p,*se,*sp);same_length(se,sp)
    a=finite_product(se);b=finite_product(1-x for x in sp)
    evidence=p*a+(1-p)*b
    return a,b,p*a/evidence if evidence else None
add("hypothetical serial binary screening with conditional independence within both latent classes",
    {"p":rate("latent positive prevalence"),"se":V("test sensitivity vector"),"sp":V("test specificity vector")},
    "serial_screening_likelihood","Combine all-positive likelihood under each stipulated independent latent class; normalize by total probability.",
    serial_tests,(ratio("all positive probability given latent positive"),ratio("all positive probability given latent negative"),ratio("latent positive probability given all positives")))

def attributable(p,r):
    probability(p);positive(r)
    return p*(r-1)/(1+p*(r-1)),
add("hypothetical population attributable fraction under explicitly assumed homogeneous causal risk ratio and no confounding",
    {"p":rate("exposure prevalence"),"r":S("stipulated causal risk ratio")},
    "population_attributable_fraction","Compare population risk mixture with stipulated counterfactual baseline risk; assumptions stated by model.",
    attributable,(ratio("population attributable fraction"),))

def competing(a,b):
    same_length(a,b);probability(*a,*b)
    survive=F(1);first=second=F(0)
    for x,y in zip(a,b):
        if x+y>1:raise ValueError("mutually exclusive hazard total exceeds one")
        first+=survive*x;second+=survive*y;survive*=1-x-y
    return first,second,survive
add("abstract discrete competing risk model with mutually exclusive first event hazards each period",
    {"a":V("first type conditional hazard vector"),"b":V("second type conditional hazard vector")},
    "discrete_competing_incidence","Accumulate hazard-specific incidence from event-free mass each period; maintain total cohort mass.",
    competing,(ratio("cumulative first event incidence"),ratio("cumulative second event incidence"),ratio("remaining event free fraction")))
