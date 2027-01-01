# SPDX-License-Identifier: Apache-2.0
"""Independent natural quantitative models with an explicit typed domain.

Question text establishes the model, complete observations and requested output;
the solver never receives candidates. A single candidate is bound only after
computation. These are additional nonlinear/compound laws, rather than aliases
of the R40 polynomial closure. Model assumptions are deliberately explicit.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import math
import re
from mmlu_r40q_natural import (
    Role, Family, bind, observation_sets, scoped_states, split_question,
    target_roles,
)
from mmlu_r37n_numeric_guard import safe_numeric_text


@dataclass(frozen=True)
class Model:
    name: str
    family: Family
    inputs: tuple
    outputs: tuple
    evaluate: object
    approximate: bool


MODELS = []

def A(names,unit="1"): return Role(names,unit,"any")
def P(names,unit="1"): return Role(names,unit,"positive")
def N(names,unit="1"): return Role(names,unit,"nonnegative")
def Q(names): return Role(names,"rate","prob")
def C(names): return Role(names,"1","positive_count")
def Z(names): return Role(names,"1","count")
def CASH(names): return Role(names,"cash","any")
def PC(names): return Role(names,"cash","positive")
def NC(names): return Role(names,"cash","nonnegative")

def require(condition):
    if not condition: raise ValueError("outside model domain")

def pos(x): return float(x)>0
def ln(x):
    require(pos(x)); return math.log(float(x))
def exp(x):
    require(abs(x)<100); return math.exp(float(x))
def power(b,e):
    require(pos(b) and abs(e*ln(b))<100); return exp(e*ln(b))
def sqrt(x):
    require(x>=0); return math.sqrt(float(x))

def add(name, scope, inputs, outputs, evaluator, *, approximate=False):
    require(name not in {m.name for m in MODELS})
    require(not set(inputs)&set(outputs))
    MODELS.append(Model(name,Family(name,scope,{**inputs,**outputs},()),
                        tuple(inputs),tuple(outputs),evaluator,approximate))


# Chemistry and materials; these are theoretical, nonprocedural relations.
def stern(I,k,c):
    ratio=1+k*c
    return ratio,I/ratio
add("stern_volmer",r"(?:ideal )?Stern[- ]Volmer (?:fluorescence quenching|quenching model)",
    {"I":P("unquenched intensity|initial fluorescence intensity"),"k":N("Stern[- ]Volmer constant|quenching coefficient"),"c":N("normalized quencher concentration|consistent concentration")},
    {"ratio":P("unquenched to quenched intensity ratio|intensity ratio"),"f":P("quenched intensity|quenched fluorescence intensity")},stern)

def ostwald(c,a):
    require(0<a<1)
    return c*a*a/(1-a),c*a
add("ostwald_dilution",r"(?:ideal )?weak monoprotic electrolyte following Ostwald(?:'s)? dilution law",
    {"c":P("analytical concentration|initial concentration","mol/L"),"a":Q("degree of dissociation|dissociation fraction")},
    {"k":P("dissociation constant|concentration based dissociation constant","mol/L"),"i":P("dissociated concentration|ion concentration","mol/L")},ostwald)

def scatchard(m,k,f):
    b=m*k*f/(1+k*f)
    return b,b/f
add("scatchard",r"(?:ideal )?identical independent binding sites following the Scatchard relation",
    {"m":P("maximum bound concentration|binding capacity"),"k":P("association constant"),"f":P("free ligand concentration")},
    {"b":N("bound ligand concentration|bound concentration"),"r":N("bound to free ratio")},scatchard)

def vandeemter(a,b,c,u):
    return a+b/u+c*u,sqrt(b/c),float(a)+2*sqrt(b*c)
add("van_deemter",r"(?:ideal )?van Deemter (?:chromatographic model|plate height model|equation) in consistent units",
    {"a":N("eddy diffusion term|A coefficient"),"b":P("longitudinal diffusion coefficient|B coefficient"),"c":P("mass transfer coefficient|C coefficient"),"u":P("linear velocity")},
    {"h":P("plate height"),"opt":P("optimum linear velocity|minimum height velocity"),"min":P("minimum plate height")},vandeemter,approximate=True)

def huggins(v,k,c):
    return v+k*v*v*c,v*c+k*v*v*c*c
add("huggins_viscometry",r"(?:dilute )?polymer solution following the Huggins viscometry relation in consistent units",
    {"v":P("intrinsic viscosity"),"k":N("Huggins constant"),"c":P("polymer concentration")},
    {"red":P("reduced viscosity"),"sp":P("specific viscosity")},huggins)

def bet(x,C,V):
    require(0<x<1); return V*C*x/((1-x)*(1+(C-1)*x))
add("bet_adsorption",r"(?:ideal )?BET (?:multilayer adsorption|adsorption isotherm) model",
    {"x":Q("relative pressure fraction|relative pressure"),"C":P("BET constant"),"V":P("monolayer capacity")},
    {"v":P("adsorbed amount|total adsorbed amount")},lambda x,C,V:(bet(x,C,V),))

def second_virial(b,rho):
    z=1+b*rho;require(z>0)
    return z,z*rho
add("second_density_virial",r"(?:gas|fluid) using the second density virial truncation in consistent molar units",
    {"b":A("second virial coefficient"),"rho":P("molar density")},
    {"z":P("compressibility factor"),"p":P("pressure divided by thermal energy per mole|normalized pressure")},second_virial)

def eyring(k,T,dh,ds,R):
    require(pos(T) and pos(R) and pos(k))
    return float(k*T)*exp(float(ds/R-dh/(R*T)))
add("eyring_transition_state",r"(?:ideal )?Eyring transition state rate model with supplied prefactor constant in consistent units",
    {"k":P("prefactor per kelvin"),"T":P("absolute temperature","K"),"dh":A("activation enthalpy"),"ds":A("activation entropy"),"R":P("gas constant")},
    {"rate":P("transition state rate constant|rate constant")},lambda **v:(eyring(**v),),approximate=True)

# Fluid, mechanical and thermal engineering: bounded textbook idealizations.
def stokes(d,rs,rf,mu,g):
    require(rs>rf)
    v=(rs-rf)*g*d*d/(18*mu)
    require(rf*v*d/mu<=F(1,10)) # enforce stipulated creeping-flow domain
    return v,rf*v*d/mu
add("stokes_creeping_settling",r"(?:isolated )?sphere settling in creeping Newtonian flow",
    {"d":P("sphere diameter|particle diameter","m"),"rs":P("particle density|sphere density","kg/m^3"),"rf":P("fluid density","kg/m^3"),"mu":P("dynamic viscosity","Pa*s"),"g":P("gravitational acceleration|gravity","m/s^2")},
    {"v":P("terminal settling speed|terminal velocity","m/s"),"re":N("particle Reynolds number")},stokes)

def dittus(re,pr,n):
    require(re>=10000 and F(7,10)<=pr<=160 and n in (F(3,10),F(2,5)))
    return 0.023*power(re,F(4,5))*power(pr,n)
add("dittus_boelter",r"(?:fully developed smooth tube flow|smooth tube turbulent flow) following (?:the )?Dittus[- ]Boelter correlation",
    {"re":P("Reynolds number"),"pr":P("Prandtl number"),"n":P("specified Prandtl exponent")},
    {"nu":P("Nusselt number")},lambda **v:(dittus(**v),),approximate=True)

def sieder(re,pr,mur):
    require(re>=10000 and F(7,10)<=pr<=160)
    return .027*power(re,F(4,5))*power(pr,F(1,3))*power(mur,F(14,100))
add("sieder_tate",r"(?:fully developed turbulent tube flow|turbulent tube flow) following (?:the )?Sieder[- ]Tate correlation",
    {"re":P("Reynolds number"),"pr":P("Prandtl number"),"mur":P("bulk to wall viscosity ratio")},
    {"nu":P("Nusselt number")},lambda **v:(sieder(**v),),approximate=True)

def womersley(r,w,nu): return float(r)*sqrt(w/nu)
add("womersley_number",r"(?:ideal )?oscillatory viscous pipe flow using the Womersley number",
    {"r":P("pipe radius","m"),"w":P("angular frequency","rad/s"),"nu":P("kinematic viscosity","m^2/s")},
    {"a":P("Womersley number")},lambda **v:(womersley(**v),),approximate=True)

def rosin(d,dc,n):return 1-exp(-power(d/dc,n))
add("rosin_rammler",r"(?:ideal )?Rosin[- ]Rammler particle size distribution",
    {"d":P("particle diameter|cut diameter"),"dc":P("characteristic diameter"),"n":P("shape exponent")},
    {"f":Q("cumulative undersize fraction|passing fraction")},lambda **v:(rosin(**v),),approximate=True)

def pm(M,g):
    require(M>=1 and 1<g<=2)
    z=sqrt(M*M-1);a=sqrt((g+1)/(g-1))
    return a*math.atan(z/a)-math.atan(z)
add("prandtl_meyer",r"(?:ideal )?isentropic supersonic flow using the Prandtl[- ]Meyer function",
    {"M":P("Mach number"),"g":P("specific heat ratio|heat capacity ratio")},
    {"a":N("Prandtl[- ]Meyer angle in radians|turning function in radians")},lambda **v:(pm(**v),),approximate=True)

def nernstein(d,c,q,T,k):
    return c*d*q*q/(k*T)
add("nernst_einstein_transport",r"(?:ideal )?dilute independent charge carriers following the Nernst[- ]Einstein relation in consistent units",
    {"d":P("diffusion coefficient"),"c":P("carrier number density"),"q":A("carrier charge"),"T":P("absolute temperature"),"k":P("Boltzmann constant")},
    {"s":N("electrical conductivity")},lambda **v:(nernstein(**v),))

def miner(n1,N1,n2,N2):
    damage=n1/N1+n2/N2
    return damage,1-damage
add("miner_damage",r"(?:ideal )?two[- ]block linear fatigue accumulation following Miner(?:'s)? rule",
    {"n1":Z("first applied cycle count"),"N1":C("first fatigue life cycles"),"n2":Z("second applied cycle count"),"N2":C("second fatigue life cycles")},
    {"d":N("accumulated fatigue damage"),"r":A("remaining nominal damage margin")},miner)

def thermal_rad(e,A,s,T1,T2):
    return e*A*s*(T1**4-T2**4)
add("gray_surface_net_radiation",r"(?:ideal )?gray diffuse surface exchanging radiation only with a large isothermal enclosure",
    {"e":Q("surface emissivity"),"A":P("surface area","m^2"),"s":P("supplied Stefan[- ]Boltzmann constant"),"T1":P("surface absolute temperature","K"),"T2":P("enclosure absolute temperature","K")},
    {"q":A("signed net outward radiation rate","W")},lambda **v:(thermal_rad(**v),))

def newton_cooling(T0,Ta,k,t):
    return float(Ta)+float(T0-Ta)*exp(-k*t)
add("lumped_newton_cooling",r"(?:ideal )?lumped body with constant environment obeying Newton(?:'s)? cooling law",
    {"T0":P("initial absolute temperature","K"),"Ta":P("ambient absolute temperature|environment absolute temperature","K"),"k":P("cooling rate constant","1/s"),"t":N("elapsed time","s")},
    {"T":P("final absolute temperature|body absolute temperature","K")},lambda **v:(newton_cooling(**v),),approximate=True)

# Statistics/measurement. All observations are explicitly supplied.
def fisher(r):
    require(-1<r<1)
    return math.atanh(float(r))
add("fisher_correlation_transform",r"(?:sample )?correlation using (?:the )?Fisher z transformation",
    {"r":A("sample correlation coefficient|correlation coefficient")},
    {"z":A("Fisher z score|Fisher z transformed correlation|transformed z")},lambda **v:(fisher(**v),),approximate=True)

def glass(mu1,mu0,s):
    return (mu1-mu0)/s
add("glass_standardized_difference",r"(?:two )?groups using Glass(?:'s)? delta with a specified control group",
    {"mu1":A("treatment mean"),"mu0":A("control mean"),"s":P("control standard deviation")},
    {"d":A("Glass delta|standardized mean difference")},lambda **v:(glass(**v),))

def bland(m,s,z):
    return m-z*s,m+z*s
add("bland_altman",r"(?:paired measurement )?differences using Bland[- ]Altman limits of agreement",
    {"m":A("mean difference|mean signed difference"),"s":N("difference standard deviation|standard deviation of differences"),"z":P("specified coverage multiplier")},
    {"lo":A("lower agreement limit|lower limit of agreement"),"hi":A("upper agreement limit|upper limit of agreement")},bland)

def mcc(tp,tn,fp,fn):
    d=(tp+fp)*(tp+fn)*(tn+fp)*(tn+fn);require(d>0)
    return float(tp*tn-fp*fn)/sqrt(d)
add("matthews_binary_correlation",r"(?:abstract )?binary confusion matrix using (?:the )?Matthews correlation coefficient",
    {"tp":Z("true positives"),"tn":Z("true negatives"),"fp":Z("false positives"),"fn":Z("false negatives")},
    {"m":A("Matthews correlation coefficient|MCC")},lambda **v:(mcc(**v),),approximate=True)

def cohen_h(p1,p2):return 2*(math.asin(sqrt(p1))-math.asin(sqrt(p2)))
add("cohen_arcsine_h",r"(?:two )?proportions using Cohen(?:'s)? h effect size",
    {"p1":Q("first proportion"),"p2":Q("second proportion")},
    {"h":A("Cohen h|signed arcsine effect size")},lambda **v:(cohen_h(**v),),approximate=True)

def birge(chi,df): return chi/df,sqrt(chi/df)
add("birge_consistency",r"(?:weighted )?measurement consistency analysis using (?:the )?Birge ratio",
    {"chi":N("chi squared statistic|chi square statistic"),"df":C("degrees of freedom")},
    {"r":N("reduced chi square"),"b":N("Birge ratio")},birge,approximate=True)

def welch(v1,v2,n1,n2):
    a,b=v1/n1,v2/n2
    require(n1>1 and n2>1 and a+b>0)
    return a+b,(a+b)**2/(a*a/(n1-1)+b*b/(n2-1))
add("welch_satterthwaite",r"(?:independent )?two[- ]sample unequal variance calculation using (?:the )?Welch[- ]Satterthwaite approximation",
    {"v1":N("first sample variance"),"v2":N("second sample variance"),"n1":C("first sample count"),"n2":C("second sample count")},
    {"v":P("variance of difference of sample means"),"df":P("approximate degrees of freedom|Welch degrees of freedom")},welch)

def yates(a,b,c,d):
    n=a+b+c+d;den=(a+b)*(c+d)*(a+c)*(b+d)
    require(den>0)
    return n*max(F(0),abs(a*d-b*c)-n/2)**2/den
add("yates_contingency",r"(?:two by two|2 by 2) contingency table using Yates continuity correction",
    {"a":Z("top left count"),"b":Z("top right count"),"c":Z("bottom left count"),"d":Z("bottom right count")},
    {"s":N("corrected chi square|Yates statistic")},lambda **v:(yates(**v),))

def haldane(a,b,c,d):
    h=F(1,2); return (a+h)*(d+h)/((b+h)*(c+h))
add("haldane_anscombe_odds",r"(?:two by two|2 by 2) table using the Haldane[- ]Anscombe half count correction",
    {"a":Z("top left count"),"b":Z("top right count"),"c":Z("bottom left count"),"d":Z("bottom right count")},
    {"o":P("corrected odds ratio")},lambda **v:(haldane(**v),))

def youden(s,p):return s+p-1
add("youden_index",r"(?:abstract )?binary classifier evaluated by Youden(?:'s)? index",
    {"s":Q("sensitivity"),"p":Q("specificity")},
    {"j":A("Youden index|Youden J")},lambda **v:(youden(**v),))

def fagan(p,L):
    require(0<p<1)
    o=p/(1-p)*L
    return o,o/(1+o)
add("likelihood_ratio_posterior",r"(?:abstract )?binary hypothesis update using prior odds and (?:a |the )?likelihood ratio",
    {"p":Q("prior probability"),"L":P("likelihood ratio")},
    {"o":P("posterior odds"),"p2":Q("posterior probability")},fagan)

def cram(v,n,r,c):
    require(r>1 and c>1)
    x=v/(n*min(r-1,c-1));require(x<=1)
    return sqrt(x)
add("cramer_association",r"(?:contingency table )?association using Cramer(?:'s)? V",
    {"v":N("Pearson chi square statistic"),"n":C("sample count"),"r":C("row count"),"c":C("column count")},
    {"cV":A("Cramer V|Cramer association coefficient")},lambda **v:(cram(**v),),approximate=True)

# Ecology and biological mathematical models, not clinical decisions.
def gompertz(K,a,b,t):return float(K)*exp(-float(a)*exp(-b*t))
add("gompertz_growth",r"(?:ideal )?Gompertz growth curve with explicit parameters",
    {"K":P("asymptotic size|carrying level"),"a":P("initial displacement parameter"),"b":P("growth rate parameter"),"t":N("elapsed time")},
    {"y":P("predicted size|predicted population")},lambda **v:(gompertz(**v),),approximate=True)

def bertalanffy(L,k,t,t0):
    require(t>=t0)
    return float(L)*(1-exp(-k*(t-t0)))
add("von_bertalanffy_growth",r"(?:ideal )?von Bertalanffy length growth curve",
    {"L":P("asymptotic length","m"),"k":P("growth rate constant"),"t":N("age"),"t0":A("theoretical zero length age")},
    {"l":N("predicted length","m")},lambda **v:(bertalanffy(**v),),approximate=True)

def allometry(a,m,b):return float(a)*power(m,b)
add("allometric_scaling",r"(?:ideal )?allometric power law with explicitly supplied coefficient and exponent",
    {"a":P("scale coefficient"),"m":P("body mass in model units"),"b":A("allometric exponent")},
    {"y":P("predicted trait value|predicted trait")},lambda **v:(allometry(**v),),approximate=True)

def hill(c,k,n):
    if c==0:return 0.0
    x=power(c/k,n);return x/(1+x)
add("hill_saturation",r"(?:ideal )?Hill equation for fractional binding saturation",
    {"c":N("free ligand concentration"),"k":P("half saturation concentration"),"n":P("Hill coefficient")},
    {"y":Q("fractional saturation|fractional occupancy")},lambda **v:(hill(**v),),approximate=True)

def richness(s,n):
    require(n>1 and 1<=s<=n)
    return float(s)/sqrt(n),float(s-1)/ln(n)
add("species_richness_indices",r"(?:ecological )?sample evaluated by Menhinick and Margalef richness indices",
    {"s":C("observed species count|species richness"),"n":C("individual count|sample abundance")},
    {"m":N("Menhinick index"),"g":N("Margalef index")},richness,approximate=True)

def pielou(h,s):
    require(s>1 and float(h)<=ln(s)+1e-12)
    return min(1.,float(h)/ln(s))
add("pielou_evenness",r"(?:ecological )?sample evaluated by Pielou(?:'s)? evenness",
    {"h":N("Shannon entropy using natural logs|Shannon entropy in nats"),"s":C("species count")},
    {"j":Q("Pielou evenness|evenness index")},lambda **v:(pielou(**v),),approximate=True)

def hill_div(p):
    q=1-p
    h=sum(-float(x)*ln(x) for x in (p,q) if x)
    return exp(h),1/(p*p+q*q)
add("two_species_hill_diversity",r"(?:ecological )?two[- ]species assemblage using Hill diversity numbers",
    {"p":Q("first species relative abundance")},
    {"d1":P("order one effective species count|Hill order one diversity"),"d2":P("order two effective species count|Hill order two diversity")},hill_div,approximate=True)

# Finance and economics are abstract mathematical models, not recommendations.
def miller(b,s,i,L):
    require(i<1)
    z=power(F(3,4)*b*s/i,F(1,3))
    return float(L)+z,float(L)+3*z
add("miller_orr_cash_model",r"(?:hypothetical )?Miller[- ]Orr stochastic cash balance model",
    {"b":PC("fixed transaction cost"),"s":P("daily net cash flow variance in squared currency units"),"i":Q("daily holding cost rate"),"L":NC("lower cash bound")},
    {"r":PC("cash return point"),"u":PC("upper cash bound")},lambda **v:miller(**v),approximate=True)

def tobin(v,r):return v/r
add("tobin_capital_q",r"(?:hypothetical )?firm evaluated using Tobin(?:'s)? q under the stated replacement cost definition",
    {"v":NC("market value of installed capital|market value of capital"),"r":PC("replacement cost of capital")},
    {"q":N("Tobin q|q ratio")},lambda **v:(tobin(**v),))

def engel(f,t):
    require(f<=t);return f/t
add("engel_food_share",r"(?:hypothetical )?household budget using Engel(?:'s)? expenditure coefficient",
    {"f":NC("food expenditure"),"t":PC("total household expenditure|total expenditure")},
    {"e":Q("Engel coefficient|food expenditure share")},lambda **v:(engel(**v),))

def baumol(T,b,i):
    require(i>0)
    q=sqrt(2*T*b/i);return q,float(T)/q
add("baumol_cash_inventory",r"(?:hypothetical )?Baumol cash inventory model with constant deterministic spending",
    {"T":PC("total cash demand per period"),"b":PC("fixed conversion cost"),"i":Q("holding cost rate")},
    {"q":PC("optimal cash withdrawal"),"n":P("continuous theoretical withdrawal frequency")},baumol,approximate=True)

def altman(x1,x2,x3,x4,x5):return F(12,10)*x1+F(14,10)*x2+F(33,10)*x3+F(6,10)*x4+x5
add("altman_original_manufacturing_score",r"(?:hypothetical )?public manufacturing firm using the original five factor Altman Z formula",
    {"x1":A("working capital to assets ratio"),"x2":A("retained earnings to assets ratio"),"x3":A("EBIT to assets ratio"),"x4":N("market equity to liabilities ratio"),"x5":N("sales to assets ratio")},
    {"z":A("Altman Z score")},lambda **v:(altman(**v),))

def modigliani(r0,rd,d,e):return r0+(r0-rd)*d/e
add("mm_no_tax_equity_return",r"(?:hypothetical )?Modigliani[- ]Miller proposition two with no taxes and constant debt return",
    {"r0":A("unlevered return","rate"),"rd":A("debt return","rate"),"d":NC("debt value"),"e":PC("equity value")},
    {"re":A("levered equity return","rate")},lambda **v:(modigliani(**v),))

# Information systems and computer science: theoretical guarantees or models.
def hll(m):
    require(m>=16 and (int(m)&(int(m)-1))==0)
    return 1.04/sqrt(m)
add("hyperloglog_error",r"(?:ideal )?HyperLogLog estimator using its asymptotic standard error approximation",
    {"m":C("register count")},
    {"e":Q("relative standard error")},lambda **v:(hll(**v),),approximate=True)

def cms(e,d):
    require(0<e<1 and 0<d<1)
    return math.ceil(math.e/float(e)),math.ceil(-ln(d))
add("count_min_sketch_dimensions",r"(?:ideal )?Count[- ]Min sketch using the standard additive error and failure guarantee dimensions",
    {"e":Q("additive error fraction|epsilon"),"d":Q("failure probability|delta")},
    {"w":C("required width"),"h":C("required depth")},cms)

def simhash(c):
    require(-1<=c<=1)
    p=1-math.acos(float(c))/math.pi
    return p,1-p
add("random_hyperplane_hash",r"(?:ideal )?random hyperplane hashing for two vectors",
    {"c":A("cosine similarity")},
    {"p":Q("same bit probability|collision probability"),"d":Q("different bit probability")},simhash,approximate=True)

def ring(n):
    return F(1,int(n)+1)
add("balanced_consistent_hash_addition",r"(?:ideal )?consistent hashing ring with equal balanced ownership where one identical node is added",
    {"n":C("previous node count|old node count")},
    {"f":Q("expected reassigned key fraction|reassigned fraction")},lambda **v:(ring(**v),))

def mathis(m,rtt,p):
    require(0<p<1)
    return 1.22*float(m)/float(rtt)/sqrt(p)
add("mathis_tcp_model",r"(?:ideal )?TCP Reno throughput under the Mathis approximation without timeout limitation",
    {"m":P("maximum segment payload","B"),"rtt":P("round trip time","s"),"p":Q("packet loss probability")},
    {"s":P("estimated payload throughput","B/s")},lambda **v:(mathis(**v),),approximate=True)

def katz(d,a,b):
    require(0<=a*d<1)
    return b/(1-a*d)
add("regular_graph_katz",r"(?:undirected )?regular graph using unnormalized Katz centrality with identical baseline",
    {"d":Z("vertex degree|regular degree"),"a":Q("attenuation factor|alpha"),"b":P("baseline centrality|beta")},
    {"x":P("shared Katz centrality|vertex Katz centrality")},lambda **v:(katz(**v),))

# Educational measurement, linguistics, psychology, music, and geography.
def fitts(a,b,d,w):
    return float(a)+float(b)*math.log2(1+float(d/w))
add("fitts_shannon",r"(?:ideal )?pointing task using Fitts(?:'s)? law in the Shannon formulation",
    {"a":N("intercept time","s"),"b":P("time per bit","s"),"d":N("target distance","m"),"w":P("target width","m")},
    {"t":N("predicted movement time","s")},lambda **v:(fitts(**v),),approximate=True)

def flesch(s,w,y):
    require(s<=w and y>=w)
    return F("206.835")-F("1.015")*w/s-F("84.6")*y/w
add("flesch_reading_ease",r"(?:English )?passage evaluated by the Flesch reading ease formula",
    {"s":C("sentence count"),"w":C("word count"),"y":C("syllable count")},
    {"f":A("Flesch reading ease score|reading ease score")},lambda **v:(flesch(**v),))

def attenuation(r,r1,r2):
    require(0<r1<=1 and 0<r2<=1 and abs(r)<=1)
    a=float(r)/sqrt(r1*r2);require(abs(a)<=1+1e-12)
    return a
add("correction_for_attenuation",r"(?:two )?measurements using the classical correction for attenuation under independent errors",
    {"r":A("observed correlation"),"r1":Q("first reliability"),"r2":Q("second reliability")},
    {"c":A("disattenuated correlation|corrected correlation")},lambda **v:(attenuation(**v),),approximate=True)

def musical(f1,f2):
    return 1200*math.log2(float(f2/f1)),f2/f1
add("musical_frequency_cents",r"(?:two )?musical frequencies using the cents interval definition",
    {"f1":P("first frequency|reference frequency","Hz"),"f2":P("second frequency|comparison frequency","Hz")},
    {"c":A("signed cents interval|interval in cents"),"r":P("frequency ratio")},musical,approximate=True)

def angoff(n1,n2,p1,p2):
    return n1*p1+n2*p2,(n1*p1+n2*p2)/(n1+n2)
add("angoff_grouped_cut",r"(?:hypothetical )?modified Angoff standard setting with two equal weight item groups differentiated by expected success rate",
    {"n1":C("first item group count"),"n2":C("second item group count"),"p1":Q("first group expected correct probability"),"p2":Q("second group expected correct probability")},
    {"c":N("expected raw passing score|recommended raw cut score"),"r":Q("expected proportional cut score")},angoff)

def rasch(t,b):
    return 1/(1+exp(b-t))
add("rasch_unit_discrimination",r"(?:ideal )?Rasch one parameter logistic response model with unit discrimination",
    {"t":A("person ability"),"b":A("item difficulty")},
    {"p":Q("correct response probability")},lambda **v:(rasch(**v),),approximate=True)

def bradford(a,n):
    require(n>=2 and n<=50)
    return a*n,a*n*n,a*(1+n+n*n)
add("bradford_three_zone_model",r"(?:ideal )?Bradford bibliometric three zone geometric journal count model",
    {"a":C("first zone journal count"),"n":C("Bradford multiplier")},
    {"b":C("second zone journal count"),"c":C("third zone journal count"),"t":C("total journal count")},bradford)


# Additional independent laws whose natural calculation families were absent
# from the preceding quantitative registries.
def kingman(r,ca,cs,t):
    require(0<=r<1)
    return r/(1-r)*(ca+cs)/2*t
add("kingman_queue",r"(?:ideal )?stationary single server queue using (?:the )?Kingman waiting time approximation",
    {"r":Q("server utilization"),"ca":N("arrival squared coefficient of variation"),"cs":N("service squared coefficient of variation"),"t":P("mean service time","s")},
    {"w":N("mean queue waiting time","s")},lambda **v:(kingman(**v),))

def taylor(C,V,n):
    require(0<n<=1)
    return power(C/V,1/n)
add("taylor_tool_life",r"(?:ideal )?machining model following Taylor(?:'s)? tool life equation in consistent units",
    {"C":P("Taylor constant"),"V":P("cutting speed in model units"),"n":P("tool life exponent")},
    {"t":P("nominal tool life in model units")},lambda **v:(taylor(**v),),approximate=True)

def washburn(g,r,c,t,m):
    require(0<c<=1)
    return sqrt(g*r*c*t/(2*m))
add("washburn_capillary",r"(?:ideal )?Washburn capillary penetration model neglecting gravity in consistent units",
    {"g":P("surface tension"),"r":P("capillary radius"),"c":A("cosine of contact angle"),"t":N("elapsed time"),"m":P("dynamic viscosity")},
    {"l":N("penetration length")},lambda **v:(washburn(**v),),approximate=True)

def kozeny(d,e):
    require(0<e<1)
    return d*d*e**3/(180*(1-e)**2)
add("kozeny_carman",r"(?:ideal )?uniform spherical packed bed using the Kozeny[- ]Carman permeability formula with coefficient 180",
    {"d":P("particle diameter","m"),"e":Q("bed porosity")},
    {"k":P("intrinsic permeability","m^2")},lambda **v:(kozeny(**v),))

def ergun(mu,rho,d,u,e):
    require(0<e<1)
    p1=150*mu*(1-e)**2*u/(d*d*e**3)
    p2=F(7,4)*rho*(1-e)*u*u/(d*e**3)
    return p1,p2,p1+p2
add("ergun_pressure_gradient",r"(?:ideal )?uniform packed bed following (?:the )?Ergun pressure drop relation in consistent units",
    {"mu":P("dynamic viscosity"),"rho":P("fluid density"),"d":P("particle diameter"),"u":N("superficial velocity"),"e":Q("bed porosity")},
    {"p1":N("viscous pressure gradient"),"p2":N("inertial pressure gradient"),"p":N("total pressure gradient")},ergun)

def lorenz(k,s,t):return k/(s*t)
add("wiedemann_franz_ratio",r"(?:ideal )?conductor following the Wiedemann[- ]Franz relation in consistent units",
    {"k":P("electronic thermal conductivity"),"s":P("electrical conductivity"),"t":P("absolute temperature","K")},
    {"l":P("Lorenz number")},lambda **v:(lorenz(**v),))

def sauter(n1,d1,n2,d2):
    return (n1*d1**3+n2*d2**3)/(n1*d1*d1+n2*d2*d2)
add("binary_sauter_mean",r"(?:ideal )?two particle size populations using the Sauter mean diameter",
    {"n1":C("first population particle count"),"d1":P("first particle diameter","m"),"n2":C("second population particle count"),"d2":P("second particle diameter","m")},
    {"d":P("Sauter mean diameter","m")},lambda **v:(sauter(**v),))

def sturges(n):return 1+math.ceil(math.log2(int(n)))
add("sturges_histogram",r"histogram planning using the ceiling form of Sturges(?:'s)? rule",
    {"n":C("sample count|observation count")},
    {"k":C("histogram bin count")},lambda **v:(sturges(**v),))

def fm(tp,fp,fn):
    require(tp+fp>0 and tp+fn>0)
    return float(tp)/sqrt((tp+fp)*(tp+fn))
add("fowlkes_mallows",r"(?:abstract )?clustering comparison using Fowlkes[- ]Mallows pair agreement",
    {"tp":Z("pairs grouped together by both"),"fp":Z("pairs grouped together only by first grouping"),"fn":Z("pairs grouped together only by second grouping")},
    {"f":N("Fowlkes[- ]Mallows index")},lambda **v:(fm(**v),),approximate=True)

def ari(tp,fp,fn,tn):
    n=tp+fp+fn+tn;require(n>0)
    d=math.isqrt(int(1+8*n));require(d*d==1+8*n)
    a,b=tp+fp,tp+fn
    expected=a*b/n
    denom=(a+b)/2-expected
    require(denom>0)
    return (tp-expected)/denom
add("adjusted_rand_pairs",r"(?:abstract )?pair agreement contingency of two clusterings using the adjusted Rand index",
    {"tp":Z("pairs together in both"),"fp":Z("pairs together only in first"),"fn":Z("pairs together only in second"),"tn":Z("pairs separated in both")},
    {"r":A("adjusted Rand index")},lambda **v:(ari(**v),))

def sheppard(v,w):
    corrected=v-w*w/12;require(corrected>=0)
    return corrected
add("sheppard_grouped_variance",r"(?:ideal )?smooth continuous distribution grouped into equal width bins using Sheppard(?:'s)? variance correction",
    {"v":N("grouped variance"),"w":P("class width")},
    {"c":N("corrected variance")},lambda **v:(sheppard(**v),))

def gwet(a,b,c,d):
    n=a+b+c+d;require(n>0)
    pa=(a+d)/n;p=(2*a+b+c)/(2*n);pe=2*p*(1-p)
    return pa,pe,(pa-pe)/(1-pe)
add("gwet_binary_ac1",r"(?:abstract )?two rater binary agreement table using Gwet AC1",
    {"a":Z("both positive count"),"b":Z("first positive only count"),"c":Z("second positive only count"),"d":Z("both negative count")},
    {"pa":Q("observed agreement"),"pe":Q("AC1 chance agreement"),"ac":A("Gwet AC1 coefficient|AC1 coefficient")},gwet)

def berger(n,d):
    require(d<=n)
    return d/n,n/d
add("berger_parker_dominance",r"(?:ecological )?abundance sample using Berger[- ]Parker dominance",
    {"n":C("total individual count"),"d":C("most abundant species individual count")},
    {"p":Q("Berger[- ]Parker dominance index"),"i":P("inverse dominance index")},berger)

def svedberg(M,v,r,N,f):
    require(v*r<1)
    return M*(1-v*r)/(N*f)
add("svedberg_relation",r"(?:ideal )?particle sedimentation using the Svedberg equation in consistent units",
    {"M":P("particle molar mass"),"v":N("partial specific volume"),"r":P("solvent density"),"N":P("Avogadro constant"),"f":P("particle friction coefficient")},
    {"s":P("sedimentation coefficient")},lambda **v:(svedberg(**v),))

def brah(a,b,c,d):
    S=(a+b+c+d)/2;require(max(a,b,c,d)<S)
    return sqrt((S-a)*(S-b)*(S-c)*(S-d))
add("brahmagupta_cyclic_quad",r"(?:nondegenerate )?cyclic quadrilateral evaluated using Brahmagupta(?:'s)? area formula",
    {"a":P("first side length","m"),"b":P("second side length","m"),"c":P("third side length","m"),"d":P("fourth side length","m")},
    {"A":P("quadrilateral area","m^2")},lambda **v:(brah(**v),),approximate=True)

def theilsen(x1,x2,x3,y1,y2,y3):
    require(x1<x2<x3)
    slope=sorted(((y2-y1)/(x2-x1),(y3-y1)/(x3-x1),(y3-y2)/(x3-x2)))[1]
    intercept=sorted((y1-slope*x1,y2-slope*x2,y3-slope*x3))[1]
    return slope,intercept
add("three_point_theil_sen",r"(?:three point )?linear data fit using the Theil[- ]Sen median slope and median residual intercept",
    {"x1":A("first predictor value"),"x2":A("second predictor value"),"x3":A("third predictor value"),"y1":A("first response value"),"y2":A("second response value"),"y3":A("third response value")},
    {"s":A("Theil[- ]Sen slope"),"i":A("median residual intercept")},theilsen)

def eotvos(r,g,d,s):return r*g*d*d/s
add("eotvos_number",r"(?:ideal )?fluid interface evaluated using the Eotvos number",
    {"r":P("density difference"),"g":P("gravitational acceleration"),"d":P("characteristic diameter"),"s":P("interfacial tension")},
    {"e":P("Eotvos number|Bond number")},lambda **v:(eotvos(**v),))

def capillary(mu,u,g):return mu*u/g
add("capillary_number",r"(?:ideal )?viscous interface evaluated using the capillary number",
    {"mu":P("dynamic viscosity"),"u":N("characteristic velocity"),"g":P("surface tension")},
    {"c":N("capillary number")},lambda **v:(capillary(**v),))

def lewis(a,D):return a/D
add("lewis_number",r"(?:ideal )?heat and mass transport evaluated using the Lewis number",
    {"a":P("thermal diffusivity","m^2/s"),"D":P("mass diffusivity","m^2/s")},
    {"l":P("Lewis number")},lambda **v:(lewis(**v),))


def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not 2<=len(choices)<=26 or len(question)>4000 or not safe_numeric_text(question,choices):
        return None
    records=[]
    try:
        for state,target in split_question(question):
            for model in MODELS:
                ts=target_roles(target,model.family)
                # Parsing complete input facts is separate from requested target.
                if len(ts)!=1 or ts[0][0] not in model.outputs:continue
                for body in scoped_states(state,model.family):
                    for obs in observation_sets(body,model.family):
                        if set(dict(obs))!=set(model.inputs):continue
                        record=(model,ts[0],obs)
                        if record not in records: records.append(record)
        if len(records)!=1:return None
        model,(key,requested),obs=records[0]
        values=model.evaluate(**dict(obs))
        if len(values)!=len(model.outputs):return None
        outputs=dict(zip(model.outputs,values))
        if any(not model.family.roles[k].allowed(v) for k,v in outputs.items()):return None
        result=outputs[key]
        i=bind(result,model.family.roles[key],requested,choices,model.approximate)
        if i is None:return None
        return i,"r41_quantitative_"+model.name+"_"+key,(
            f"explicit model={model.name}; typed complete observations={obs}; "
            f"independently derived={tuple(outputs.items())}; target={key}"),str(result)
    except (ValueError,ArithmeticError,OverflowError,TypeError,IndexError,KeyError,re.error):
        return None
