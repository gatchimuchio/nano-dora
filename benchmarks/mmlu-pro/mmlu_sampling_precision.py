# SPDX-License-Identifier: Apache-2.0
"""Repeated sampling, known-variance inference, survey design and reliability."""
from fractions import Fraction as F
from math import sqrt,ceil
from statistics import NormalDist
from mmlu_record_model import parse,require,nonnegative,positive,rates,output
from mmlu_model_support import clean,number,NUM,seq,result
import re
FIELDS={
 "n":(("sample size","number of observations","number of respondents"),"count"),
 "population_size":(("population count","finite population size"),"count"),
 "sigma":(("known population standard deviation","population standard deviation"),"number"),
 "mean":(("sample mean","observed sample mean"),"number"),
 "null_mean":(("null hypothesis mean","hypothesized population mean","hypothesized mean"),"number"),
 "p":(("sample proportion","observed proportion","anticipated proportion","planning proportion","population proportion"),"rate"),
 "null_p":(("null hypothesis proportion","hypothesized proportion"),"rate"),
 "confidence":(("confidence level","confidence coefficient"),"rate"),
 "margin":(("margin of error","maximum margin of error","desired margin of error"),"number"),
 "alpha":(("significance level","familywise significance level"),"rate"),
 "test_count":(("number of independent tests","number of comparisons","number of hypotheses","number of tests"),"count"),
 "cluster_size":(("equal cluster size","observations per cluster","average cluster size"),"count"),
 "icc":(("intraclass correlation coefficient","intracluster correlation"),"rate"),
 "design_effect":(("survey design effect",),"number"),
 "power":(("statistical power","desired power"),"rate"),
 "effect":(("mean difference to detect","target mean difference","effect size in original units"),"number"),
}
def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if p:
            d,t=p;g=lambda *k:require(d,*k)
            def emit(tag,trace,val,kind="number"):return output("sampling",tag,trace,val,choices,kind)
            def integer(n):
                if n.denominator!=1 or n<=0:raise ValueError("invalid positive count")
            def z(c):
                if not 0<c<1:raise ValueError("invalid confidence level")
                return NormalDist().inv_cdf(float((1+c)/2))
            if t in ("standard error of the sample mean","standard error of the mean with finite population correction","finite population corrected standard error"):
                keys=["n","sigma"]+(["population_size"] if "population" in t else [])
                g(*keys);integer(d["n"]);positive(d["sigma"]);v=d["sigma"]/sqrt(d["n"])
                if "population_size" in d:
                    n,N=d["n"],d["population_size"];integer(N)
                    if not 1<N or n>N:return None
                    v*=sqrt((N-n)/(N-1))
                return emit("mean_se","σ/sqrt(n) times explicit finite population factor if sampling without replacement",v)
            if t in ("standard error of the sample proportion","standard error of proportion"):
                n,p=g("n","p");integer(n);rates(p)
                return emit("prop_se","sqrt(p*(1-p)/n)",sqrt(p*(1-p)/n))
            if t in ("normal confidence interval margin of error","normal confidence interval lower bound","normal confidence interval upper bound","z confidence interval lower bound","z confidence interval upper bound","normal confidence interval width","wald confidence interval lower bound","wald confidence interval upper bound","wald confidence interval margin of error"):
                if "wald" in t:
                    n,p,c=g("n","p","confidence");integer(n);rates(p);se=sqrt(p*(1-p)/n);loc=p;kind="rate"
                    if min(n*p,n*(1-p))<5:return None
                else:
                    keys=("n","sigma","confidence") if "margin" in t or "width" in t else ("n","sigma","confidence","mean")
                    n,s,c,*loc=g(*keys);integer(n);positive(s);se=s/sqrt(n);loc=loc[0] if loc else 0;kind="number"
                m=z(c)*se;v=m if "margin" in t else 2*m if "width" in t else loc-m if "lower" in t else loc+m
                if kind=="rate" and not 0<=v<=1:return None
                return emit("confidence_interval","symmetric normal critical value * stated standard error",v,kind)
            if t in ("required sample size for mean estimation","required sample size for proportion estimation"):
                if "proportion" in t:
                    c,p,m=g("confidence","p","margin");rates(p);positive(m)
                    if not 0<p<1:return None
                    n=z(c)**2*p*(1-p)/m**2
                else:
                    c,s,m=g("confidence","sigma","margin");positive(s,m);n=(z(c)*s/m)**2
                return emit("sample_size","solve the stated two-sided normal margin inequality; round upward",ceil(n))
            if t in ("one-sample z statistic for mean","z statistic for proportion","one-proportion z statistic"):
                if "mean" in t:
                    n,s,x,m=g("n","sigma","mean","null_mean");integer(n);positive(s);v=(x-m)/(s/sqrt(n))
                else:
                    n,p,p0=g("n","p","null_p");integer(n);rates(p,p0);positive(p0,1-p0);v=(p-p0)/sqrt(p0*(1-p0)/n)
                return emit("z_statistic","(observed - null) / standard error evaluated under null",v)
            if t in ("bonferroni adjusted significance level","sidak adjusted significance level","probability of at least one type i error"):
                a,m=g("alpha","test_count");integer(m);rates(a)
                if m>10**5 or (t=="probability of at least one type i error" and m>1000):return None
                v=a/m if t.startswith("bonferroni") else 1-(1-float(a))**(1/m) if t.startswith("sidak") else 1-(1-a)**m
                return emit("multiple_testing","Bonferroni α/m or independent familywise complementary probability as requested",v,"rate")
            if t in ("cluster sampling design effect","design effect for equal clusters","effective sample size"):
                if t=="effective sample size":
                    n,de=g("n","design_effect");integer(n);positive(de);v=n/de
                else:
                    m,r=g("cluster_size","icc");integer(m);rates(r);v=1+(m-1)*r
                return emit("design_effect","equal-cluster design effect 1+(m-1)ρ; effective size n/DEFF",v)
            if t in ("approximate sample size for one-sided z test","approximate sample size per group for two-sided equal-size two-sample z test"):
                a,w,s,e=g("alpha","power","sigma","effect");positive(s,e)
                if not 0<a<.5 or not .5<w<1:return None
                critical=NormalDist().inv_cdf(1-float(a)/(2 if "two-sided" in t else 1))
                power_quantile=NormalDist().inv_cdf(float(w))
                v=ceil(((critical+power_quantile)*s/e)**2*(2 if "two-sample" in t else 1))
                return emit("approx_power_sample","normal power approximation with explicitly specified tail and groups",v)
        q=clean(question)
        m=re.fullmatch(r"stratified sampling model\s*:\s*population stratum sizes\s*=\s*(\[[^\]]+\])\s*;\s*stratum standard deviations\s*=\s*(\[[^\]]+\])\s*;\s*total sample size\s*=\s*(\d+)\s*[.;]\s*(?:find|calculate|what is) (?:the )?(proportional|neyman) (?:allocation|sample size) for stratum (\d+)",q)
        if m:
            ns,ss=seq(m[1]),seq(m[2]);n,i=int(m[3]),int(m[5])-1
            if len(ns)!=len(ss) or not 0<=i<len(ns) or any(x<=0 or x.denominator!=1 for x in ns) or min(ss)<=0 or not 0<n<=sum(ns):return None
            weights=tuple(x*s for x,s in zip(ns,ss)) if m[4]=="neyman" else ns
            v=n*weights[i]/sum(weights)
            if v.denominator!=1 or v>ns[i]:return None
            return result("sampling_stratified_allocation","allocate in proportion to Nh or Nh*Sh under equal cost",v,choices)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
