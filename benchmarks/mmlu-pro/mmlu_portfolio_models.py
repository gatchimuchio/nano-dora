# SPDX-License-Identifier: Apache-2.0
"""Closed finance models: risk, required return, capital cost and payoff."""
from fractions import Fraction as F
from math import sqrt
import re

from mmlu_model_support import ASK, NUM, clean, field, field_vector, number, ratio, result


def capm(rf, beta, market):
    if abs(beta)>100 or min(rf,market)<-1: raise ValueError("invalid CAPM inputs")
    return rf+beta*(market-rf)


def portfolio_return(weights, rates):
    if len(weights)!=len(rates) or sum(weights)!=1:raise ValueError("weights must sum to one")
    return sum(w*r for w,r in zip(weights,rates))


def portfolio_variance_two(w,s1,s2,rho):
    if not 0<=w<=1 or min(s1,s2)<0 or not -1<=rho<=1:raise ValueError("invalid risk")
    return w*w*s1*s1+(1-w)**2*s2*s2+2*w*(1-w)*rho*s1*s2


def capital_cost(w_equity,c_equity,c_debt,tax):
    if not 0<=w_equity<=1 or not 0<=tax<=1 or min(c_equity,c_debt)<0:
        raise ValueError("invalid capital structure")
    return w_equity*c_equity+(1-w_equity)*c_debt*(1-tax)


def bond_price(par,coupon,yield_rate,years,periods):
    if par<=0 or min(coupon,yield_rate)<0 or not 1<=periods<=12 or not 0<years<=100:
        raise ValueError("invalid bond")
    n=years*periods
    if n.denominator!=1:raise ValueError("fractional period")
    r=yield_rate/periods
    # Fraction may have up to several hundred digits internally; bounded periods.
    n=int(n)
    return sum(par*coupon/periods/(1+r)**k for k in range(1,n+1))+par/(1+r)**n


