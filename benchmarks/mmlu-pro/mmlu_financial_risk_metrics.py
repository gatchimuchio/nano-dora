# SPDX-License-Identifier: Apache-2.0
"""Financial statement ratios, per-share and fixed-income sensitivities."""
from math import sqrt
from mmlu_record_model import parse,require,nonnegative,positive,rates,output
FIELDS={
 "current_assets":(("total current assets",),"cash"),"current_liabilities":(("total current liabilities",),"cash"),
 "cash":(("cash and cash equivalents",),"cash"),"receivables":(("net accounts receivable","accounts receivable"),"cash"),
 "marketable":(("marketable securities","short-term investments"),"cash"),
 "inventory":(("ending inventory",),"cash"),"net_sales":(("sales","revenue","sales revenue"),"cash"),
 "cogs":(("cost of goods sold",),"cash"),"net_income":(("net earnings","profit after tax",),"cash"),
 "avg_assets":(("average total assets","average assets"),"cash"),"avg_equity":(("average shareholders' equity","average stockholders' equity","average equity"),"cash"),
 "total_assets":(("assets",),"cash"),"total_equity":(("shareholders' equity","stockholders' equity","equity"),"cash"),
 "total_debt":(("total liabilities","total debt financing"),"cash"),"ebit":(("earnings before interest and taxes","operating earnings"),"cash"),
 "interest":(("interest expense","annual interest expense"),"cash"),"pref_div":(("preferred dividends","preferred stock dividends"),"cash"),
 "common_shares":(("weighted average common shares","weighted average common shares outstanding"),"count"),
 "share_price":(("market price per share","stock price per share"),"cash"),"eps":(("earnings per share",),"cash"),
 "dps":(("dividend per share","annual dividend per share"),"cash"),"dividends":(("total common dividends",),"cash"),
 "avg_inventory":(("average inventory",),"cash"),"avg_receivables":(("average receivables","average accounts receivable"),"cash"),
 "avg_payables":(("average payables","average accounts payable"),"cash"),"credit_sales":(("annual net credit sales","net credit sales"),"cash"),
 "credit_purchases":(("annual credit purchases",),"cash"),"days":(("days in year","days in the year"),"count"),
 "duration":(("modified duration","bond modified duration"),"number"),"macaulay":(("macaulay duration",),"number"),
 "yield_rate":(("yield to maturity","annual nominal yield"),"rate"),"periods":(("compounding periods per year","payments per year"),"count"),
 "yield_change":(("change in yield","yield change per year"),"rate"),"convexity":(("modified convexity","bond convexity"),"number"),
 "bond_value":(("bond price","initial bond price","bond market value"),"cash"),
 "mean":(("expected return","mean return"),"rate"),"volatility":(("standard deviation of return","return standard deviation"),"rate"),
 "rf":(("risk-free rate","risk free rate"),"rate"),"target":(("minimum acceptable return","target return"),"rate"),
 "downside":(("downside deviation",),"rate"),"covariance":(("covariance with market","covariance with market returns"),"number"),
 "market_var":(("market return variance","variance of market returns"),"number"),
 "market_return":(("expected market return",),"rate"),"beta":(("stock beta","asset beta"),"number"),
}
def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if not p:return None
        d,t=p; t=t.replace("%age","percentage"); get=lambda *k:require(d,*k)
        def emit(rule,trace,v,kind="number"):return output("fin_metrics",rule,trace,v,choices,kind)
        routes={
        "current ratio":("current_assets","current_liabilities","number"),
        "debt ratio":("total_debt","total_assets","rate"),
        "debt-to-assets ratio":("total_debt","total_assets","rate"),
        "debt-to-equity ratio":("total_debt","total_equity","number"),
        "times interest earned":("ebit","interest","number"),
        "interest coverage ratio":("ebit","interest","number"),
        "net profit margin":("net_income","net_sales","rate"),
        "return on assets":("net_income","avg_assets","rate"),
        "return on equity":("net_income","avg_equity","rate"),
        "total asset turnover":("net_sales","avg_assets","number"),
        "inventory turnover":("cogs","avg_inventory","number"),
        "receivables turnover":("credit_sales","avg_receivables","number"),
        "payables turnover":("credit_purchases","avg_payables","number"),
        "price-to-earnings ratio":("share_price","eps","number"),
        "p/e ratio":("share_price","eps","number"),
        "dividend yield":("dps","share_price","rate"),
        "dividend payout ratio":("dps","eps","rate")}
        if t in routes:
            a,b,kind=routes[t];x,y=get(a,b);positive(y)
            if a not in ("net_income","ebit"):nonnegative(x)
            return emit("ratio",f"{a} / {b}",x/y,kind)
        if t=="quick ratio":
            cash,ar,cl,*extra=get("cash","receivables","current_liabilities",*(("marketable",) if "marketable" in d else ()))
            nonnegative(cash,ar,*extra);positive(cl)
            return emit("quick","cash + receivables + expressly stated marketable securities, divided by current liabilities",(cash+ar+sum(extra))/cl)
        if t in ("gross profit margin","gross profit"):
            x,y=get("net_sales","cogs");positive(x);nonnegative(y)
            return emit("gross_profit","sales minus cost of goods sold",(x-y)/x if "margin" in t else x-y,"rate" if "margin" in t else "cash")
        if t=="working capital":
            a,b=get("current_assets","current_liabilities");nonnegative(a,b);return emit("working_capital","current assets - current liabilities",a-b,"cash")
        if t in ("basic earnings per share","earnings per share"):
            a,pref,n=get("net_income","pref_div","common_shares");nonnegative(pref);positive(n)
            return emit("eps","(net income - preferred dividends) / weighted average common shares",(a-pref)/n,"cash")
        if t in ("days inventory outstanding","days sales outstanding","days payable outstanding","cash conversion cycle","operating cycle"):
            mapping={"days inventory outstanding":("avg_inventory","cogs"),"days sales outstanding":("avg_receivables","credit_sales"),"days payable outstanding":("avg_payables","credit_purchases")}
            modes=tuple(mapping) if t=="cash conversion cycle" else tuple(mapping)[:2] if t=="operating cycle" else (t,)
            keys=["days"]+[k for m in modes for k in mapping[m]];get(*keys);positive(d["days"])
            values=[]
            for m in modes:
                a,b=map(d.get,mapping[m]);nonnegative(a);positive(b);values.append(d["days"]*a/b)
            v=sum(values[:2])-values[2] if len(values)==3 else sum(values)
            return output("fin_metrics","days_cycle","average stock / annual flow * period; subtract DPO only from cash cycle",v,choices,units=("days",))
        if t=="modified duration":
            m,y,n=get("macaulay","yield_rate","periods");positive(m,n,1+y/n)
            return emit("duration","D_mod = D_Mac / (1 + y/m)",m/(1+y/n))
        if t in ("approximate percentage change in bond price","approximate change in bond price","estimated new bond price"):
            keys=["duration","yield_change"]+(["convexity"] if "convexity" in d else [])+(["bond_value"] if "percentage" not in t else [])
            get(*keys);positive(d["duration"]);dy=d["yield_change"];v=-d["duration"]*dy
            if "convexity" in d:nonnegative(d["convexity"]);v+=d["convexity"]*dy**2/2
            if "percentage" in t:return emit("bond_sensitivity","ΔP/P ≈ -D_mod Δy + CΔy²/2 when convexity stated",v,"rate")
            positive(d["bond_value"])
            return emit("bond_sensitivity","scale fractional price change by initial value",v*d["bond_value"]+(d["bond_value"] if "new" in t else 0),"cash")
        if t in ("sharpe ratio","sortino ratio","treynor ratio","jensen's alpha","beta"):
            if t=="sharpe ratio":
                m,r,s=get("mean","rf","volatility");positive(s);v=(m-r)/s
            elif t=="sortino ratio":
                m,r,s=get("mean","target","downside");positive(s);v=(m-r)/s
            elif t=="treynor ratio":
                m,r,b=get("mean","rf","beta");positive(b);v=(m-r)/b
            elif t=="jensen's alpha":
                m,r,mkt,b=get("mean","rf","market_return","beta");v=m-(r+b*(mkt-r))
            else:
                c,v=get("covariance","market_var");positive(v);v=c/v
            return emit("risk_adjusted","derive performance from explicitly typed risk denominator and excess return",v,"rate" if t=="jensen's alpha" else "number")
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
