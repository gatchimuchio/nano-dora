# SPDX-License-Identifier: Apache-2.0
"""Economics, business, hypothetical law and experimental psychology models."""
from mmlu_r39q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

# ECONOMICS
def cross_mid(q0,q1,p0,p1):
    nonnegative(q0,q1);positive(p0,p1,q0+q1);nz(p1-p0)
    return ((q1-q0)/(q1+q0))/((p1-p0)/(p1+p0)),
add("midpoint cross price elasticity holding all factors other than related good price fixed",
    {"q0":S("initial focal good quantity"),"q1":S("final focal good quantity"),"p0":S("initial related good price"),"p1":S("final related good price")},
    "midpoint_cross_price_elasticity","Normalize quantity and related-price changes by period means and take their ratio.",
    cross_mid,("cross price elasticity",))

def terms(e0,e1,i0,i1):
    positive(e0,e1,i0,i1)
    x=100*(e1/e0)/(i1/i0)
    return x,x-100
add("net barter terms of trade index with fixed base period export and import price observations",
    {"e0":S("base export price index"),"e1":S("current export price index"),"i0":S("base import price index"),"i1":S("current import price index")},
    "net_barter_terms_trade","Divide relative export-price index by relative import-price index and normalize to base 100.",
    terms,("current terms of trade index","signed terms of trade index change"))

def price_index(prices,divisor):
    nonnegative(*prices);positive(divisor)
    total=sum(prices)
    return total/divisor,tuple(x/total for x in prices) if total else None
add("price weighted equity index with explicitly provided current divisor and no further adjustments",
    {"prices":V("component price vector"),"divisor":S("current index divisor")},
    "price_weighted_index","Sum component prices using specified divisor; component weights are proportional to prices.",
    price_index,("current index level",vv("component index weight vector")))

def growth_accounting(y,k,l,a):
    probability(a)
    rk=a*k;rl=(1-a)*l
    return rk,rl,y-rk-rl
add("log change growth accounting with constant returns and stipulated capital income share",
    {"y":S("output log change"),"k":S("capital log change"),"l":S("labor log change"),"a":rate("capital income share")},
    "solow_growth_accounting","Subtract weighted input log changes from output log change; weights sum to one.",
    growth_accounting,("capital contribution","labor contribution","solow residual"))

# BUSINESS
def retention(base,churn,contraction,expansion):
    positive(base);nonnegative(churn,contraction,expansion)
    gross=base-churn-contraction;nonnegative(gross)
    return gross,gross/base,(gross+expansion)/base
add("recurring revenue retention for an opening customer cohort excluding new customer revenue",
    {"base":S("opening cohort recurring revenue"),"churn":S("cohort churn revenue loss"),"contraction":S("remaining cohort contraction loss"),"expansion":S("remaining cohort expansion gain")},
    "cohort_revenue_retention","Subtract churn and contraction from original cohort; net retention also includes expansion but no new customer revenue.",
    retention,("gross retained recurring revenue",ratio("gross revenue retention ratio"),"net revenue retention ratio"))

def debt_coverage(c,p,i):
    nonnegative(p,i);positive(p+i)
    return c/(p+i),c-p-i
add("period debt service coverage quotient with all principal and interest due specified",
    {"c":S("cash available for debt service"),"p":S("period principal due"),"i":S("period interest due")},
    "debt_service_coverage","Divide explicitly available period cash by required debt service; difference is the period surplus or shortfall.",
    debt_coverage,("debt service coverage ratio","cash surplus after debt service"))

def fill_rate(req,met):
    same_length(req,met)
    req=integral_vector(req,1,10**9);met=integral_vector(met,0,10**9)
    if any(b>a for a,b in zip(req,met)):raise ValueError("fulfilled amount exceeds request")
    return sum(met)/sum(req),F(sum(a==b for a,b in zip(req,met)),len(req))
add("order fulfillment ledger separating unit fill and completely filled order fractions",
    {"req":V("requested unit count vector by order"),"met":V("fulfilled unit count vector by order")},
    "order_fulfillment_fill_rates","Unit fill weights by requested units; order fill counts only complete orders.",
    fill_rate,(ratio("unit fill fraction"),ratio("complete order fraction")))

def discounted_recovery(cost,r,cf):
    positive(cost);nonnegative(r,*cf)
    if len(cf)>40:raise ValueError("period bound")
    present=tuple(bounded(x/(1+r)**i) for i,x in enumerate(cf,1));acc=F(0)
    crossing=0
    for i,v in enumerate(present,1):
        acc+=v
        if not crossing and acc>=cost:crossing=i
    return sum(present)-cost,crossing
add("hypothetical investment with nonnegative period end cash flows and undistributed within period timing",
    {"cost":S("initial investment cost"),"r":rate("constant discount rate"),"cf":V("period end cash inflow vector")},
    "discounted_recovery_period","Discount each end-of-period flow and locate earliest complete period whose cumulative present receipts recover cost; zero if never recovered.",
    discounted_recovery,("net present value","first full discounted recovery period or zero"))

# LAW: only explicitly stipulated hypothetical rules
def deadline(start,n,closed):
    start=integer(start,0,100000);n=integer(n,0,3650)
    closed=set(integral_vector(closed,0,110000))
    i=start
    for k in range(8000):
        if n==0:return i,i-start
        i+=1
        if i not in closed:n-=1
    raise ValueError("bounded calendar exhausted")
