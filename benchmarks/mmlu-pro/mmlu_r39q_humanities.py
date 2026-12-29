# SPDX-License-Identifier: Apache-2.0
"""Finite stipulated humanities, epistemology, geographic and media computations."""
from mmlu_r39q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

# HISTORY
def regnal(accession,year):
    accession=integer(accession,1,10000);year=integer(year,1,10000)
    if year<accession:raise ValueError("before accession")
    return year-accession+1,year-accession
add("stipulated historical regnal year chronology with calendar accession year counted as year one",
    {"accession":S("accession calendar year"),"year":S("event calendar year")},
    "accession_year_regnal_count","Apply the specified inclusive year numbering, distinguishing it from elapsed calendar-year difference.",
    regnal,("event regnal year","elapsed calendar year difference"))

def stratigraphy(a):
    square(a);n=len(a)
    if not 1<=n<=18:raise ValueError("bounded stratigraphic layer count")
    predecessors=[]
    for j in range(n):
        mask=0
        for i in range(n):
            v=binary(a[i][j])
            if i==j and v:raise ValueError("self ordering")
            if v:mask|=1<<i
        predecessors.append(mask)
    ways=[0]*(1<<n);ways[0]=1
    for mask in range(1<<n):
        if not ways[mask]:continue
        for j,p in enumerate(predecessors):
            if not mask>>j&1 and not p&~mask:ways[mask|1<<j]+=ways[mask]
    return ways[-1],int(ways[-1]>0)
add("abstract archaeological layer ordering with directed precedence observations and older layer preceding younger",
    {"a":Mx("directed precedence matrix")},
    "stratigraphic_partial_order","Enumerate consistent complete layer orders by predecessor-mask dynamic programming; inconsistent observations imply zero orders.",
    stratigraphy,("consistent complete chronology count","consistent chronology indicator"))

def relative_bp(bp,base):
    bp=integer(bp,0,10000);base=integer(base,1,10000)
    # Pure arithmetic in explicitly defined relative era, not radiocarbon calibration.
    year=base-bp
    return year if year>0 else year-1,
add("hypothetical historical relative year notation defined as exact calendar years before a specified ce base year with no year zero",
    {"bp":S("elapsed calendar years before base"),"base":S("base ce year")},
    "stipulated_relative_year_conversion","Subtract exact elapsed calendar years in astronomical numbering then translate to BCE/CE convention.",
    relative_bp,("signed bce ce year",))

def chronology_intervals(a):
    if any(len(row)!=2 for row in a):raise ValueError("interval endpoints")
    for l,u in a:
        integer(l,-10000,10000);integer(u,-10000,10000)
        if l>u:raise ValueError("reversed bounds")
    lo=max(r[0] for r in a);hi=min(r[1] for r in a)
    return max(0,hi-lo+1),int(lo<=hi)
add("historical archive dating with several stipulated inclusive calendar serial year bounds on the same event",
    {"a":Mx("source date bound matrix")},
    "archive_date_interval_intersection","Intersect every independently given date constraint without inferring precision beyond the intersection.",
    chronology_intervals,("possible serial year count","date constraints compatible indicator"))

# PHILOSOPHY: formal stipulated frameworks, not assertions of philosophical truth
def leximin(a,b):
    same_length(a,b)
    x,y=tuple(sorted(a)),tuple(sorted(b))
    cmp=(x>y)-(x<y)
    return x,y,cmp
add("stipulated leximin social welfare comparison of two distributions on common welfare scale",
    {"a":V("first alternative welfare vector"),"b":V("second alternative welfare vector")},
    "leximin_welfare_order","Sort welfare levels from least advantaged and compare lexicographically; positive sign favors first alternative.",
    leximin,(vv("first ascending welfare vector"),vv("second ascending welfare vector"),"signed leximin comparison"))

def jeffrey(p,q):
    same_length(p,q);total_prob(p);probability(*q)
    return dot(p,q),
