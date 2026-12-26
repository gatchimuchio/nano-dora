# SPDX-License-Identifier: Apache-2.0
"""Working capital operating and cash-conversion cycles, annual activity ratios."""
from mmlu_r30q_support import *

def cycle(i,r,p,rev,cogs,d,kind):
    nonnegative(i,r,p);positive(rev,cogs,d)
    if d not in (360,365,366):raise ValueError("explicit annual convention")
    inv=i/cogs*d;recv=r/rev*d;pay=p/cogs*d
    return {"inventory":inv,"receivable":recv,"payable":pay,"operating":inv+recv,"cash":inv+recv-pay}[kind]

def roe(m,t,e):
    nonnegative(t,e)
    return m*t*e

def leverage(f,op,i,kind):
    positive(op);nonnegative(f,i)
    if i>=op:raise ValueError("positive pretax operating profit required")
    return {"operating":(op+f)/op,"financial":op/(op-i),"combined":(op+f)/(op-i)}[kind]

MODELS=(
 Model(r"annual working capital cycle model|annual operating cycle analysis",{"i":cash("average inventory"),"r":cash("average accounts receivable"),"p":cash("average accounts payable"),"rev":cash("annual credit sales"),"cogs":cash("annual cost of goods sold"),"d":scalar("days in year|days per year")},{
 t:out("working_capital_"+k,"annual average balances converted to days using declared annual flow and year length",lambda k=k,**v:cycle(**v,kind=k),units=("days",),approx=True)
 for t,k in ((r"days inventory outstanding","inventory"),(r"days sales outstanding","receivable"),(r"days payable outstanding","payable"),(r"operating cycle","operating"),(r"cash conversion cycle","cash"))}),
 Model(r"three-factor dupont model|dupont roe decomposition",{"m":rate("net profit margin"),"t":scalar("total asset turnover|asset turnover"),"e":scalar("equity multiplier")},{
 r"return on equity|roe":out("dupont_roe","net margin times asset turnover times equity multiplier",roe,kind="rate")}),
 Model(r"linear operating leverage and fixed interest model",{"f":cash("fixed operating cost"),"op":cash("operating profit|ebit"),"i":cash("fixed interest expense|interest expense")},{
 t:out("degree_"+k+"_leverage","fixed-cost and fixed-interest sensitivity of earnings to activity",lambda k=k,**v:leverage(**v,kind=k),approx=True)
 for t,k in ((r"degree of operating leverage","operating"),(r"degree of financial leverage","financial"),(r"degree of combined leverage","combined"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
