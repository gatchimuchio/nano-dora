# SPDX-License-Identifier: Apache-2.0
"""No-arbitrage identities for explicit frictionless simplified markets."""
from fractions import Fraction as F
from math import exp
from mmlu_record_model import parse,require,positive,nonnegative,output
FIELDS={
 "spot":(("spot price","underlying spot price","current stock price"),"cash"),
 "strike":(("exercise price","strike price"),"cash"),
 "call":(("european call premium","call price"),"cash"),
 "put":(("european put premium","put price"),"cash"),
 "present_strike":(("present value of strike","present value of exercise price"),"cash"),
 "domestic_rate":(("domestic annual effective interest rate","domestic risk-free rate"),"rate"),
 "foreign_rate":(("foreign annual effective interest rate","foreign risk-free rate"),"rate"),
 "rate":(("annual effective risk-free rate","annual risk-free rate","risk-free rate"),"rate"),
 "cont_rate":(("continuously compounded risk-free rate",),"rate"),
 "dividend_yield":(("continuous dividend yield","continuously compounded dividend yield"),"rate"),
 "time":(("time to maturity","years to maturity","maturity years"),"number"),
 "exchange_spot":(("spot exchange rate domestic per foreign","spot domestic currency per foreign"),"number"),
 "exchange_forward":(("forward exchange rate domestic per foreign","forward domestic currency per foreign"),"number"),
 "terminal":(("terminal stock price","underlying price at expiration","stock price at expiration"),"cash"),
 "lower_strike":(("low strike","lower exercise price"),"cash"),"upper_strike":(("high strike","upper exercise price"),"cash"),
 "lower_premium":(("lower strike call premium","lower strike put premium"),"cash"),"upper_premium":(("upper strike call premium","upper strike put premium"),"cash"),
}
def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if not p:return None
        d,t=p;g=lambda *k:require(d,*k)
        def emit(k,trace,v,kind="cash"):return output("deriv_exchange",k,trace,v,choices,kind)
        if t in ("european call price by no-dividend put-call parity","european put price by no-dividend put-call parity","synthetic forward value by no-dividend put-call parity"):
            k="call" if "put price" in t else "put"
            if "synthetic" in t:
                s,p=g("spot","present_strike");positive(s,p);v=s-p
            else:
                s,p,o=g("spot","present_strike",k);positive(s,p);nonnegative(o)
                v=o+s-p if k=="put" else o-s+p
                if v<0:return None
            return emit("put_call_parity","C-P=S-PV(K) under equal expiration and no dividends",v)
        if t in ("no-dividend forward price with annual compounding","no-dividend forward price with continuous compounding","forward price with continuous dividend yield"):
            if "annual" in t:
                s,r,n=g("spot","rate","time");positive(s,1+r);nonnegative(n)
                if n.denominator!=1 or n>100:return None
                v=s*(1+r)**int(n)
            elif "dividend yield" in t:
                s,r,n,q=g("spot","cont_rate","time","dividend_yield");positive(s);nonnegative(n,q);v=s*exp(float((r-q)*n))
            else:
                s,r,n=g("spot","cont_rate","time");positive(s);nonnegative(n);v=s*exp(float(r*n))
            return emit("forward","carry spot at risk-free rate, less explicitly specified continuous dividend yield",v)
        if t in ("covered interest parity forward exchange rate domestic per foreign","covered interest parity implied domestic rate","covered interest parity implied foreign rate"):
            if t=="covered interest parity forward exchange rate domestic per foreign":
                s,r,h,n=g("exchange_spot","domestic_rate","foreign_rate","time");positive(s,1+r,1+h,n)
                if n.denominator!=1 or n>100:return None
                v=s*((1+r)/(1+h))**int(n);kind="number"
            else:
                unknown="domestic_rate" if "domestic rate" in t else "foreign_rate";other="foreign_rate" if unknown=="domestic_rate" else "domestic_rate"
                s,f,n,o=g("exchange_spot","exchange_forward","time",other);positive(s,f,1+o,n)
                if n!=1:return None
                v=f/s*(1+o)-1 if unknown=="domestic_rate" else s/f*(1+o)-1;kind="rate"
            return emit("covered_interest_parity","same domestic-currency return on domestic and hedged foreign deposits; quote domestic per foreign",v,kind)
        if t in ("long straddle profit at expiration","short straddle profit at expiration","long straddle lower break-even price","long straddle upper break-even price","long straddle maximum loss"):
            keys=["strike","call","put"]+(["terminal"] if "profit" in t else [])
            g(*keys);k,c,p=(d[x] for x in ("strike","call","put"));positive(k);nonnegative(c,p);total=c+p
            if "profit" in t:
                nonnegative(d["terminal"]);v=abs(d["terminal"]-k)-total
                if t.startswith("short"):v=-v
            elif "lower" in t:
                v=k-total
                if v<0:return None
            elif "upper" in t:v=k+total
            else:v=total
            return emit("straddle","combine equal-strike call and put payoff, subtract both premiums for long",v)
        if t in ("bull call spread profit at expiration","bear put spread profit at expiration","bull call spread maximum profit","bear put spread maximum profit","bull call spread maximum loss","bear put spread maximum loss"):
            keys=["lower_strike","upper_strike","lower_premium","upper_premium"]+(["terminal"] if "at expiration" in t else [])
            g(*keys);k,h,c,p=(d[x] for x in keys[:4]);positive(k,h-k);nonnegative(c,p)
            bull=t.startswith("bull");net=c-p if bull else p-c
            if not 0<=net<=h-k:return None
            if "expiration" in t:
                x=d["terminal"];nonnegative(x);v=max(0,x-k)-max(0,x-h)-net if bull else max(0,h-x)-max(0,k-x)-net
            elif "loss" in t:v=net
            else:v=h-k-net
            return emit("vertical_spread","combine explicitly oriented long and short option payoffs and net premium",v)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
