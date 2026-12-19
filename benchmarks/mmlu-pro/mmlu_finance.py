# SPDX-License-Identifier: Apache-2.0
"""Self-contained cash-flow, capitalization, and national-account exercises.

The models bind quantities to financial roles and preserve all requested
outputs. No external prices, rates, tax laws, or choice identifiers are used.
"""
from __future__ import annotations

from fractions import Fraction as F
import re

from mmlu_commerce import _N, _MIX, _COUNT, _num
from mmlu_interest import _pick

_AMOUNT=rf"\$ *({_N})"
_PERCENT=rf"({_MIX}|{_N}) *%"
_YEARS=rf"({_COUNT}) years?"
_NUMBER=rf"({_N})"


def _clean(s):
    s=" ".join(s.lower().replace("’","'").replace("−","-").split()).rstrip(" ?.," )
    return re.sub(r"\bpercent\b","%",s)


def _scalar(c,rule,trace,value,rate=False):
    p=_pick(c,rule,trace,F(value),rate)
    if p:
        return p[0],"finance_"+rule,p[2],p[3]


def _structured(c,rule,trace,value,parse):
    hits=[i for i,s in enumerate(c) if parse(s)==value]
    if len(hits)==1:
        return hits[0],"finance_"+rule,trace,str(value)


