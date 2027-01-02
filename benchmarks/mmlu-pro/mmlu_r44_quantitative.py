# SPDX-License-Identifier: Apache-2.0
"""Independent R44 quantitative capabilities.

Each model states its applicability, named typed observations, target and
candidate-blind computation. Exact rational arithmetic is used unless an
explicitly approximate numerical law is declared. The fixed decision engine,
cohorts, scorer and existing proof priorities remain unchanged.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import math
import re
from mmlu_r40q_natural import Role, Family, bind, observation_sets, scoped_states, split_question, target_roles
from mmlu_r37n_numeric_guard import safe_numeric_text

@dataclass(frozen=True)
class Spec:
    family: Family
    keys: tuple
    evaluate: object
    approximate: bool
    scope: str
    sample: tuple
    expected: F

MODELS = []
_DOM = {"a":"any","p":"positive","n":"nonnegative","q":"prob","c":"positive_count","z":"count"}

def parse_role(desc):
    names, typ = desc.rsplit("@", 1)
    t, _, unit = typ.partition(":")
    if t in ("cash", "pc", "nc"):
        return Role(names, "cash", {"cash":"any","pc":"positive","nc":"nonnegative"}[t])
    return Role(names, unit or ("rate" if t=="q" else "1"), _DOM[t])

def check(test, value):
    if not test:
        raise ValueError("outside explicit model domain")
    return value

def guarded(test, op):
    if not test:
        raise ValueError("outside bounded explicit model domain")
    return op()

def add(name, scope, fields, output, calc, sample, expected, approx=False):
    if name in {m.family.name for m in MODELS}:
        raise ValueError(name)
    labels = tuple(fields.split(";"))
    keys = tuple("v"+str(i) for i in range(len(labels)))
    roles = {k:parse_role(s) for k,s in zip(keys,labels)}
    roles["out"] = parse_role(output)
    if len(sample.split()) != len(keys):
        raise ValueError("sample arity")
    MODELS.append(Spec(Family(name,re.escape(scope),roles,()),keys,calc,approx,
                       scope,tuple(F(x) for x in sample.split()),F(expected)))

# Business, finance and accounting. Rates are explicitly fractions or percent;
# periods, cash flows and quantities are scoped to the stated model.
add("business_operating_leverage","single product linear cost volume profit model",
    "sales revenue@pc;variable cost@nc;fixed cost@nc","degree of operating leverage@a",
    lambda s,v,f:check(s>v+f,(s-v)/(s-v-f)),"1000 400 300","2")
add("cash_conversion_cycle","working capital cycle",
    "days inventory outstanding@n;days sales outstanding@n;days payable outstanding@n","cash conversion cycle@a",
    lambda i,r,p:i+r-p,"40 30 20","50")
add("operating_cycle","inventory and receivable operating cycle",
    "days inventory outstanding@n;days sales outstanding@n","operating cycle@n",
    lambda i,r:i+r,"40 30","70")
add("receivables_turnover","annual trade receivables turnover calculation",
    "net credit sales@nc;average trade receivables@pc","receivables turnover@n",
    lambda s,r:s/r,"1200 300","4")
add("payables_turnover","annual trade payables turnover using credit purchases",
    "net credit purchases@nc;average trade payables@pc","payables turnover@n",
    lambda s,r:s/r,"1800 300","6")
add("inventory_turnover","annual inventory turnover based on cost of goods sold",
    "cost of goods sold@nc;average inventory@pc","inventory turnover@n",
    lambda s,r:s/r,"1200 200","6")
add("fixed_asset_turnover","fixed asset turnover ratio calculation",
    "net sales@nc;average net fixed assets@pc","fixed asset turnover@n",
    lambda s,a:s/a,"1500 500","3")
add("cash_interest_coverage","cash interest coverage ratio calculation",
    "operating cash flow before interest and tax@a;cash interest paid@p","cash interest coverage@a",
    lambda c,i:c/i,"300 50","6")
add("gross_margin_return_inventory","gross margin return on inventory investment",
    "gross profit@nc;average inventory cost@pc","gross margin return on inventory investment@n",
    lambda g,i:g/i,"240 120","2")
add("price_book_equity","market price to book equity ratio",
    "market price per share@pc;book value per share@pc","price to book ratio@p",
    lambda p,b:p/b,"40 20","2")
add("enterprise_value_sales","enterprise value to sales valuation multiple",
    "enterprise value@pc;annual sales@pc","enterprise value to sales ratio@p",
    lambda e,s:e/s,"500 100","5")
add("retention_growth","constant return on equity internal retention model",
    "earnings retention fraction@q;return on equity@q","sustainable growth approximation@q",
    lambda b,r:b*r,"0.6 0.2","0.12")
add("dividend_coverage","constant share dividend coverage ratio",
    "earnings per share@pc;dividend per share@pc","dividend coverage ratio@p",
    lambda e,d:e/d,"3 1","3")
add("discounted_payoff","single future certain cash flow discounted annually",
    "future cash flow@cash;annual discount rate@q;years to payment@z","present value@cash",
    lambda c,r,n:guarded(n<=100,lambda:c/(1+r)**int(n)),"1210 0.1 2","1000")
add("annualized_growth","constant annual compound growth between positive values",
    "starting value@p;ending value@p;elapsed years@c","annual compound growth rate@a",
    lambda a,b,n:check(n<=100,(float(b/a)**(1/int(n)))-1),"100 121 2","0.1",True)
add("effective_discount","single period commercial discount credited upfront",
    "face value@pc;discount amount@nc","effective interest rate@a",
    lambda f,d:check(d<f,d/(f-d)),"110 10","0.1")
add("nominal_to_real_rate","exact Fisher relation for one period",
    "nominal return rate@a;inflation rate@a","real return rate@a",
    lambda n,i:check(i>-1 and n>-1,(1+n)/(1+i)-1),"0.155 0.05","0.1")
add("bond_current_yield","annual coupon bond current yield calculation",
    "annual coupon amount@nc;current bond price@pc","current yield@a",
    lambda c,p:c/p,"60 800","0.075")
add("portfolio_beta_two","two asset portfolio beta relative to same market",
    "first asset weight@q;first asset beta@a;second asset beta@a","portfolio beta@a",
    lambda w,a,b:w*a+(1-w)*b,"0.25 2 1","1.25")
add("bond_duration_dollar","bond first order modified duration approximation",
    "modified duration@n;bond value@pc;yield change@a","estimated value change@cash",
    lambda d,v,y:-d*v*y,"4 1000 0.01","-40")
add("investment_alpha","benchmark adjusted portfolio return using CAPM",
    "portfolio return@a;risk free return@a;market return@a;portfolio beta@a","Jensen alpha@a",
    lambda p,r,m,b:p-(r+b*(m-r)),"0.13 0.02 0.08 1.5","0.02")
add("straight_line_book","straight line asset depreciation with full years",
    "acquisition cost@pc;residual value@nc;useful life@c;elapsed full years@z","remaining book value@nc",
    lambda c,s,n,t:check(s<=c and t<=n,c-(c-s)*t/n),"1000 100 5 2","640")
add("units_production_depreciation","units of production depreciation method",
    "depreciable amount@nc;total estimated production@c;current period production@z","period depreciation@nc",
    lambda d,n,x:check(x<=n,d*x/n),"900 300 100","300")
add("inventory_gross_profit","gross profit method inventory estimate",
    "goods available for sale at cost@nc;net sales@nc;gross margin fraction@q","estimated closing inventory@nc",
    lambda a,s,g:check(a>=s*(1-g),a-s*(1-g)),"800 500 0.2","400")
add("cash_budget_deficit","single period cash budget with minimum reserve",
    "opening cash@nc;cash receipts@nc;cash payments@nc;minimum cash reserve@nc","required borrowing@nc",
    lambda b,r,p,m:max(F(0),p+m-b-r),"100 200 350 20","70")
add("relevant_cost_make_buy","single period make or buy comparison with avoidable costs",
    "avoidable making cost@nc;purchase cost@nc;freed capacity benefit@nc","net advantage of buying@cash",
    lambda m,b,g:m-b+g,"120 150 60","30")
add("sales_mix_margin","two product fixed sales mix contribution model",
    "first product mix fraction@q;first unit contribution@cash;second unit contribution@cash","weighted unit contribution@cash",
    lambda w,a,b:w*a+(1-w)*b,"0.25 12 4","6")
add("material_price_variance","standard costing material price variance at actual quantity",
    "actual quantity@n;actual unit price@nc;standard unit price@nc","unfavorable material price variance@cash",
    lambda q,a,s:q*(a-s),"100 5 4","100")
add("material_quantity_variance","standard costing material quantity variance at standard price",
    "actual quantity@n;allowed standard quantity@n;standard unit price@nc","unfavorable material quantity variance@cash",
    lambda a,s,p:(a-s)*p,"110 100 4","40")
add("labor_rate_variance","standard costing direct labor rate variance",
    "actual hours@n;actual hourly rate@nc;standard hourly rate@nc","unfavorable labor rate variance@cash",
    lambda h,a,s:h*(a-s),"80 18 15","240")
add("labor_efficiency_variance","standard costing direct labor efficiency variance",
    "actual hours@n;allowed standard hours@n;standard hourly rate@nc","unfavorable labor efficiency variance@cash",
    lambda a,s,r:(a-s)*r,"90 80 15","150")
add("economic_value_added","economic value added with after tax operating profit",
    "net operating profit after tax@cash;invested capital@nc;weighted average cost of capital@q","economic value added@cash",
    lambda p,c,r:p-c*r,"150 1000 0.1","50")
add("tax_shield_interest","simple corporate interest tax shield with full deductibility",
    "interest expense@nc;corporate tax rate@q","tax shield@nc",
    lambda i,t:i*t,"60 0.25","15")
add("capital_recovery","uniform end of period capital recovery factor",
    "initial investment@pc;periodic interest rate@q;payment count@c","periodic capital recovery amount@pc",
    lambda p,r,n:guarded(n<=100,lambda:p/n if r==0 else p*r/(1-(1+r)**(-int(n)))),"300 0 3","100")

# Economics and public policy, with explicit market/model assumptions.
add("tax_incidence_elasticities","small unit tax competitive market elasticity incidence",
    "absolute demand elasticity@p;supply elasticity@p","buyer share of tax burden@q",
    lambda d,s:s/(d+s),"2 6","0.75")
add("laspeyres_two","two goods Laspeyres price index with base quantities",
    "first base quantity@n;second base quantity@n;first base price@pc;second base price@pc;first current price@pc;second current price@pc","Laspeyres price index@p",
    lambda a,b,p,q,r,s:check(a+b>0,100*(a*r+b*s)/(a*p+b*q)),"2 1 4 2 5 4","140")
add("paasche_two","two goods Paasche price index with current quantities",
    "first current quantity@n;second current quantity@n;first base price@pc;second base price@pc;first current price@pc;second current price@pc","Paasche price index@p",
    lambda a,b,p,q,r,s:check(a+b>0,100*(a*r+b*s)/(a*p+b*q)),"1 3 4 2 5 5","200")
add("arc_elasticity","two point midpoint elasticity of demand calculation",
    "first quantity@p;second quantity@p;first price@pc;second price@pc","absolute arc demand elasticity@n",
    lambda q,Q,p,P:check(p!=P,abs((Q-q)/(Q+q)/((P-p)/(P+p)))),"60 40 5 10","0.6")
add("marginal_revenue_linear","linear inverse demand monopoly with constant slope",
    "demand intercept@pc;absolute demand slope@p;quantity@n","marginal revenue@cash",
    lambda a,b,q:a-2*b*q,"100 4 10","20")
add("monopoly_optimum_linear","linear inverse demand monopoly with constant marginal cost",
    "demand intercept@pc;absolute demand slope@p;marginal cost@nc","interior profit maximizing quantity@p",
    lambda a,b,c:check(a>c,(a-c)/(2*b)),"100 2 20","20")
add("cournot_symmetric","two identical Cournot firms with linear demand and constant marginal cost",
    "demand intercept@pc;absolute demand slope@p;common marginal cost@nc","equilibrium output per firm@p",
    lambda a,b,c:check(a>c,(a-c)/(3*b)),"100 2 10","15")
add("deadweight_linear_tax","linear supply demand per unit tax with observed quantity loss",
    "tax per unit@nc;quantity reduction@n","deadweight loss@nc",
    lambda t,q:t*q/2,"10 30","150")
add("gdp_deflator","national output price deflator for same year",
    "nominal gross domestic product@pc;real gross domestic product@pc","GDP deflator@p",
    lambda n,r:100*n/r,"1200 1000","120")
add("unemployment_rate","civilian labor force measured by employed and unemployed",
    "employed count@z;unemployed count@z","unemployment rate@q",
    lambda e,u:check(e+u>0,u/(e+u)),"90 10","0.1")
add("participation_rate","working age population and civilian labor force",
    "labor force count@z;working age population@c","labor force participation rate@q",
    lambda l,p:check(l<=p,l/p),"60 100","0.6")
add("dependency_ratio","population dependency ratio with age groups partitioned",
    "dependent population@z;working age population@c","dependency ratio@n",
    lambda d,w:d/w,"30 60","0.5")
add("terms_trade","export and import price index terms of trade",
    "export price index@p;import price index@p","terms of trade index@p",
    lambda e,i:100*e/i,"120 80","150")
add("real_exchange_rate","real exchange rate using domestic currency per foreign unit convention",
    "nominal exchange rate@p;foreign price index@p;domestic price index@p","real exchange rate@p",
    lambda e,f,d:e*f/d,"2 90 120","1.5")
add("money_velocity","equation of exchange with consistent period flow",
    "nominal output@pc;money stock@pc","income velocity@p",
    lambda y,m:y/m,"1200 300","4")
add("money_multiplier_cash","fractional reserve money multiplier with currency deposit and excess reserve ratios",
    "currency deposit ratio@n;required reserve ratio@q;excess reserve ratio@q","money multiplier@p",
    lambda c,r,e:check(c+r+e>0,(1+c)/(c+r+e)),"0.2 0.1 0.1","3")
add("structural_balance","simple cyclically adjusted budget balance",
    "actual budget balance@cash;cyclical budget component@cash","structural budget balance@cash",
    lambda b,c:b-c,"-50 -30","-20")
add("effective_protection","single intermediate input tariff effective protection model",
    "final good tariff rate@q;input tariff rate@q;free trade input share@q","effective protection rate@a",
    lambda f,i,s:check(s<1,(f-i*s)/(1-s)),"0.2 0.1 0.5","0.3")

# Computing, algorithms and information systems. Counts are integer verified.
add("direct_cache_tag","direct mapped byte addressed cache with power of two sizes",
    "address bits@c;index bits@z;offset bits@z","tag bits@z",
    lambda a,i,o:check(a>=i+o,a-i-o),"32 8 6","18")
add("page_table_bits","single level virtual memory with power of two pages",
    "virtual address width in bits@c;page offset bits@z","virtual page number bits@z",
    lambda a,p:check(a>=p,a-p),"48 12","36")
add("page_table_entries","single level complete page table for virtual page number width",
    "virtual page number bits@z","page table entry count@c",
    lambda b:guarded(b<=60,lambda:2**int(b)),"10","1024")
add("disk_capacity_raw","uniform disk geometry without encoding overhead",
    "surface count@c;tracks per surface@c;sectors per track@c;bytes per sector@c","raw capacity in bytes@c",
    lambda a,b,c,d:a*b*c*d,"2 100 50 512","5120000")
add("raid_mirror_pairs","RAID ten mirrored pairs of equal drives with no spare",
    "drive count@c;capacity per drive@p","usable capacity@p",
    lambda n,c:check(n%2==0 and n>=2,n*c/2),"6 2","6")
add("raid6_capacity","RAID six of equal drives with two parity equivalents and no spare",
    "drive count@c;capacity per drive@p","usable capacity@p",
    lambda n,c:check(n>=4,(n-2)*c),"6 4","16")
add("packet_serialization","constant bit rate link single packet with no other delays",
    "packet bits@c;link bits per second@p","serialization delay in seconds@p",
    lambda b,r:b/r,"8000 1000000","0.008")
add("bdp","constant bit rate path bandwidth delay product",
    "link bits per second@p;round trip time in seconds@p","bandwidth delay product in bits@p",
    lambda r,t:r*t,"1000000 0.04","40000")
add("framing_efficiency","fixed payload and header frame format",
    "payload bytes@c;header bytes@z","payload efficiency@q",
    lambda p,h:p/(p+h),"1000 250","0.8")
add("scan_disk","disk linear scan from one end with uniformly spaced request positions",
    "total track distance@n;seek time per track@n","total seek time@n",
    lambda d,t:d*t,"120 2","240")
add("binary_tree_perfect_nodes","perfect binary tree with root at depth zero",
    "tree height in edges@z","node count@c",
    lambda h:guarded(h<=60,lambda:2**(int(h)+1)-1),"4","31")
add("binary_tree_leaves","perfect binary tree with root at depth zero",
    "tree height in edges@z","leaf count@c",
    lambda h:guarded(h<=60,lambda:2**int(h)),"4","16")
add("full_binary_leaf_count","finite full binary tree where each internal node has exactly two children",
    "internal node count@z","leaf count@c",
    lambda i:i+1,"12","13")
add("complete_undirected_graph","simple complete undirected graph without loops",
    "vertex count@z","edge count@z",
    lambda n:n*(n-1)/2,"8","28")
add("complete_directed_graph","complete directed graph with both directions and no loops",
    "vertex count@z","directed edge count@z",
    lambda n:n*(n-1),"8","56")
add("simple_bipartite_capacity","simple complete bipartite graph",
    "first part vertex count@z;second part vertex count@z","edge count@z",
    lambda a,b:a*b,"5 6","30")
add("hypercube_edges","undirected binary hypercube graph",
    "dimension count@z","edge count@z",
    lambda d:guarded(d<=60,lambda:0 if d==0 else d*2**(int(d)-1)),"5","80")
add("directed_graph_degree","finite directed graph counting each arc once at its source",
    "arc count@z;vertex count@c","mean outdegree@n",
    lambda a,n:a/n,"20 5","4")
add("hamming_bound","binary code with single error syndrome positions",
    "data bit count@c;parity bit count@c","codeword bit count@c",
    lambda d,p:check(p<=60 and 2**int(p)>=d+p+1,d+p),"4 3","7")
add("two_complement_count","fixed width twos complement integer representation",
    "bit width@c","minimum representable integer@a",
    lambda n:guarded(n<=60,lambda:-2**(int(n)-1)),"8","-128")
add("two_complement_max","fixed width twos complement integer representation",
    "bit width@c","maximum representable integer@a",
    lambda n:guarded(n<=60,lambda:2**(int(n)-1)-1),"8","127")
add("bitmap_storage","uncompressed bitmap with fixed bits per pixel and no padding",
    "width in pixels@c;height in pixels@c;bits per pixel@c","image size in bits@c",
    lambda w,h,b:w*h*b,"640 480 24","7372800")
add("pcm_bitrate","uncompressed PCM audio with fixed samples and no overhead",
    "sample rate per second@c;bits per sample@c;channel count@c","audio bits per second@c",
    lambda s,b,c:s*b*c,"48000 16 2","1536000")
add("uniform_symbol_entropy","uniform distribution over equiprobable symbols",
    "symbol count@c","Shannon entropy in bits@n",
    lambda n:math.log2(float(n)),"8","3",True)
add("binary_source_entropy","binary source with independent outcomes",
    "first outcome probability@q","Shannon entropy in bits@n",
    lambda p:0 if p in (0,1) else -float(p)*math.log2(float(p))-float(1-p)*math.log2(float(1-p)),"0.5","1",True)
add("direct_sample_alias","first Nyquist zone alias of sampled real sinusoid",
    "signal frequency@p;sampling frequency@p","aliased frequency@n",
    lambda f,s:abs(f-round(f/s)*s),"70 100","30")
add("tree_prefix_code_length","full fixed length binary symbol code",
    "symbol count@c","minimum bits per symbol@z",
    lambda n:(int(n)-1).bit_length(),"17","5")
add("array_row_major","zero based row major rectangular array with fixed elements",
    "base byte address@z;column count@c;row index@z;column index@z;element size in bytes@c","element byte address@z",
    lambda a,c,i,j,s:check(j<c,a+(i*c+j)*s),"1000 10 2 3 4","1092")
add("array_column_major","zero based column major rectangular array with fixed elements",
    "base byte address@z;row count@c;row index@z;column index@z;element size in bytes@c","element byte address@z",
    lambda a,r,i,j,s:check(i<r,a+(j*r+i)*s),"1000 10 2 3 4","1128")

# Statistics, epidemiological aggregate measures and psychometrics.
add("sample_cv","positive mean sample dispersion coefficient",
    "sample mean@p;sample standard deviation@n","coefficient of variation@n",
    lambda m,s:s/m,"50 5","0.1")
add("pooled_mean","combined mean of two disjoint samples",
    "first sample size@c;first sample mean@a;second sample size@c;second sample mean@a","combined mean@a",
    lambda n,a,m,b:(n*a+m*b)/(n+m),"10 4 30 8","7")
add("weighted_mean_two","two group weighted mean with positive total weight",
    "first weight@n;first value@a;second weight@n;second value@a","weighted mean@a",
    lambda w,a,v,b:check(w+v>0,(w*a+v*b)/(w+v)),"1 10 3 2","4")
add("pooled_sample_variance","two independent samples assuming common population variance",
    "first sample size@c;first sample variance@n;second sample size@c;second sample variance@n","pooled sample variance@n",
    lambda n,a,m,b:check(n>=2 and m>=2,((n-1)*a+(m-1)*b)/(n+m-2)),"3 4 5 10","8")
add("paired_change","paired difference score summary for two correlated measurements",
    "first variance@n;second variance@n;covariance@a","difference variance@n",
    lambda a,b,c:check(c*c<=a*b,a+b-2*c),"9 4 3","7")
add("z_to_scale","standard score linear conversion to target scale",
    "standard score@a;target scale mean@a;target scale standard deviation@p","converted score@a",
    lambda z,m,s:m+z*s,"2 50 10","70")
add("point_biserial","binary grouping point biserial correlation with population standard deviation convention",
    "positive group mean@a;negative group mean@a;population standard deviation@p;positive group fraction@q","point biserial correlation@a",
    lambda a,b,s,p:check(0<p<1,(float((a-b)/s))*math.sqrt(float(p*(1-p)))),"70 50 20 0.5","0.5",True)
add("standard_error_prop","independent Bernoulli sample proportion standard error",
    "success probability@q;sample size@c","standard error@n",
    lambda p,n:math.sqrt(float(p*(1-p)/n)),"0.5 100","0.05",True)
add("standard_error_mean","independent identically distributed sample mean standard error",
    "population standard deviation@n;sample size@c","standard error@n",
    lambda s,n:float(s)/math.sqrt(float(n)),"12 36","2",True)
add("design_effect_cluster","equal size cluster sample with intraclass correlation approximation",
    "cluster size@c;intraclass correlation@q","design effect@p",
    lambda m,r:1+(m-1)*r,"11 0.1","2")
add("effective_cluster_n","equal size cluster sample effective sample size using design effect",
    "total sample size@c;design effect@p","effective sample size@p",
    lambda n,d:n/d,"240 2","120")
add("risk_ratio_aggregate","two cohort binary event aggregate comparison",
    "exposed event count@z;exposed participant count@c;unexposed event count@c;unexposed participant count@c","risk ratio@n",
    lambda a,n,b,m:check(a<=n and b<=m,(a/n)/(b/m)),"20 100 10 100","2")
add("risk_difference_aggregate","two cohort binary event aggregate comparison",
    "exposed event count@z;exposed participant count@c;unexposed event count@z;unexposed participant count@c","risk difference@a",
    lambda a,n,b,m:check(a<=n and b<=m,a/n-b/m),"20 100 10 100","0.1")
add("incidence_density_aggregate","aggregate incidence density with person time",
    "new event count@z;person years at risk@p","incidence rate per person year@n",
    lambda a,t:a/t,"30 150","0.2")
add("case_fatality_aggregate","closed completed illness case aggregate",
    "deaths among cases@z;completed case count@c","case fatality fraction@q",
    lambda d,c:check(d<=c,d/c),"2 50","0.04")
add("attributable_fraction","exposed attributable fraction under causal risk ratio model",
    "causal risk ratio@p","attributable fraction among exposed@q",
    lambda r:check(r>=1,(r-1)/r),"4","0.75")
add("population_attrib_fraction","population attributable fraction with single exposure and causal risk ratio",
    "exposure prevalence@q;causal risk ratio@p","population attributable fraction@q",
    lambda p,r:check(r>=1,p*(r-1)/(1+p*(r-1))),"0.25 3","1/3")
add("test_parallel_sensitivity","two conditionally independent tests with parallel classification",
    "first test sensitivity@q;second test sensitivity@q","combined sensitivity@q",
    lambda a,b:1-(1-a)*(1-b),"0.8 0.5","0.9")
add("test_serial_specificity","two conditionally independent tests with serial classification",
    "first test specificity@q;second test specificity@q","combined specificity@q",
    lambda a,b:1-(1-a)*(1-b),"0.8 0.5","0.9")
add("posterior_ppv","binary diagnostic model with population prevalence",
    "sensitivity@q;specificity@q;prevalence@q","positive predictive value@q",
    lambda s,c,p:check(s*p+(1-c)*(1-p)>0,s*p/(s*p+(1-c)*(1-p))),"0.9 0.9 0.1","0.5")
add("posterior_npv","binary diagnostic model with population prevalence",
    "sensitivity@q;specificity@q;prevalence@q","negative predictive value@q",
    lambda s,c,p:check(c*(1-p)+(1-s)*p>0,c*(1-p)/(c*(1-p)+(1-s)*p)),"0.9 0.9 0.9","0.5")
add("brier_two","two binary probabilistic predictions with observed outcomes",
    "first forecast probability@q;first outcome@z;second forecast probability@q;second outcome@z","mean Brier score@q",
    lambda p,a,q,b:check(a<=1 and b<=1,((p-a)**2+(q-b)**2)/2),"0.9 1 0.8 0","0.325")
add("balanced_accuracy","binary classifier with class conditional correctness rates",
    "sensitivity@q;specificity@q","balanced accuracy@q",
    lambda s,c:(s+c)/2,"0.8 0.6","0.7")
add("harmonic_f1","binary classifier with nonzero precision and recall sum",
    "precision@q;recall@q","F1 score@q",
    lambda p,r:check(p+r>0,2*p*r/(p+r)),"0.8 0.4","8/15")
add("jaccard_binary","two finite positive sets with aggregate overlap counts",
    "intersection count@z;first set size@z;second set size@z","Jaccard similarity@q",
    lambda i,a,b:check(i<=min(a,b) and a+b>i,i/(a+b-i)),"3 4 5","0.5")
add("dice_binary","two finite positive sets with aggregate overlap counts",
    "intersection count@z;first set size@z;second set size@z","Dice similarity@q",
    lambda i,a,b:check(i<=min(a,b) and a+b>0,2*i/(a+b)),"3 4 8","0.5")
add("item_difficulty_binary","dichotomous test item with valid response count",
    "correct response count@z;valid response count@c","item difficulty proportion@q",
    lambda a,n:check(a<=n,a/n),"36 60","0.6")
add("item_discrimination","upper and lower equal groups item discrimination index",
    "upper group correct count@z;lower group correct count@z;group size@c","item discrimination index@a",
    lambda a,b,n:check(max(a,b)<=n,(a-b)/n),"18 6 20","0.6")
add("split_half_reliability","parallel test halves using Spearman Brown correction",
    "half test correlation@q","whole test reliability@q",
    lambda r:2*r/(1+r),"0.5","2/3")
add("measurement_sem","classical test theory standard error of measurement",
    "observed score standard deviation@n;reliability coefficient@q","standard error of measurement@n",
    lambda s,r:float(s)*math.sqrt(float(1-r)),"10 0.75","5",True)
add("cronbach_alpha_average","standardized items with common mean interitem correlation",
    "item count@c;mean interitem correlation@a","standardized alpha@a",
    lambda n,r:check(n>=2 and -1/(n-1)<r<=1,n*r/(1+(n-1)*r)),"4 0.5","0.8")
add("gain_normalized","normalized learning gain on bounded score scale",
    "pretest score@n;posttest score@n;maximum score@p","normalized gain@a",
    lambda a,b,m:check(a<m and b<=m,(b-a)/(m-a)),"40 70 100","0.5")
add("odds_ratio_aggregate","two by two contingency table with positive denominator cells",
    "first exposed count@z;first unexposed count@c;second exposed count@c;second unexposed count@z","odds ratio@n",
    lambda a,b,c,d:a*d/(b*c),"12 6 3 6","4")

# Operations and management process measures.
add("takt_time","production demand takt time for same planning period",
    "available production minutes@p;required units@c","takt time per unit in minutes@p",
    lambda t,n:t/n,"480 120","4")
add("oee","overall equipment effectiveness with availability performance and quality fractions",
    "availability fraction@q;performance fraction@q;quality fraction@q","overall equipment effectiveness@q",
    lambda a,p,q:a*p*q,"0.8 0.9 1","0.72")
add("cycle_yield","two independent sequential manufacturing steps without rework",
    "first step yield@q;second step yield@q","rolled throughput yield@q",
    lambda a,b:a*b,"0.8 0.9","0.72")
add("reorder_point","constant demand deterministic lead time with explicit safety stock",
    "daily demand@n;lead time in days@n;safety stock@n","reorder point@n",
    lambda d,t,s:d*t+s,"20 5 30","130")
add("pooling_safety_stock","two independent identical demand streams with normal aggregate approximation",
    "individual safety stock@n","pooled safety stock@n",
    lambda s:math.sqrt(2)*float(s),"100","141.4213562373",True)
add("resource_utilization","single resource observed processing and available time",
    "processing time@n;available time@p","resource utilization@q",
    lambda p,a:check(p<=a,p/a),"30 40","0.75")
add("unit_equivalent_output","weighted average process costing equivalent units for conversion",
    "completed units@z;unfinished units@z;unfinished completion fraction@q","equivalent units@n",
    lambda c,u,p:c+u*p,"100 50 0.4","120")
add("schedule_performance","earned value management schedule performance ratio",
    "earned value@nc;planned value@pc","schedule performance index@n",
    lambda e,p:e/p,"80 100","0.8")
add("cost_performance","earned value management cost performance ratio",
    "earned value@nc;actual cost@pc","cost performance index@n",
    lambda e,a:e/a,"80 100","0.8")
add("estimate_completion","earned value estimate at completion assuming future work at budget rate",
    "actual cost@nc;budget at completion@nc;earned value@nc","estimate at completion@nc",
    lambda a,b,e:check(e<=b,a+b-e),"300 1000 400","900")
add("process_cp","stable normal process width capability index",
    "upper specification limit@a;lower specification limit@a;process standard deviation@p","process capability Cp@p",
    lambda u,l,s:check(u>l,(u-l)/(6*s)),"18 6 1","2")
add("process_cpk","stable normal process centering capability index",
    "upper specification limit@a;lower specification limit@a;process mean@a;process standard deviation@p","process capability Cpk@a",
    lambda u,l,m,s:check(u>l,min(u-m,m-l)/(3*s)),"18 6 9 1","1")
add("defects_per_million","quality defect count with equal opportunities per unit",
    "defect count@z;unit count@c;opportunities per unit@c","defects per million opportunities@n",
    lambda d,n,o:check(d<=n*o,1000000*d/(n*o)),"10 100 5","20000")
add("weighted_defect_loss","two defect classes with nonoverlapping cost accounting",
    "first defect count@z;first cost per defect@nc;second defect count@z;second cost per defect@nc","total defect cost@nc",
    lambda a,c,b,d:a*c+b*d,"4 5 2 10","40")
add("expected_regret_binary","two outcome decision with given probabilities and regrets",
    "first outcome probability@q;first outcome regret@nc;second outcome regret@nc","expected regret@nc",
    lambda p,a,b:p*a+(1-p)*b,"0.25 12 4","6")

# Mathematics and general quantitative relations.
add("geometric_series_finite","finite geometric series with first term and common ratio",
    "first term@a;common ratio@a;term count@c","series sum@a",
    lambda a,r,n:guarded(n<=64,lambda:a*n if r==1 else a*(1-r**int(n))/(1-r)),"3 2 4","45")
add("arithmetic_series","finite arithmetic sequence",
    "first term@a;common difference@a;term count@c","series sum@a",
    lambda a,d,n:n*(2*a+(n-1)*d)/2,"3 2 5","35")
add("harmonic_mean_two","two positive observations harmonic mean",
    "first value@p;second value@p","harmonic mean@p",
    lambda a,b:2*a*b/(a+b),"2 6","3")
add("weighted_population_variance_two","two point distribution with weights summing to one",
    "first value@a;second value@a;first probability@q","population variance@n",
    lambda a,b,p:p*(1-p)*(a-b)**2,"2 6 0.25","3")
add("probability_at_least_one","independent repeated identical Bernoulli trials",
    "success probability@q;trial count@z","probability of at least one success@q",
    lambda p,n:guarded(n<=100,lambda:1-(1-p)**int(n)),"0.5 3","0.875")
add("binomial_exact_count","independent identical Bernoulli trials with target count",
    "trial count@c;success count@z;success probability@q","exact success count probability@q",
    lambda n,k,p:guarded(k<=n<=100,lambda:math.comb(int(n),int(k))*p**int(k)*(1-p)**int(n-k)),"4 2 0.5","0.375")
add("hypergeometric_exact","simple random sample without replacement from binary population",
    "population size@c;success population count@z;sample size@z;sample success count@z","exact sample probability@q",
    lambda N,K,n,k:guarded(N<=1000 and K<=N and n<=N and k<=K and k<=n and n-k<=N-K,lambda:F(math.comb(int(K),int(k))*math.comb(int(N-K),int(n-k)),math.comb(int(N),int(n)))),"10 4 2 1","8/15")
add("negative_binomial_wait","independent Bernoulli trials until first success",
    "success probability@p","expected trials to first success@p",
    lambda p:check(p<=1,1/p),"0.25","4")
add("birthday_no_collision","independent uniform draws over finite categories",
    "category count@c;draw count@z","probability all categories distinct@q",
    lambda m,n:guarded(n<=1000,lambda:F(0) if n>m else math.prod((m-i)/m for i in range(int(n)))),"4 2","0.75")
add("permutation_count","ordered selection without replacement from distinct objects",
    "object count@c;selection count@z","permutation count@c",
    lambda n,k:guarded(k<=n<=100,lambda:math.perm(int(n),int(k))),"5 2","20")
add("combination_count","unordered selection without replacement from distinct objects",
    "object count@c;selection count@z","combination count@c",
    lambda n,k:guarded(k<=n<=100,lambda:math.comb(int(n),int(k))),"5 2","10")
add("multiset_combination_count","unordered selection with replacement from distinct types",
    "type count@c;selection count@z","multiset combination count@c",
    lambda n,k:guarded(n+k<=100,lambda:math.comb(int(n+k-1),int(k))),"3 4","15")
add("inclusion_exclusion_three","three finite sets with inclusive pairwise intersections",
    "first set size@z;second set size@z;third set size@z;first second intersection@z;first third intersection@z;second third intersection@z;triple intersection@z","union size@z",
    lambda a,b,c,d,e,f,g:check(g<=min(d,e,f) and min(a-d-e+g,b-d-f+g,c-e-f+g)>=0,a+b+c-d-e-f+g),"10 12 8 3 2 1 1","25")
add("bayes_two_hypotheses","two exhaustive mutually exclusive hypotheses and observed evidence",
    "first hypothesis prior@q;first hypothesis evidence likelihood@q;second hypothesis evidence likelihood@q","first hypothesis posterior@q",
    lambda p,a,b:check(p*a+(1-p)*b>0,p*a/(p*a+(1-p)*b)),"0.25 0.6 0.2","0.5")
add("two_state_transition","two state Markov chain with alternative state complement",
    "initial first state probability@q;first to first transition probability@q;second to first transition probability@q","next first state probability@q",
    lambda p,a,b:p*a+(1-p)*b,"0.5 0.8 0.4","0.6")
add("stationary_two_state","two state Markov chain with positive switching rates",
    "first to second transition probability@p;second to first transition probability@p","stationary first state probability@q",
    lambda a,b:check(max(a,b)<=1,b/(a+b)),"0.2 0.6","0.75")
add("triangle_law_cosines","triangle with two positive sides and included angle cosine",
    "first side length@p;second side length@p;included angle cosine@a","opposite side length@p",
    lambda a,b,c:check(-1<c<1,math.sqrt(float(a*a+b*b-2*a*b*c))),"3 4 0","5",True)
add("distance_coordinates","two points in Cartesian plane with common units",
    "first point x@a;first point y@a;second point x@a;second point y@a","Euclidean distance@n",
    lambda x,y,a,b:math.sqrt(float((a-x)**2+(b-y)**2)),"0 0 3 4","5",True)
add("section_point_x","point internal division of line segment by fraction from first endpoint",
    "first x coordinate@a;second x coordinate@a;fraction from first endpoint@q","interpolated x coordinate@a",
    lambda a,b,t:a+(b-a)*t,"2 10 0.25","4")
add("trapezoidal_integral_two","single interval trapezoidal numerical integration",
    "left x coordinate@a;right x coordinate@a;left function value@a;right function value@a","integral approximation@a",
    lambda a,b,f,g:check(b>a,(b-a)*(f+g)/2),"0 2 1 3","4")
add("simpson_integral_three","single Simpson one third integration with equally spaced midpoint",
    "left x coordinate@a;right x coordinate@a;left function value@a;midpoint function value@a;right function value@a","integral approximation@a",
    lambda a,b,f,m,g:check(b>a,(b-a)*(f+4*m+g)/6),"0 2 0 1 4","8/3")
add("newton_single","one Newton root iteration with nonzero derivative",
    "current approximation@a;function value@a;derivative value@a","next approximation@a",
    lambda x,f,d:check(d!=0,x-f/d),"2 2 4","1.5")
add("linear_interpolate","linear interpolation between two ordered scalar observations",
    "first x coordinate@a;second x coordinate@a;first y coordinate@a;second y coordinate@a;target x coordinate@a","interpolated y coordinate@a",
    lambda a,b,f,g,x:check(a<b and a<=x<=b,f+(g-f)*(x-a)/(b-a)),"0 4 2 10 1","4")
add("determinant_2x2","two by two real matrix with named entries",
    "top left entry@a;top right entry@a;bottom left entry@a;bottom right entry@a","determinant@a",
    lambda a,b,c,d:a*d-b*c,"4 2 3 5","14")
add("trace_2x2","two by two real matrix with diagonal entries",
    "first diagonal entry@a;second diagonal entry@a","matrix trace@a",
    lambda a,b:a+b,"4 5","9")
add("cross_product_z","two planar vectors embedded in three dimensions",
    "first x component@a;first y component@a;second x component@a;second y component@a","cross product z component@a",
    lambda a,b,c,d:a*d-b*c,"3 2 1 4","10")
add("dot_product_two","two planar vectors with common basis",
    "first x component@a;first y component@a;second x component@a;second y component@a","dot product@a",
    lambda a,b,c,d:a*c+b*d,"3 2 1 4","11")
add("slope_two_points","line through two points with distinct x coordinates",
    "first x coordinate@a;first y coordinate@a;second x coordinate@a;second y coordinate@a","line slope@a",
    lambda a,b,c,d:check(c!=a,(d-b)/(c-a)),"1 2 3 8","3")



# These targets are themselves unambiguous metric definitions when every
# defining named operand is present; no extra assumption-bearing scope is
# inferred. Models outside this allowlist require the full named scope.
_SCOPE_FREE = frozenset("""
cash_conversion_cycle operating_cycle receivables_turnover payables_turnover
inventory_turnover fixed_asset_turnover cash_interest_coverage gross_margin_return_inventory
price_book_equity enterprise_value_sales dividend_coverage bond_current_yield
material_price_variance material_quantity_variance labor_rate_variance labor_efficiency_variance
economic_value_added gdp_deflator unemployment_rate participation_rate dependency_ratio
terms_trade money_velocity framing_efficiency direct_cache_tag page_table_bits
sample_cv pooled_mean weighted_mean_two
risk_difference_aggregate incidence_density_aggregate
balanced_accuracy harmonic_f1 jaccard_binary dice_binary item_difficulty_binary
item_discrimination takt_time oee resource_utilization schedule_performance cost_performance
defects_per_million arithmetic_series geometric_series_finite harmonic_mean_two
determinant_2x2 trace_2x2 dot_product_two cross_product_z slope_two_points
""".split())

def _splits_with_given(question):
    result=list(split_question(question))
    # Goal-first questions often use a bare "given", not "for/in".
    s=question.strip().rstrip("?")
    m=re.fullmatch(r"(?:what (?:is|are)|calculate|compute|find|determine)\s+(.+?)\s+given\s+(.+)",s,re.I)
    if m:
        row=("given "+m[2],m[1])
        if row not in result:result.append(row)
    return result

def _states(state, model):
    yield from scoped_states(state,model.family)
    if model.family.name not in _SCOPE_FREE:
        return
    s=state.strip()
    m=re.fullmatch(r"(?:given|observations:|the following data:|the following observations:)\s*(.+)",s,re.I)
    if m:
        yield m[1].strip()
    elif s.lower().startswith(("the ","its ")):
        # Full role parsing still consumes the entire state; no raw
        # quantities or unrelated clauses are discarded.
        yield s


def infer(question, choices, *, numeric_only=False):
    if not 2 <= len(choices) <= 26 or not safe_numeric_text(question,choices):
        return None
    try:
        records = []
        for state,target in _splits_with_given(question):
            for model in MODELS:
                ts = target_roles(target,model.family)
                if len(ts)!=1 or ts[0][0]!="out":
                    continue
                for body in _states(state,model):
                    for obs in observation_sets(body,model.family):
                        if set(dict(obs))!=set(model.keys):
                            continue
                        candidate=(model,ts[0][1],obs)
                        if candidate not in records:
                            records.append(candidate)
        if len(records)!=1:
            return None
        model,requested,obs=records[0]
        vals=dict(obs)
        result=model.evaluate(*(vals[k] for k in model.keys))
        if not model.family.roles["out"].allowed(result):
            return None
        i=bind(result,model.family.roles["out"],requested,choices,model.approximate)
        if i is None:
            return None
        return i,"r44_quantitative_"+model.family.name,(
            f"scope={model.family.name}; complete typed named observations={obs}; "
            f"independent derivation={result}; output={model.family.roles['out'].names}"),str(result)
    except (ValueError,ArithmeticError,OverflowError,TypeError,IndexError,KeyError,re.error):
        return None