def infer(question,choices):
    q=clean(question)
    if re.search(r"\b(?:except|not|unless|short selling)\b",q):return None
    approximate=bool(re.search(r"\b(?:approximately|closest|nearest|round(?:ed)?)\b",q))
    r=lambda names: field(q,names,rate=True)
    f=lambda names: field(q,names)
    c=lambda names: field(q,names,cash=True)
    try:
        # CAPM is a specific pricing relation. Distinguish market premium from total expected return.
        if re.search(r"\b(?:capm|capital asset pricing model)\b",q) and re.search(ASK+r"(?:expected|required) (?:rate of )?return|(?:expected|required) (?:rate of )?return\s*(?:\(.*\))?\s*$",q):
            rf=r("risk[- ]free (?:rate|return)")
            beta=f("beta")
            try: mr=r("(?:expected )?market (?:return|rate of return)")
            except ValueError: mr=rf+r("market (?:risk )?premium")
            val=capm(rf,beta,mr)
            return result("portfolio_capm",f"rf={rf}; market={mr}; beta={beta}; rf+beta*(market-rf)",val,choices,"rate",approximate=approximate)
        if re.search(r"\b(?:wacc|weighted average cost of capital)\b",q) and re.search(ASK+r"(?:after-tax )?(?:wacc|weighted average cost of capital)",q):
            tax=r("(?:corporate |marginal )?tax rate")
            equity=r("(?:weight of equity|equity weight|equity proportion)")
            ke=r("(?:cost of equity|equity cost)")
            # Do not apply an extra shield to an already after-tax cost.
            if "after-tax cost of debt" in q or "after tax cost of debt" in q:return None
            kd=r("(?:pre-tax |pretax |before-tax )?(?:cost of debt|debt cost)")
            try: debt=r("(?:debt weight|weight of debt|debt proportion)")
            except ValueError: debt=1-equity
            if equity+debt!=1:return None
            val=capital_cost(equity,ke,kd,tax)
            return result("portfolio_wacc",f"we={equity}; wd={debt}; ke={ke}; kd={kd}; t={tax}; we*ke+wd*kd*(1-t)",val,choices,"rate",approximate=approximate)
        if re.search(r"\bportfolio\b",q) and re.search(ASK+r"(?:the )?(?:portfolio(?:'s)? (?:expected )?return|expected (?:rate of )?return (?:of|on) (?:the )?portfolio)",q):
            weights=field_vector(q,"weights|portfolio weights")
            rates=field_vector(q,"expected returns|asset returns|rates of return|returns")
            if "returns in %" in q or "returns (%" in q or "percentage returns" in q:rates=tuple(x/100 for x in rates)
            val=portfolio_return(weights,rates)
            return result("portfolio_weighted_return",f"weights={weights}; returns={rates}; sum(w_i*r_i)",val,choices,"rate",approximate=approximate)
        request=re.search(ASK+r"(?:portfolio(?:'s)? )?(?:return )?(variance|standard deviation|volatility)(?: of (?:the )?portfolio)?",q)
        if request and "portfolio" in q and "correlation" in q:
            if not re.search(r"\b(?:two assets|two stocks|two securities|2 assets|asset 1|asset a)\b",q):return None
            w=r("(?:asset (?:1|a) weight|weight (?:in|of) asset (?:1|a)|weight of stock (?:1|a)|first asset weight)")
            s1=r("(?:asset (?:1|a) (?:standard deviation|volatility)|standard deviation of asset (?:1|a)|volatility of asset (?:1|a))")
            s2=r("(?:asset (?:2|b) (?:standard deviation|volatility)|standard deviation of asset (?:2|b)|volatility of asset (?:2|b))")
            rho=f("correlation(?: coefficient)?")
            v=portfolio_variance_two(w,s1,s2,rho)
            if v<0:return None
            kind=request[1]
            val=v if kind=="variance" else sqrt(v)
            return result("portfolio_two_asset_"+kind.replace(" ","_"),f"w={w}; s1={s1}; s2={s2}; rho={rho}; variance={v}",val,choices,"number" if kind=="variance" else "rate",approximate=approximate or kind!="variance")
        # Payoff at expiration and profit are not interchangeable.
        if re.search(r"\b(?:call|put) option\b",q) and re.search(r"\b(?:at expiration|at expiry|at maturity|expires)\b",q):
            pos=re.search(r"\b(long|short) (?:position in )?(?:a |one )?(call|put) option\b",q)
            ask=re.search(ASK+r"(?:per-share |per share |net )?(payoff|profit|loss)(?: per share)?",q)
            if pos and ask:
                strike=c("(?:exercise|strike) price")
                spot=c("(?:stock|underlying|asset) price (?:at expiration|at expiry|at maturity)|expiration (?:stock |asset )?price|terminal (?:stock |asset )?price")
                val=max(F(0),spot-strike) if pos[2]=="call" else max(F(0),strike-spot)
                if pos[1]=="short":val=-val
                if ask[1]!="payoff":
                    premium=c("(?:option )?premium(?: per share)?")
                    val += premium if pos[1]=="short" else -premium
                    if ask[1]=="loss":
                        if val>0:return None
                        val=-val
                if min(strike,spot)<0:return None
                if re.search(r"\b(?:options|contracts?|shares)\b",q) and "per share" not in q:return None
                return result("portfolio_option_"+ask[1],f"{pos[1]} {pos[2]}; S={spot}; K={strike}; {ask[1]}={val}",val,choices,"cash",approximate=approximate)
        if "bond" in q and re.search(ASK+r"(?:the )?(?:bond(?:'s)? (?:current )?(?:price|value)|(?:current )?(?:price|value) of (?:the )?bond|present value)",q):
            par=c("(?:face|par|maturity) value")
            coupon=r("(?:annual )?coupon rate")
            y=r("(?:annual )?(?:yield to maturity|ytm|required yield|market yield)")
            try: years=f("years? to maturity|maturity in years|remaining maturity")
            except ValueError:
                m=re.search(rf"\b(?:matures in|maturity of|has)\s*({NUM})\s*years?\b",q)
                if not m:return None
                years=number(m[1])
            if re.search(r"\b(?:semiannual(?:ly)?|semi-annual(?:ly)?|twice a year)\b",q):freq=2
            elif "quarterly" in q:freq=4
            elif re.search(r"\b(?:annual(?:ly)? payments?|paid annually|annual(?:ly)? coupons?|coupons? (?:are )?paid annually)\b",q):freq=1
            else:return None
            v=bond_price(par,coupon,y,years,freq)
            return result("portfolio_bond_discount",f"par={par}; coupon={coupon}; y={y}; years={years}; periods={freq}; PV(coupons)+PV(par)",v,choices,"cash",approximate=True)
        if "bond" in q and re.search(ASK+r"(?:the )?(?:bond(?:'s)? )?current yield",q):
            price=c("(?:current |market )?price")
            try: coupon=c("annual coupon(?: payment)?")
            except ValueError: coupon=c("(?:face|par) value")*r("(?:annual )?coupon rate")
            if min(price,coupon)<=0:return None
            return result("portfolio_current_yield",f"annual cash coupon={coupon}; price={price}; current yield=coupon/price",coupon/price,choices,"rate",approximate=approximate)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
