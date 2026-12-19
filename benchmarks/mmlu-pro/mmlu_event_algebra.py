# SPDX-License-Identifier: Apache-2.0
"""Exact event-table algebra and independent Bernoulli count probabilities."""
from fractions import Fraction as F
from math import comb
import re

NUM=r"(?:[0-9]{1,8}/[1-9][0-9]{0,7}|[0-9]{1,8}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})%?"
ASK=r"(?:find|calculate|compute|determine|what is) (?:the )?"
COUNT=r"(?:[0-9]{1,3}|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
WORDS="zero one two three four five six seven eight nine ten eleven twelve".split()

def clean(s):
    s=s.lower().replace("$","").replace("−","-").replace("∩","&")
    s=re.sub(r"\\(?:cap|cup)\b",lambda m:"&" if m[0]==r"\cap" else "∪",s)
    s=re.sub(r"\\frac\{(\d+)\}\{([1-9]\d*)\}",r"\1/\2",s)
    s=re.sub(r" *([=|&∪<>]) *",r"\1"," ".join(s.split()))
    return s.rstrip("?.").strip()

def probability(s):
    if not re.fullmatch(NUM,s):raise ValueError
    p=F(s.removesuffix("%"))/(100 if s.endswith("%") else 1)
    if not 0<=p<=1:raise ValueError
    return p

def count(s):
    return int(s) if s.isdecimal() else WORDS.index(s)

def match(c,value,rule,reason):
    vals=[]
    for s in c:
        try:vals.append(probability(s))
        except (ValueError,ArithmeticError):return None
    hits=[i for i,v in enumerate(vals) if v==value]
    if len(hits)>1:return None
    for i,s in enumerate(c):
        if i in hits:continue
        raw=s.removesuffix("%")
        if "." not in raw or "/" in raw:continue
        places=len(raw.partition(".")[2])
        if places<2:continue
        step=F(1,10**places*(100 if s.endswith("%") else 1))
        if abs(vals[i]-value)<step/2:hits.append(i)
    if len(hits)==1:return hits[0],"event_algebra_"+rule,reason,str(value)

def event_table(q,c):
    # Marginals and intersection or union determine a complete two-event
    # probability space. Parse each premise independently and reject any
    # contradiction or missing joint mass.
    if not (m:=re.fullmatch(r"(?:given that |given |suppose that |suppose |if |let )?(.+?)[.,;] "+ASK+r"(?:(?:probability )?(p\([^)]+\))|probability of (.+))",q)):return
    body,expr,phrase=m.groups()
    body=re.sub(r",? and ",", ",body)
    terms=re.split(r"[,;] *",body)
    data={}
    for s in terms:
        t=re.fullmatch(rf"p\(([a-z](?:[&∪][a-z])?)\)=({NUM})",s.strip())
        if not t:return
        name=t[1]
        key=name if len(name)==1 else "".join(sorted(name[::2]))+name[1]
        p=probability(t[2])
        if key in data:return
        data[key]=p
    names=sorted(k for k in data if len(k)==1)
    if len(names)!=2:return
    a,b=names;pair=a+b
    if set(data)-{a,b,pair+"&",pair+"∪"}:return
    x,y=data[a],data[b]
    z=data.get(pair+"&")
    u=data.get(pair+"|")
    if z is None and u is None:return
    if z is None:z=x+y-u
    if u is not None and x+y-z!=u:return
    cells={(1,1):z,(1,0):x-z,(0,1):y-z,(0,0):1-x-y+z}
    if min(cells.values())<0 or sum(cells.values())!=1:return
    if phrase:
        # Natural-language forms have exact, explicit scopes.
        phrase=phrase.replace("event ","").replace("both ","")
        phrase=re.sub(r" and ","&",phrase)
        phrase=re.sub(r" or ","∪",phrase)
        phrase=re.sub(r" given ","/",phrase)
        expr="p("+phrase+")"
    if not expr:return
    s=expr[2:-1]
    def event(text,cell):
        if text in (a,b):return bool(cell[names.index(text)])
        if text in ("not "+a,"not "+b):return not event(text[4:],cell)
        if text in (a+"'",b+"'"):return not event(text[0],cell)
        if t:=re.fullmatch(r"([a-z])([&∪])([a-z])",text):
            left,right=event(t[1],cell),event(t[3],cell)
            return left and right if t[2]=="&" else left or right
        raise ValueError
    if "/" in s or "|" in s:
        # Conditional notation uses given, slash or vertical bar.
        # Union has a separate symbol, including normalized LaTeX cup.
        s=s.replace("|","/")
        if s.count("/")!=1:return
        lhs,rhs=s.split("/")
        den=sum(p for cell,p in cells.items() if event(rhs,cell))
        if den==0:return
        value=sum(p for cell,p in cells.items() if event(lhs,cell) and event(rhs,cell))/den
    else:
        value=sum(p for cell,p in cells.items() if event(s,cell))
    return match(c,value,"joint_table",f"two-event cells {tuple(cells.values())}; event query {s}; sum matching masses")

def binomial(q,c):
    # A named Binomial(n,p) law or explicitly independent trials. No
    # sampling assumption is inferred from the presence of a probability.
    m=re.fullmatch(rf"(?:let |suppose )?(?:the random variable )?([a-z]) (?:has a binomial distribution with |is binomially distributed with )n=({COUNT})(?: and |, ?(?:and )?)p=({NUM})[.,] "+ASK+r"(?:probability )?p\(\1(<=|>=|<|>|=)(\d{1,3})\)",q)
    if not m:
        m=re.fullmatch(rf"(?:let |suppose )?([a-z])(?: follows | has distribution | ?~ ?)(?:binomial|bin|b)\(({COUNT}), ?({NUM})\)[.,] "+ASK+r"(?:probability )?p\(\1(<=|>=|<|>|=)(\d{1,3})\)",q)
    if m:
        n,p,op,k=count(m[2]),probability(m[3]),m[4],int(m[5])
        bounds={"<=":range(k+1),"<":range(k),">=":range(k,n+1),">":range(k+1,n+1),"=":(k,)}[op]
    else:
        m=re.fullmatch(rf"(?:in |there are )?({COUNT}) independent (?:bernoulli )?trials(?: are performed)?(?:,| with| each with) (?:each (?:having|with) )?(?:a |the )?probability of success(?: is| of)? ({NUM})[.,] "+ASK+rf"probability of (exactly|at least|at most) ({COUNT}) successes?",q)
        if not m:return
        n,p,k=count(m[1]),probability(m[2]),count(m[4])
        op={"exactly":"=","at least":">=","at most":"<="}[m[3]]
        bounds={"=":(k,),">=":range(k,n+1),"<=":range(k+1)}[op]
    if not 1<=n<=200 or not 0<=k<=n:return
    value=sum(F(comb(n,i))*p**i*(1-p)**(n-i) for i in bounds)
    return match(c,value,"binomial_count",f"Binomial(n={n},p={p}); sum C(n,i)p^i(1-p)^(n-i), i {op} {k}")

def infer(question,choices):
    if len(question)>1000 or not re.search(r"probability|binomial|bernoulli|p\(",question,re.I):return
    q=clean(question);c=tuple(map(clean,choices))
    try:return event_table(q,c) or binomial(q,c)
    except (ValueError,ArithmeticError,IndexError):return None
