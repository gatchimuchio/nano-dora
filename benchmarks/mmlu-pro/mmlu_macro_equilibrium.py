# SPDX-License-Identifier: Apache-2.0
"""Explicit national accounts, fiscal multipliers and equilibrium models."""
from fractions import Fraction as F
from mmlu_record_model import parse,require,nonnegative,positive,rates,output

FIELDS={
 "c0":(("autonomous consumption","intercept of consumption"),"cash"),
 "mpc":(("marginal propensity to consume",),"rate"),
 "investment":(("planned investment","autonomous investment"),"cash"),
 "government":(("government spending","government purchases"),"cash"),
 "tax":(("lump-sum taxes","lump sum tax","lump-sum tax","taxes"),"cash"),
 "tax_rate":(("proportional income tax rate","proportional tax rate"),"rate"),
 "net_exports":(("net exports",),"cash"),
 "delta_g":(("change in government spending","increase in government spending","government spending change"),"cash"),
 "delta_t":(("change in lump-sum taxes","change in taxes","increase in taxes"),"cash"),
 "delta_y":(("target income change","desired change in equilibrium income","desired increase in output"),"cash"),
 "consumption":(("consumption expenditure","personal consumption expenditure","personal consumption"),"cash"),
 "exports":(("exports",),"cash"),"imports":(("imports",),"cash"),
 "nominal_gdp":(("nominal output",),"cash"),"real_gdp":(("real output",),"cash"),
 "deflator":(("gdp deflator","price index"),"number"),
 "old_cpi":(("previous cpi","initial cpi","base cpi"),"number"),
 "new_cpi":(("current cpi","final cpi"),"number"),
 "old_real_gdp":(("previous real gdp","initial real gdp"),"cash"),
 "new_real_gdp":(("current real gdp","final real gdp"),"cash"),
 "population":(("population size",),"count"),
 "currency_ratio":(("currency to deposit ratio","currency-deposit ratio"),"rate"),
 "reserve_ratio":(("required reserve ratio","required reserve-to-deposit ratio"),"rate"),
 "excess_ratio":(("excess reserve ratio","excess reserve-to-deposit ratio"),"rate"),
 "monetary_base":(("high-powered money","monetary base"),"cash"),
 "demand_intercept":(("demand quantity intercept","quantity demanded intercept"),"number"),
 "demand_slope":(("demand price coefficient","absolute demand slope"),"number"),
 "supply_intercept":(("supply quantity intercept","quantity supplied intercept"),"number"),
 "supply_slope":(("supply price coefficient",),"number"),
 "unit_tax":(("per-unit tax","specific tax"),"number"),
}

