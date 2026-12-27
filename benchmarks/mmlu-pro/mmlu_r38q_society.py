# SPDX-License-Identifier: Apache-2.0
"""Independent quantitative economics, business, law, humanities and social models."""
from mmlu_r38q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

def lerner(p,mc,q):
    positive(p);nonnegative(mc,q)
    return (p-mc)/p,(p-mc)*q
add("single product firm with constant marginal cost and specified quantity sold",
    {"p":S("unit sale price|price"),"mc":S("unit marginal cost|marginal cost"),"q":S("quantity sold|sales quantity")},
    "lerner_margin_contribution","Lerner margin is price-cost margin divided by price; quantity scales contribution.",lerner,
    ("lerner index","total contribution"))

def shift_share(n0,n1,r):
    same_length(n0,n1,r);nonnegative(*n0,*n1);positive(sum(n0),sum(n1))
    p0=dot(n0,r)/sum(n0);p1=dot(n1,r)/sum(n1)
    return p0,p1,p1-p0
add("two period economy with fixed sector rates and changing sector employment counts",
    {"n0":V("initial employment vector"),"n1":V("final employment vector"),"r":V("fixed sector rate vector")},
    "employment_composition_effect","Hold sector rates fixed and recompute employment-weighted aggregates.",shift_share,
    ("initial aggregate rate","final aggregate rate","composition contribution"))

def market_share(q):
    nonnegative(*q);positive(sum(q));s=tuple(x/sum(q) for x in q)
    return s,sum(x*x for x in s),sum(sorted(s,reverse=True)[:4])
add("market with exhaustive firm sales volumes",{"q":V("firm sale volumes|firm sales volume vector")},
    "firm_market_concentration","Normalize all firm quantities, square shares for HHI and sum top four.",market_share,
    (("firm share vector","vector"),"unit scale herfindahl concentration","four largest firms concentration ratio"))

def inventory_shrink(b,p,s,cost):
    b,p,s=(integer(x,0,10**9) for x in (b,p,s));nonnegative(cost);loss=b+p-s
    # Physical count missing cannot imply negative loss; purchased inventory included.
    nonnegative(loss)
    return loss,loss*cost,s*cost
add("hypothetical inventory stock reconciliation with all legitimate disposals already excluded",
    {"b":S("book opening units after sales"),"p":S("units purchased"),"s":S("physically counted closing units"),"cost":S("unit inventory cost")},
    "inventory_shrink_reconciliation","Reconcile expected and physical inventory quantities without assuming unsupported causes.",inventory_shrink,
    ("missing inventory units","inventory shrink cost","counted inventory cost"))

def contribution_multiple(p,c,q,f):
    same_length(p,c,q);nonnegative(*p,*c,*q,f);revenue=dot(p,q);positive(revenue)
    d=dot(tuple(a-b for a,b in zip(p,c)),q);positive(d)
    return revenue,d,d-f,f/(d/revenue)
add("multiproduct firm with fixed observed sales mix and per product variable costs",
    {"p":V("product price vector"),"c":V("product unit variable cost vector"),"q":V("product volume vector"),"f":S("total fixed cost")},
    "sales_mix_contribution","Compute total contribution under fixed sold mix and revenue break-even at same weighted margin.",contribution_multiple,
    ("total sales revenue","total contribution margin","operating income","break even sales revenue at observed mix"))

def working_capital(ar,invent,ap):
    nonnegative(ar,invent,ap)
    return ar+invent-ap
add("operating working capital with no other operating current items",
    {"ar":S("accounts receivable"),"invent":S("inventory"),"ap":S("accounts payable")},
    "operating_working_capital","Subtract operating current liabilities from specified operating current assets.",lambda ar,invent,ap:(working_capital(ar,invent,ap),),
    ("net operating working capital",))

def weighted_profit(w,p):
    same_length(w,p);total_prob(w);m=dot(w,p);var=sum(a*(b-m)**2 for a,b in zip(w,p))
    return m,var,min(p),max(p)