add("jeffrey probability update with revised exhaustive partition probabilities and fixed conditional proposition probabilities",
    {"p":V("revised partition probability vector"),"q":V("proposition conditional probability vector")},
    "jeffrey_probability_update","Recombine unchanged conditionals using revised normalized partition probabilities.",
    jeffrey,(ratio("revised proposition probability"),))

def falsification(p,a):
    same_length(p,a)
    p,a=tuple(map(binary,p)),tuple(map(binary,a))
    matches=sum(x==y for x,y in zip(p,a))
    return matches,len(p)-matches,int(matches==len(p))
add("stipulated deterministic empirical theory tested against binary observations under stated complete testing conditions",
    {"p":V("theory prediction bit vector"),"a":V("observed outcome bit vector")},
    "empirical_prediction_agreement","Count agreed and contradicted predictions under the explicit complete model; zero contradiction is not proof of theory.",
    falsification,("agreeing prediction count","contradicted prediction count","no observed contradiction indicator"))

def deontic(required,forbidden,done):
    same_length(required,forbidden,done)
    required,forbidden,done=(tuple(map(binary,x)) for x in (required,forbidden,done))
    if any(a and b for a,b in zip(required,forbidden)):raise ValueError("inconsistent stipulated rule")
    omission=sum(a and not d for a,d in zip(required,done));commission=sum(b and d for b,d in zip(forbidden,done))
    return omission,commission,int(not omission and not commission)
add("stipulated independent act obligation system with explicit mandatory forbidden and performed action bits",
    {"required":V("mandatory act bit vector"),"forbidden":V("forbidden act bit vector"),"done":V("performed act bit vector")},
    "deontic_rule_violation_counts","Compare complete observations to explicitly stipulated action obligations and prohibitions.",
    deontic,("mandatory omission count","forbidden commission count","rule system compliance indicator"))

# OTHER: cartography, visual communication, media and formal music education
def contour(rise,run):
    positive(run);nonnegative(rise)
    return rise/run,100*rise/run,math.degrees(math.atan(float(rise/run)))
add("straight terrain gradient from vertical rise and horizontal map corrected distance in identical length units",
    {"rise":S("vertical rise"),"run":S("horizontal ground distance")},
    "terrain_grade_and_angle","Rise divided by horizontal run gives slope ratio and percentage; arctangent gives angle.",
    contour,("gradient ratio","gradient in parts per hundred",approx("gradient angle degrees")))

def alpha(a,b,t):
    same_length(a,b);probability(*a,*b,t)
    return tuple(t*x+(1-t)*y for x,y in zip(a,b)),
add("linear light opaque background compositing with foreground coverage alpha and no gamma transfer",
    {"a":V("foreground linear channel vector"),"b":V("background linear channel vector"),"t":rate("foreground coverage")},
    "linear_alpha_composition","Blend linear channel intensities using explicit foreground coverage and remaining background fraction.",
    alpha,(vv("composited linear channel vector"),))

def layout(w,h,L,R,T,B,g,n):
    positive(w,h);nonnegative(L,R,T,B,g);n=integer(n,1,100)
    width=w-L-R-(n-1)*g;height=h-T-B;positive(width,height)
    return width/n,height,width*height
add("print page layout with equal width columns margins and constant gutter between adjacent columns",
    {"w":S("page width"),"h":S("page height"),"L":S("left margin width"),"R":S("right margin width"),"T":S("top margin height"),"B":S("bottom margin height"),"g":S("intercolumn gutter"),"n":S("column count")},
    "equal_column_page_layout","Deduct margins and all gutters, divide remaining width by column count and retain usable height.",
    layout,("individual column width","column height","total column content area"))

def cents(a,b):
    positive(a,b)
    distance=1200*math.log2(float(b/a))
    return distance,b/a
add("abstract music interval measurement between two specified positive frequencies",
    {"a":S("first tone frequency"),"b":S("second tone frequency")},
    "musical_frequency_interval_cents","Measure frequency ratio and signed interval in cents; no composition or playback involved.",
    cents,(approx("signed interval in cents"),"second to first frequency ratio"))
