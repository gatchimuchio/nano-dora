# SPDX-License-Identifier: Apache-2.0
"""Exact bounded English cardinal, decimal and fractional quantities."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,result
ONES=dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),range(20)))
TENS=dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(),range(20,100,10)))
SCALE={"thousand":1000,"million":10**6,"billion":10**9,"trillion":10**12}
DEN={"half":2,"halves":2,"third":3,"thirds":3,"quarter":4,"quarters":4,"fourth":4,"fourths":4,"fifth":5,"fifths":5,"sixth":6,"sixths":6,"seventh":7,"sevenths":7,"eighth":8,"eighths":8,"ninth":9,"ninths":9,"tenth":10,"tenths":10,"hundredth":100,"hundredths":100}
def under100(words):
    if len(words)==1:
        if words[0] in ONES:return ONES[words[0]]
        if words[0] in TENS:return TENS[words[0]]
    if len(words)==2 and words[0] in TENS and words[1] in ONES and 1<=ONES[words[1]]<=9:return TENS[words[0]]+ONES[words[1]]
    raise ValueError("invalid cardinal")
def under1000(words):
    if len(words)>=2 and words[1]=="hundred" and words[0] in ONES and 1<=ONES[words[0]]<=9:
        n=ONES[words[0]]*100;tail=words[2:]
        if not tail:return n
        if tail[0]=="and":tail=tail[1:]
        x=under100(tail)
        if x==0:raise ValueError("unnecessary zero")
        return n+x
    return under100(words)
def cardinal(words):
    total=0;buf=[];scale=10**15
    for w in words:
        if w in SCALE:
            k=SCALE[w]
            if k>=scale or not buf:raise ValueError("invalid scale")
            n=under1000(buf)
            if not n:raise ValueError("zero scale")
            total+=n*k;scale=k;buf=[]
        else:buf.append(w)
    if buf:
        if total and buf[0]=="and":buf=buf[1:]
        total+=under1000(buf)
    elif not total:raise ValueError("empty")
    return total
def value(s):
    s=clean(s).replace("-"," ");words=s.split()
    if not words or len(words)>24:raise ValueError("bounded cardinal")
    sign=1
    if words[0] in ("negative","minus","positive","plus"):
        sign=-1 if words[0] in ("negative","minus") else 1;words=words[1:]
    if not words:raise ValueError("missing number")
    if "point" in words:
        if words.count("point")!=1:raise ValueError("invalid decimal")
        k=words.index("point");a=cardinal(words[:k]) if k else 0;ds=words[k+1:]
        if not ds or len(ds)>12 or any(x not in ONES or ONES[x]>=10 for x in ds):raise ValueError("invalid decimal")
        n=F(a)+F(int("".join(str(ONES[x]) for x in ds)),10**len(ds))
    elif words[-1] in DEN:
        denom=DEN[words[-1]];pre=words[:-1]
        if "and" in pre:
            k=max(i for i,x in enumerate(pre) if x=="and")
            a=cardinal(pre[:k]);part=pre[k+1:]
        else:a=0;part=pre
        numerator=1 if part in (["a"],["an"],[]) else cardinal(part)
        if numerator<1 or (a and numerator>=denom):raise ValueError("invalid mixed number")
        n=F(a)+F(numerator,denom)
    else:n=F(cardinal(words))
    if abs(n)>10**15 or n.denominator>10**15:raise ValueError("bounded number")
    return sign*n
def prefixes(s):
    matches=[]
    for m in re.finditer(r"\b[a-zA-Z]+(?:-[a-zA-Z]+)?(?:\s+|$|(?=[,;.]))",s):
        end=m.end()
        if not re.fullmatch(r"[A-Za-z -]+",s[:end]):break
        try:matches.append((value(s[:end].strip()),len(s[:end].rstrip())))
        except ValueError:pass
        if end>180:break
    return tuple(matches)
def infer(q,choices):
    q=clean(re.sub(r"\bpercentage\b","percent",q,flags=re.I))
    m=re.fullmatch(r"(?:express|write|convert) (.+?) (?:as|to) (?:an? |the )?(decimal|fraction|percentage|%)",q)
    if not m:return None
    try:n=value(m[1])
    except ValueError:return None
    if m[2] in ("percentage","%"):return result("r31_word_quantity_percent","exact word quantity to ratio",n,choices,"rate")
    return result("r31_word_quantity_exact","exact word quantity",n,choices)