add("mutually exclusive business scenarios with normalized scenario probabilities",
    {"w":V("scenario probability vector"),"p":V("scenario profit vector")},
    "business_scenario_distribution","Compute mean, variance and support of scenario profit distribution.",weighted_profit,
    ("expected profit","profit variance","worst realized profit","best realized profit"))

def logistics(d,c,k):
    same_length(d,c);nonnegative(*d,*c,k)
    total=dot(d,c)
    return total,total+k
add("shipping plan with per route volume and per unit cost plus fixed administration cost",
    {"d":V("route shipment volume vector"),"c":V("route unit cost vector"),"k":S("fixed administration cost")},
    "route_cost_ledger","Multiply each route quantity by its assigned unit cost and add common fixed cost separately.",logistics,
    ("total variable shipping cost","total shipping and administration cost"))

def audit_materiality(items,adjust,threshold):
    same_length(items,adjust);nonnegative(threshold)
    r=tuple(a-b for a,b in zip(items,adjust));s=sum(r)
    return s,sum(abs(x) for x in r),int(abs(s)>threshold)
add("hypothetical audit worksheet with signed recorded and supportable balances and stipulated aggregate net threshold",
    {"items":V("signed recorded balance vector"),"adjust":V("signed supportable balance vector"),"threshold":S("aggregate net threshold")},
    "audit_balance_reconciliation","Net and absolute differences are distinct; apply only the explicitly stipulated threshold.",audit_materiality,
    ("signed net difference","total absolute difference","absolute net threshold exceeded indicator"))

def contract_cap(loss,limit,deduct):
    nonnegative(loss,limit,deduct)
    return min(limit,max(0,loss-deduct)),max(0,loss-deduct)
add("hypothetical contract with sole stipulated first deductible then maximum payout rule",
    {"loss":S("stipulated covered loss"),"limit":S("maximum payout"),"deduct":S("deductible")},
    "stipulated_contract_payout","Apply only the provided order: subtract deductible, floor at zero, cap at limit.",contract_cap,
    ("stipulated contract payout","amount remaining after deductible before cap"))

def points_rule(w,score,bar):
    same_length(w,score);nonnegative(*w,*score,bar);t=dot(w,score)
    return t,int(t>=bar),max(F(0),bar-t)
add("hypothetical administrative eligibility rule based exclusively on weighted points meeting threshold",
    {"w":V("attribute weight vector"),"score":V("attribute score vector"),"bar":S("minimum passing threshold")},
    "stipulated_admin_weighted_points","Evaluate the given complete rule, not a jurisdiction or legal presumption.",points_rule,
    ("total weighted points","meets threshold indicator","shortfall from threshold"))

def test_norm(x,mu,sd,t_mu,t_sd):
    positive(sd,t_sd);z=(x-mu)/sd
    return z,t_mu+t_sd*z
add("linear standardized score transformation between specified norm scales",
    {"x":S("raw score"),"mu":S("raw mean"),"sd":S("raw standard deviation"),"t_mu":S("target scale mean"),"t_sd":S("target scale standard deviation")},
    "linear_score_norm","Standardize on initial reference and map same z-score to target norm.",test_norm,
    ("standardized z score","transformed target score"))

def corrected_score(g,c,w):
    nonnegative(g,c,w);return g-c*w
add("stipulated exam score with points for right answers and deductions per wrong answer",
    {"g":S("total awarded right answer points"),"c":S("wrong answer count"),"w":S("points deducted per wrong answer")},
    "stipulated_test_penalty","Apply the stated award/deduction rule exactly.",lambda g,c,w:(corrected_score(g,c,w),),
    ("corrected exam score",))

def stratified_odds(a):
    scalar_grid(a)
    if len(a[0])!=4:raise ValueError("each row four cells")
    nonnegative(*(x for row in a for x in row))
    n=tuple(sum(row) for row in a);positive(*n)
    num=sum(x[0]*x[3]/t for x,t in zip(a,n));den=sum(x[1]*x[2]/t for x,t in zip(a,n));positive(den)
    return num/den,num,den
