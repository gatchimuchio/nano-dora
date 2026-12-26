# SPDX-License-Identifier: Apache-2.0
"""Independent rank-based association, exact paired sign and contingency tests."""
from fractions import Fraction as F
from math import comb,sqrt
from collections import Counter
import re
from mmlu_model_support import clean,seq,SEQ,result
def _ranks(xs):
    a=sorted((v,i) for i,v in enumerate(xs));r=[F(0)]*len(a);i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[j][0]==a[i][0]:j+=1
        mean=F(i+1+j,2)
        for _,k in a[i:j]:r[k]=mean
        i=j
    return r
def _corr(x,y):
    n=len(x);a=sum(x)/n;b=sum(y)/n;sx=sum((v-a)**2 for v in x);sy=sum((v-b)**2 for v in y)
    if sx*sy==0:raise ValueError("constant series")
    return float(sum((u-a)*(v-b) for u,v in zip(x,y)))/sqrt(sx*sy)
def infer(question,choices):
    q=clean(question)
    try:
        def out(tag,trace,v,kind="number"):return result("rank_"+tag,trace,v,choices,kind,approximate=True)
        m=re.fullmatch(rf"(?:paired data|bivariate observations|correlation model):\s*x\s*[:=]\s*({SEQ});\s*y\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(spearman(?:'s)? (?:rank )?correlation|pearson(?:'s)? (?:product.moment )?correlation|kendall(?:'s)? tau[- ]b|sample covariance|population covariance)",q)
        if m:
            x,y=seq(m[1]),seq(m[2]);n=len(x);t=m[3]
            if len(y)!=n or n<2:return None
            if t.startswith("spearman"):v=_corr(_ranks(x),_ranks(y))
            elif t.startswith("pearson"):v=_corr(x,y)
            elif t.startswith("kendall"):
                C=D=X=Y=0
                for i in range(n):
                    for j in range(i):
                        a=x[i]-x[j];b=y[i]-y[j]
                        if not a and not b:continue
                        if not a:X+=1
                        elif not b:Y+=1
                        elif a*b>0:C+=1
                        else:D+=1
                v=(C-D)/sqrt((C+D+X)*(C+D+Y))
            else:
                v=sum((u-sum(x)/n)*(w-sum(y)/n) for u,w in zip(x,y))/(n-(t=="sample covariance"))
            return out("association","use aligned observations and specified Pearson/average-rank/Kendall tie/covariance convention",v)
        m=re.fullmatch(rf"(?:paired difference model|paired differences|signed-rank model|sign test model):\s*(?:differences\s*[:=]\s*)?({SEQ})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(.+)",q)
        if m:
            xs=tuple(v for v in seq(m[1]) if v);n=len(xs);t=m[2]
            if not 1<=n<=100:return None
            plus=sum(v>0 for v in xs)
            if t in ("two-sided exact sign test p-value","exact two-sided sign test p-value"):
                v=min(F(1),2*F(sum(comb(n,k) for k in range(min(plus,n-plus)+1)),1<<n));return out("sign_test","conditional on nonzero differences, exact two-sided binomial tail under fair sign null",v,"rate")
            ranks=_ranks(tuple(abs(x) for x in xs));wp=sum(r for r,x in zip(ranks,xs) if x>0);wm=sum(ranks)-wp
            if t in ("wilcoxon positive signed-rank sum","wilcoxon w+"):v=wp
            elif t in ("wilcoxon negative signed-rank sum","wilcoxon w-"):v=wm
            elif t in ("wilcoxon signed-rank statistic (minimum rank sum)","wilcoxon t statistic (minimum rank sum)"):v=min(wp,wm)
            else:return None
            return out("signed_rank","discard zero differences, average ranks of tied magnitudes, sum by sign",v)
        m=re.fullmatch(rf"(?:two independent samples|mann-whitney model):\s*group a\s*[:=]\s*({SEQ});\s*group b\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(mann-whitney u for group a|mann-whitney u for group b|mann-whitney statistic \(minimum u\)|rank-biserial correlation \(a minus b\))",q)
        if m:
            a,b=seq(m[1]),seq(m[2]);n,k=len(a),len(b)
            rank=_ranks(a+b);u=sum(rank[:n])-F(n*(n+1),2);v=n*k-u;t=m[3]
            value=u if t.endswith("group a") else v if t.endswith("group b") else min(u,v) if "minimum" in t else 2*u/(n*k)-1
            return out("mann_whitney","pool with average tied ranks; U from group rank sum minus triangular offset",value)
        m=re.fullmatch(r"kruskal-wallis model:\s*groups\s*[:=]\s*\[\s*(\[[^\[\]]+\](?:\s*,\s*\[[^\[\]]+\]){1,12})\s*\]\s*[.;]\s*(?:find|calculate|what is) (?:the )?tie-corrected kruskal-wallis h(?: statistic)?",q)
        if m:
            groups=tuple(seq(s) for s in re.findall(SEQ,m[1]));values=sum(groups,());n=len(values)
            if not 2<=n<=200:return None
            ranks=_ranks(values);pos=0;term=F(0)
            for a in groups:term+=sum(ranks[pos:pos+len(a)])**2/len(a);pos+=len(a)
            adj=1-F(sum(k**3-k for k in Counter(values).values()),n**3-n)
            if adj<=0:return None
            v=(12*term/(n*(n+1))-3*(n+1))/adj
            return out("kruskal_wallis","pool ranks; scale squared group rank sums, correct for ties",v)
        m=re.fullmatch(r"fisher(?:'s)? exact test(?: model)?:\s*(?:2x2 table|table)\s*[:=]\s*\[\s*\[\s*(\d+)\s*,\s*(\d+)\s*\]\s*,\s*\[\s*(\d+)\s*,\s*(\d+)\s*\]\s*\]\s*[.;]\s*(?:find|calculate|what is) (?:the )?(right-tailed|left-tailed|two-sided probability-ordered) p-value",q)
        if m:
            a,b,c,d=map(int,m.group(1,2,3,4));n=a+b+c+d;r=a+b;k=a+c
            if not 2<=n<=300 or min(r,n-r,k,n-k)==0:return None
            den=comb(n,r)
            probs={i:F(comb(k,i)*comb(n-k,r-i),den) for i in range(max(0,r+k-n),min(r,k)+1)}
            mode=m[5];v=sum(p for i,p in probs.items() if (i>=a if mode=="right-tailed" else i<=a if mode=="left-tailed" else p<=probs[a]))
            return out("fisher_exact","fixed-margin hypergeometric distribution with specified tail",v,"rate")
    except (ValueError,ZeroDivisionError,OverflowError):return None