def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if not p:return None
        d,t=p
        def get(*k):return require(d,*k)
        def emit(rule,tr,v,kind="number"):return output("macro",rule,tr,v,choices,kind)
        if t in ("equilibrium income","equilibrium national income","equilibrium output","keynesian equilibrium output","keynesian equilibrium income"):
            keys=["c0","mpc","investment","government"]+[k for k in ("tax","tax_rate","net_exports") if k in d]
            get(*keys)
            b=d["mpc"];r=d.get("tax_rate",F(0)); rates(b,r)
            nonnegative(d["c0"],d["investment"],d["government"],d.get("tax",0))
            denom=1-b*(1-r);positive(denom)
            income=(d["c0"]-b*d.get("tax",0)+d["investment"]+d["government"]+d.get("net_exports",0))/denom
            nonnegative(income)
            return emit("income_equilibrium","Y=C0+b[(1-t)Y-T]+I+G+NX",income,"cash")
        if t in ("government spending multiplier","spending multiplier","fiscal spending multiplier","lump-sum tax multiplier","tax multiplier","balanced budget multiplier","balanced-budget multiplier","change in equilibrium income","change in equilibrium output","required change in government spending","required change in lump-sum taxes"):
            keys=["mpc"]+[k for k in ("tax_rate","delta_g","delta_t","delta_y") if k in d];get(*keys)
            b=d["mpc"];r=d.get("tax_rate",F(0));rates(b,r);m=1-b*(1-r);positive(m)
            shocks=set(d)&{"delta_g","delta_t","delta_y"}
            if t.endswith("multiplier"):
                if shocks:return None
                v=(-b if "tax multiplier" in t else (1-b if "budget" in t else 1))/m
            elif t.startswith("change"):
                if not shocks or "delta_y" in shocks:return None
                v=(d.get("delta_g",0)-b*d.get("delta_t",0))/m
            else:
                if shocks!={"delta_y"}:return None
                v=d["delta_y"]*m if "government" in t else -d["delta_y"]*m/b
            return emit("fiscal_multiplier","solve the Keynesian income derivative with proportional tax leakage",v,"number" if t.endswith("multiplier") else "cash")
        if t in ("gdp","gross domestic product","gdp by expenditure","expenditure approach gdp") or t=="nominal gdp" and "consumption" in d:
            c,i,g,x,m=get("consumption","investment","government","exports","imports");nonnegative(c,i,g,x,m)
            return emit("expenditure_gdp","GDP=C+I+G+X-M",c+i+g+x-m,"cash")
        if t in ("gdp deflator","real gdp","real gross domestic product","nominal gdp"):
            if t=="gdp deflator":
                n,r=get("nominal_gdp","real_gdp");positive(r);nonnegative(n);v=n/r*100
            elif t.startswith("real"):
                n,dfl=get("nominal_gdp","deflator");positive(dfl);nonnegative(n);v=n/dfl*100
            else:
                r,dfl=get("real_gdp","deflator");positive(dfl);nonnegative(r);v=r*dfl/100
            return emit("price_level_identity","nominal GDP = real GDP times deflator/100",v,"number" if t=="gdp deflator" else "cash")
        if t in ("inflation rate","percentage change in cpi","real gdp growth rate","real economic growth rate"):
            old,new=get(*(("old_cpi","new_cpi") if "inflation" in t or "cpi" in t else ("old_real_gdp","new_real_gdp")))
            positive(old);nonnegative(new)
            return emit("growth_rate","(final value-initial value)/initial value",(new-old)/old,"rate")
        if t in ("real gdp per capita","nominal gdp per capita"):
            y,pop=get("real_gdp" if t.startswith("real") else "nominal_gdp","population");nonnegative(y);positive(pop)
            return emit("gdp_per_capita","GDP/population",y/pop,"cash")
        if t in ("money multiplier","money supply"):
            keys=["currency_ratio","reserve_ratio","excess_ratio"]+(["monetary_base"] if t=="money supply" else [])
            c,r,e,*base=get(*keys);rates(c,r,e);
            if r+e>1:return None
            positive(c+r+e);nonnegative(*base)
            return emit("money_multiplier","m=(1+c)/(c+r+e); M=mB",(1+c)/(c+r+e)*(base[0] if base else 1),"cash" if base else "number")
        if t in ("equilibrium price","equilibrium quantity","consumer price after tax","producer price after tax","quantity after tax","tax revenue","consumer tax incidence","producer tax incidence","deadweight loss from tax"):
            taxed=t not in ("equilibrium price","equilibrium quantity")
            x,a,y,b,*tax=get("demand_intercept","demand_slope","supply_intercept","supply_slope",*(("unit_tax",) if taxed else ()))
            positive(a,b);nonnegative(*tax)
            p0=(x-y)/(a+b);q0=x-a*p0;nonnegative(p0,q0)
            tax=tax[0] if tax else F(0)
            ps=(x-y-a*tax)/(a+b);pc=ps+tax;q=x-a*pc
            nonnegative(ps,pc,q)
            v={"equilibrium price":p0,"equilibrium quantity":q0,"consumer price after tax":pc,"producer price after tax":ps,"quantity after tax":q,"tax revenue":q*tax,"consumer tax incidence":pc-p0,"producer tax incidence":p0-ps,"deadweight loss from tax":tax*(q0-q)/2}[t]
            return emit("linear_market_tax","Qd=a-bPc=Qs=c+dPs; Pc-Ps=tax",v)
    except (ValueError,ZeroDivisionError,OverflowError):
        return None
    return None