add("stratified two by two tables with each row a complete table in a b c d cell order",
    {"a":Mx("stratum four cell matrix")},
    "mantel_haenszel_common_odds","Pool stratum cross-products divided by stratum counts; estimate Mantel-Haenszel odds ratio.",stratified_odds,
    ("mantel haenszel common odds ratio","weighted numerator sum","weighted denominator sum"))

def learning(x,alpha,beta,target):
    between(alpha,0,1);between(beta,0,1)
    delta=alpha*beta*(target-x)
    return delta,x+delta
add("single cue associative learning with explicitly specified linear prediction error update",
    {"x":S("existing cue association"),"alpha":rate_fraction("cue learning rate"),"beta":rate_fraction("outcome learning rate"),"target":S("outcome target")},
    "single_cue_association_update","Multiply prediction error by stated learning factors; update the one association.",learning,
    ("signed association change","updated association"))

def social_network(a):
    adj=graph(a,undirected=True);n=len(a);degrees=tuple(map(len,adj));
    if n<2:raise ValueError("at least two individuals")
    edges=sum(degrees)//2
    return degrees,edges,F(2*edges,n*(n-1)),len(reachable(adj,0))
add("simple undirected social network with zero diagonal adjacency",
    {"a":Mx("social adjacency matrix|adjacency matrix")},
    "social_graph_density","Count unique undirected ties and degree observations, and traverse first vertex component.",social_network,
    (("degree vector","vector"),"undirected tie count","network density","first individual component size"))

def mobility_markov(a,p,k):
    square(a);same_length(a,p);total_prob(p)
    for row in a:total_prob(row)
    k=integer(k,0,30)
    for _ in range(k):p=tuple(bounded(dot(p,col)) for col in zip(*a))
    return p,sum(i*x for i,x in enumerate(p))
add("ordered social status model with constant row stochastic transition matrix applied for stated periods",
    {"a":Mx("social transition probability matrix"),"p":V("initial status probability vector"),"k":S("transition period count")},
    "social_status_markov_projection","Iterate population status mass through row-stochastic transition table.",mobility_markov,
    (("final status probability vector","vector"),"final mean zero based status rank"))

def corpus(counts):
    ints(counts,1,1000000);n=sum(counts);positive(n)
    types=len(counts);hapax=sum(x==1 for x in counts)
    return n,types,F(types,n),F(hapax,types)
add("linguistic corpus with exhaustive positive token counts for distinct types",
    {"counts":V("type frequency vector|distinct type token counts")},
    "corpus_type_token","Distinct-type count and total token count yield type-token ratio; one-token types determine hapax fraction.",corpus,
    ("token count","type count","type token ratio","hapax proportion of types"))

def chronology(y):
    ints(y,-10000,10000)
    if 0 in y:raise ValueError("no year zero")
    astronomical=tuple(x+1 if x<0 else x for x in y)
    return max(astronomical)-min(astronomical),tuple(sorted(y))
add("historical event chronology with bce years encoded as negative integers and ce years positive without year zero",
    {"y":V("signed event year vector|event years")},
    "historical_chronology_span","Use astronomical indexing internally to account exactly for absent historical year zero.",chronology,
    ("elapsed year span between endpoints",("ordered signed years","vector")))

def map_scale(d,s):
    nonnegative(d);positive(s);return d*s,d*s/100000
add("geographic map with representative fraction one to denominator and map distance in centimeters",
    {"d":S("map distance"),"s":S("scale denominator")},
    "map_representative_fraction","Scale distance in common units before converting centimeters to kilometers.",map_scale,
    ("ground distance centimeters","ground distance kilometers"))

def moral_matrix(w,p):
    same_length(w,p);total_prob(w);return dot(w,p),min(p),max(p)
add("hypothetical consequentialist comparison of one action with exhaustive stated outcome probabilities and stipulated utilities",
    {"w":V("outcome probability vector"),"p":V("stipulated outcome utility vector")},
    "stipulated_expected_utility","Only the stipulated cardinal utility and exhaustive probabilities determine this calculation; not a normative conclusion.",moral_matrix,
    ("expected stipulated utility","minimum stipulated utility","maximum stipulated utility"))

MODELS=tuple(MODELS)