def _cashflow(q,c):
    m=re.fullmatch(r"consider two "+_YEARS+r" bonds: one has a "+_PERCENT+
                   r" coupon and sells for "+_NUMBER+r"; the other has a "+_PERCENT+
                   r" coupon and sells for "+_NUMBER+r"\. what is the price of a ("+_COUNT+r")-year zero-coupon bond",q)
    if m:
        years,r1,p1,r2,p2,target=map(_num,m.groups())
        if 0<years==target<=100 and r1!=r2 and min(r1,r2,p1,p2)>0:
            # Same maturity and credit risk; quoted on common 100-par basis.
            # P1 = r1*A + Z ; P2 = r2*A + Z.
            a=(p1-p2)/(r1-r2)
            z=p1-r1*a
            if a>0 and z>0:
                return _scalar(c,"strip",f"P1-P2=(coupon1-coupon2)*A; A={a}; Z={p1}-{r1}*{a}",z)

    m=re.fullmatch(r"(?:mr|mrs|ms)\. [a-z]+ owns "+rf"({_COUNT}) "+_PERCENT+
        r" coupon bonds,? with a par value of "+_AMOUNT+
        r" each,? on which (?:he|she) receives annual interest\. on the date that the annual interest falls due,? "
        r"(?:he|she) clips the coupons from the bonds and presents them at (?:his|her) bank for payment\. how much does (?:he|she) receive",q)
    if m:
        count,rate,par=map(_num,m.groups())
        if count>0 and 0<rate<=100 and par>0:
            return _scalar(c,"coupon",f"annual cash=count*par*coupon rate={count}*{par}*{rate}/100",count*par*rate/100)

    m=re.fullmatch(r"the [a-z ]+ cooperative market declared a "+_PERCENT+
        r" dividend on investment and a "+_PERCENT+r" dividend on patronage\. if (?:mr|mrs|ms)\. [a-z]+ owns "+
        rf"({_COUNT}) shares with a par value of "+_AMOUNT+r" each,? and "+_AMOUNT+
        r" in receipts for the year,? what will (?:his|her) total dividend be",q)
    if m:
        ri,rp,n,par,receipts=map(_num,m.groups())
        if 0<=ri<=100 and 0<=rp<=100 and min(n,par,receipts)>0:
            return _scalar(c,"patronage",f"investment {n}*{par}*{ri}/100 + patronage {receipts}*{rp}/100",
                           (n*par*ri+receipts*rp)/100)

    m=re.fullmatch(r"([a-z][a-z .,'-]{0,60})'s "+_AMOUNT+
        r" par value preferred stock just paid its "+_AMOUNT+r" per share annual dividend\. the preferred stock has a current market price of "+
        _AMOUNT+r" a share\. the firm's marginal tax rate \(combined federal and state\) is "+_PERCENT+
        r", and the firm plans to maintain its current capital structure relationship into the future\. "
        r"the component cost of preferred stock to \1 would be closest to",q)
    if m:
        _,par,div,price,tax=m.groups()
        par,div,price,tax=map(_num,(par,div,price,tax))
        if min(par,div,price)>0 and 0<=tax<=100:
            def parse_rate(s):
                if a:=re.fullmatch(_PERCENT,s):
                    return _num(a[1])
            rates=[parse_rate(s) for s in c]
            if all(r is not None for r in rates):
                # The prompt explicitly requests the closest rate.
                exact=100*div/price
                distance=min(abs(r-exact) for r in rates)
                hits=[i for i,r in enumerate(rates) if abs(r-exact)==distance]
                if len(hits)==1:
                    return hits[0],"finance_preferred_cost",f"preferred annual yield D/P={div}/{price}; no interest tax shield; closest offered percent",str(exact)

    m=re.fullmatch(r"([a-z ]+) corporation is going to pay a total dividend of "+_AMOUNT+
        r" for the year\. *the corporation has "+_NUMBER+r" shares of "+_PERCENT+r",? "+_AMOUNT+
        r" par value preferred stock outstanding, as well as "+_NUMBER+r" shares of common stock outstanding\. *find the dividends ?per share for each class of stock",q)
    if m:
        total,n,rate,par,common=map(_num,m.groups()[1:])
        pre=par*rate/100
        if min(total,n,par,common)>0 and 0<=rate<=100 and total>=n*pre:
            def parse(s):
                if a:=re.fullmatch(_AMOUNT+r" for preferred stock, "+_AMOUNT+r" for common stock",s):
                    return tuple(map(_num,a.groups()))
            return _structured(c,"dividend_allocation",f"preferred per share {par}*{rate}/100; common residual ({total}-{n}*{pre})/{common}",(pre,(total-n*pre)/common),parse)

    m=re.fullmatch(r"([a-z]+) owned "+_NUMBER+r" shares of ([a-z]+)(?: corp\.| inc\.| corporation)? common stock that were purchased in year \d+ at "+
        _AMOUNT+r" per share\. in year \d+ \1 received a "+_PERCENT+r" non-taxable dividend of \3 common stock\. in year \d+ the stock split "+
        _NUMBER+r"-for-"+_NUMBER+r"\. in the current year \1 sold "+_NUMBER+r" shares\. what is \1's basis in the "+_NUMBER+r" shares of stock sold",q)
    if m:
        name,n,issuer,basis,rate,a,b,sold,asked=m.groups()
        n,basis,rate,a,b,sold,asked=map(_num,(n,basis,rate,a,b,sold,asked))
        if min(n,basis,a,b,sold)>0 and sold==asked and rate>=0:
            count=n*(1+rate/100)*a/b
            if sold<=count:
                return _scalar(tuple("$"+s.removeprefix("$") for s in c),"stock_basis",
                               f"unchanged total basis {n}*{basis}; post-actions shares {count}; allocate {sold}/{count}",n*basis*sold/count)

    m=re.fullmatch(r"(?:mr|mrs|ms)\. [a-z]+ owns "+_NUMBER+r" shares of [a-z -]+ common stock paying ?a dividend of "+
        _AMOUNT+r" per share, and "+_NUMBER+r" shares of its "+_PERCENT+r" "+_AMOUNT+
        r" par-value preferred stock\. how ?much ?in dividends does ?(?:he|she) receive",q)
    if m:
        n,div,mcount,rate,par=map(_num,m.groups())
        if min(n,mcount,par)>0 and 0<=rate<=100:
            return _scalar(c,"mixed_shares",f"cash dividend {n}*{div}+{mcount}*{rate}/100*{par}",n*div+mcount*rate*par/100)


def _capitalization(q,c):
    m=re.fullmatch(r"estimate the (pe|peg) ratio for a firm that has the following characteristics: length of high growth = "+_YEARS+
        r" growth rate in first "+_YEARS+r" = "+_PERCENT+r" payout ratio in first "+_YEARS+r" = "+_PERCENT+
        r" growth rate after "+_YEARS+r" = "+_PERCENT+r" payout ratio after "+_YEARS+r" = "+_PERCENT+
        r" beta = "+_NUMBER+r" risk-free rate = t-bond rate = "+_PERCENT+
        r" cost of equity = "+_PERCENT+r" \+ "+_NUMBER+r"\("+_PERCENT+r"\) = "+_PERCENT+
        r" risk premium = "+_PERCENT+r" what is the estimated (pe|peg) ratio for this firm",q)
    if m:
        kind,n,ng,g,np,p,nt,t,nd,d,beta,rf,rf2,beta2,rp,k,rp2,asked=m.groups()
        n,ng,g,np,p,nt,t,nd,d,beta,rf,rf2,beta2,rp,k,rp2=map(_num,(n,ng,g,np,p,nt,t,nd,d,beta,rf,rf2,beta2,rp,k,rp2))
        if (kind==asked and n==ng==np==nt==nd and 0<n<=100 and int(n)==n and rf==rf2
                and beta==beta2 and rp==rp2 and k==rf+beta*rp and k>t and 0<=p<=100 and 0<=d<=100 and min(g,t)>=0):
            a=(100+g)/(100+k)
            pe=p/100*sum(a**i for i in range(1,int(n)+1))+a**int(n)*(d/100)*(100+t)/(k-t)
            if kind=="peg" and g<=0:return
            return _scalar(c,kind,f"two-stage payout/E0: sum discounted growth payouts + terminal Gordon ratio; growth={g}%, discount={k}%, PE={pe}",pe/g if kind=="peg" else pe)