add("hypothetical filing deadline rule excluding trigger day and expressly listed noncounting days with no other exceptions",
    {"start":S("trigger day serial number"),"n":S("required counting day count"),"closed":V("noncounting day serial vector")},
    "stipulated_excluding_day_deadline","Count subsequent serial days excluding only the enumerated noncounting days.",
    deadline,("deadline day serial number","elapsed calendar days"))

def simple_interest(amount,rate_year,n,d):
    nonnegative(amount,rate_year,n);positive(d)
    interest=amount*rate_year*n/d
    return interest,amount+interest
add("hypothetical judgment with stipulated simple interest and supplied day count basis without compounding",
    {"amount":S("principal judgment amount"),"rate_year":rate("stipulated annual simple rate"),"n":S("elapsed interest days"),"d":S("day count denominator")},
    "stipulated_simple_judgment_interest","Compute simple interest using only provided base principal, annual rate and day count convention.",
    simple_interest,("stipulated accrued interest","total judgment plus interest"))

def tolling(start,end,intervals):
    start,end=integer(start,0,100000),integer(end,0,100000)
    if end<start or any(len(z)!=2 for z in intervals):raise ValueError("invalid intervals")
    covered=set()
    if end-start>10000:raise ValueError("observation range bound")
    for a,b in intervals:
        a,b=integer(a,0,100000),integer(b,0,100000)
        if b<a:raise ValueError("inverted interval")
        covered.update(range(max(start,a),min(end,b)))
    return len(covered),end-start-len(covered)
add("hypothetical limitations clock with stipulated half open serial day tolling intervals combined by union",
    {"start":S("observation start day"),"end":S("observation exclusive end day"),"intervals":Mx("tolling interval matrix")},
    "stipulated_union_tolling_clock","Clip each interval to observation window; count union once and subtract suspended days.",
    tolling,("distinct tolled day count","net counted day total"))

def appeal(total,recused,yes,frac):
    total=integer(total,1,10000);recused=integer(recused,0,total-1);yes=integer(yes,0,total-recused)
    probability(frac);eligible=total-recused
    threshold=math.ceil(frac*eligible)
    return eligible,threshold,int(yes>=threshold)
add("hypothetical review panel whose stipulated approval threshold uses nonrecused members only",
    {"total":S("total panel member count"),"recused":S("recused member count"),"yes":S("affirmative vote count"),"frac":rate("stipulated required vote fraction")},
    "stipulated_recusal_supermajority","Exclude recused members from denominator, round minimum affirmative votes upward and compare.",
    appeal,("eligible member count","minimum affirmative votes","approval indicator"))

# PSYCHOLOGY
def spearman(r,m):
    probability(r);positive(m)
    return m*r/(1+(m-1)*r),
add("spearman brown prophecy model for parallel test length multiplication",
    {"r":rate("original test reliability"),"m":S("length multiplication factor")},
    "spearman_brown_reliability","Apply reliability correction under the stipulated parallel-test assumptions.",
    spearman,(ratio("predicted reliability"),))

def hick(a,b,n):
    nonnegative(a,b);n=integer(n,1,100000)
    return float(a)+float(b)*math.log2(n),
add("hick law choice reaction time using equally probable alternatives and base two information",
    {"a":S("reaction intercept"),"b":S("information time coefficient"),"n":S("alternative count")},
    "hick_choice_time","Prediction is intercept plus time coefficient multiplied by entropy of equiprobable options.",
    hick,(approx("predicted choice reaction time"),))

def corrected_item(c,r):
    same_length(c,r)
    c=integral_vector(c,0,10**9);r=integral_vector(r,1,10**9)
    if any(a>b for a,b in zip(c,r)):raise ValueError("invalid item counts")
    scores=tuple(a/b for a,b in zip(c,r));return scores,sum(scores)/len(scores)
add("psychometric item difficulty ledger with varying positive response totals and correct response counts",
    {"c":V("item correct response count vector"),"r":V("item observed response count vector")},
    "heterogeneous_item_difficulty","Calculate each observed proportion separately; unweighted mean treats items equally.",
    corrected_item,(vv("observed item difficulty proportion vector"),"mean item difficulty proportion"))

def threshold(x,p,t):
    same_length(x,p);ascending_unique(x);ascending_unique(p);probability(*p,t)
    if len(x)<2 or not p[0]<=t<=p[-1]:raise ValueError("threshold outside sampled response curve")
    for i in range(len(x)-1):
        if p[i]<=t<=p[i+1]:
            s=(p[i+1]-p[i])/(x[i+1]-x[i])
            v=x[i]+(t-p[i])/s
            # At an interior knot the threshold is defined, but a slope
            # exists only when both neighboring linear segments agree.
            if t==p[i+1] and i+2<len(x):
                right=(p[i+2]-p[i+1])/(x[i+2]-x[i+1])
                if s!=right:s=None
            return v,s
    raise ValueError("missing threshold bracket")
add("psychometric threshold estimation by explicitly piecewise linear interpolation of strictly increasing response probabilities",
    {"x":V("stimulus intensity vector"),"p":V("observed response probability vector"),"t":rate("target response probability")},
    "psychometric_interpolated_threshold","Locate target probability in its sampled interval and invert that explicitly stipulated linear segment.",
    threshold,("estimated stimulus threshold","local response probability slope"))