def _macro(q,c):
    m=re.fullmatch(r"assume that the marginal propensity to consume increased from "+_NUMBER+
        r" in year (\d+) to "+_NUMBER+r" in year (\d+)\. based on this information, which of the following is a correct conclusion",q)
    if m:
        a,y1,b,y2=map(_num,m.groups())
        if 0<=a<b<1 and y1<y2:
            old,new=1/(1-a),1/(1-b)
            def parse(s):
                if t:=re.fullmatch(r"from year (\d+) to year (\d+), the spending multiplier (increased|decreased) from "
                                   +_NUMBER+r" to "+_NUMBER,s):
                    if t[3]==("increased" if new>old else "decreased"):
                        return tuple(map(_num,(t[1],t[2],t[4],t[5])))
            return _structured(c,"multiplier",f"simple Keynesian spending multiplier 1/(1-MPC); {old} -> {new}",(y1,y2,old,new),parse)

    m=re.fullmatch(r"if the capital/output ratio is "+_NUMBER+r", and gnp rises from "+
        _AMOUNT+r" billion ?to "+_AMOUNT+r" billion, by how much can investment be expected ?to increase, assuming no depreciation\? "
        r"also, if the ?marginal propensity to consume is "+_NUMBER+
        r", what will be the extra ?changes in gnp induced by the original rise",q)
    if m:
        k,y1,y2,mpc=map(_num,m.groups())
        if k>0 and 0<=mpc<1 and y1<y2:
            inv=k*(y2-y1)
            def parse(s):
                if t:=re.fullmatch(_AMOUNT+r" billion and "+_AMOUNT+r" billion",s):
                    return tuple(map(_num,t.groups()))
            return _structured(c,"accelerator",f"capital accelerator dI=k*dY={inv}; simple expenditure multiplier dI/(1-MPC)",(inv,inv/(1-mpc)),parse)

    m=re.fullmatch(r"in corporation [a-z]+ sales in year [a-z0-9]+ amount to "+_AMOUNT+
        r"; the cost of goods sold is "+_AMOUNT+r"; administrative ex-?penses are "+_AMOUNT+
        r"; depreciation "+_AMOUNT+r"; all other ex-?penses are "+_AMOUNT+
        r"; retained earnings are "+_AMOUNT+r"; when the corporation income tax rate is "+_PERCENT+
        r", how much dividend is declared\? how much could be declared if the tax rate fell to "+_PERCENT,q)
    if m:
        rev,cogs,admin,dep,other,ret,a,b=map(_num,m.groups())
        profit=rev-cogs-admin-dep-other
        if profit>0 and 0<=b<a<=100:
            div1,div2=(profit*(1-t/100)-ret for t in (a,b))
            def parse(s):
                if t:=re.fullmatch(_AMOUNT+r" and "+_AMOUNT,s):
                    return tuple(map(_num,t.groups()))
            if min(div1,div2)>=0:
                return _structured(c,"dividend_tax",f"pretax sales minus operating expenses={profit}; retained earnings fixed; net income less retained", (div1,div2),parse)


    m=re.fullmatch(r"the following is a list of national income figures for a given year \(amount in billions of dollars\) *: "
        r"gross national product \(gnp\)"+_AMOUNT+r" transfer payments"+_NUMBER+
        r" indirect business taxes"+_NUMBER+r" personal taxes"+_NUMBER+r" capital consumption allowance"+_NUMBER+
        r" undistributed corporate profits"+_NUMBER+r" social security contributions"+_NUMBER+r" corporate income taxes"+_NUMBER+
        r" a\) compute the net national product \(nnp\) b\) determine national income \(ni\) c\) determine personal income \(pi\) d\) compute disposable income",q)
    if m:
        gnp,tr,ind,personal,capital,ret,social,corp=map(_num,m.groups())
        nnp=gnp-capital
        ni=nnp-ind
        pi=ni-ret-social-corp+tr
        di=pi-personal
        if min(nnp,ni,pi,di)>=0:
            def parse(s):
                if t:=re.fullmatch(r"net national product \(nnp\) is "+_AMOUNT+r" billion, national income \(ni\) is "+_AMOUNT+
                    r" billion, personal income \(pi\) is "+_AMOUNT+r" billion, disposable income \(di\) is "+_AMOUNT+r" billion",s):
                    return tuple(map(_num,t.groups()))
            return _structured(c,"national_income",f"NNP=GNP-capital={nnp}; NI=NNP-indirect={ni}; PI=NI-ret-social-corp+transfers={pi}; DI=PI-personal={di}",(nnp,ni,pi,di),parse)

    m=re.fullmatch(r"given the following national income accounting data, compute gnp, nnp and ni \(all figures are in billions\)\. "
        r"- compensation of employees"+_NUMBER+r" - u\.s\. exports of goods and services"+_NUMBER+
        r" - capital consumption allowance"+_NUMBER+r" - government purchases of goods and services"+_NUMBER+
        r" - indirect business taxes"+_NUMBER+r" - net private domestic investment"+_NUMBER+
        r" - transfer payments"+_NUMBER+r" - u\.s\. imports of goods and services"+_NUMBER+
        r" - personal taxes"+_NUMBER+r" - personal consumption expenditures"+_NUMBER,q)
    if m:
        wages,ex,dep,g,ind,inv,tr,im,tax,cons=map(_num,m.groups())
        gnp=cons+inv+dep+g+ex-im
        nnp=gnp-dep
        ni=nnp-ind
        if min(gnp,nnp,ni)>=0:
            def parse(s):
                if t:=re.fullmatch(r"gnp = "+_NUMBER+r", nnp = "+_NUMBER+r", ni = "+_NUMBER,s):
                    return tuple(map(_num,t.groups()))
            return _structured(c,"national_product",f"expenditure accounts with net foreign factor income absent; GNP=C+I_net+dep+G+EX-IM={gnp}; NNP={nnp}; NI={ni}",(gnp,nnp,ni),parse)

    m=re.fullmatch(r"during (\d+), (mr|mrs|ms)\. ([a-z]+) expected to earn "+_AMOUNT+
        r"\. from this ?income (?:he|she) had planned to save "+_AMOUNT+
        r"\. however, during \1, \2\. \3 got a raise which boosted (?:his|her) income to "+_AMOUNT+
        r"\.? *if \2\. \3 ended up saving a total of "+_AMOUNT+r" out ?of (?:his|her) "+_AMOUNT+
        r" income, what was (?:his|her) marginal propensity to ?consume \(mpc\) *\? "
        r"\(it may be assumed that if (?:he|she) had not received ?(?:his|her) raise, \2\. \3 would have actually saved the *"+_AMOUNT+
        r" that (?:he|she) had planned to save\.\)",q)
    if m:
        y0,s0,y1,s1,y2,s2=map(_num,m.groups()[3:])
        if y1==y2 and s0==s2 and y1>y0 and 0<=s1-s0<=y1-y0:
            value=1-(s1-s0)/(y1-y0)
            def parse(s):
                if re.fullmatch(r"\d+(?:/\d+|\.\d+)?",s):
                    return F(s)
            return _structured(c,"saving_delta",f"MPC=1-dS/dY=1-({s1}-{s0})/({y1}-{y0})",value,parse)


def infer(question: str, choices: tuple[str,...]):
    if not isinstance(question,str) or not 1<=len(question)<=850 or not isinstance(choices,tuple) or not 2<=len(choices)<=26:
        return None
    if not all(isinstance(x,str) and 0<len(x)<=320 for x in choices):
        return None
    if not re.search(r"\b(?:coupon|dividend|preferred stock|payout ratio|price index|gnp|marginal propensity|stock split)\b",question,re.I):
        return None
    q=_clean(question);c=tuple(map(_clean,choices))
    try:
        proposals=[p for f in (_cashflow,_capitalization,_macro) if (p:=f(q,c))]
        return proposals[0] if len(proposals)==1 else None
    except (ValueError,ArithmeticError,IndexError):
        return None
