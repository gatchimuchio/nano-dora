# SPDX-License-Identifier: Apache-2.0
"""Cost-volume-profit, standard cost and investment-centre accounting."""
from fractions import Fraction as F
from math import ceil
from mmlu_record_model import parse,require,nonnegative,positive,rates,output

FIELDS={
 "selling_price":(("unit selling price","sales price per unit","selling price per unit"),"cash"),
 "variable_cost":(("unit variable cost","variable cost per unit"),"cash"),
 "fixed_cost":(("total fixed cost","fixed costs","total fixed costs"),"cash"),
 "units":(("units sold","sales volume","actual units sold"),"count"),
 "target_profit":(("target operating income","target pretax profit","target pre-tax profit"),"cash"),
 "target_net_income":(("target after-tax income","target after-tax profit"),"cash"),
 "tax_rate":(("income tax rate",),"rate"),
 "actual_price":(("actual price per unit of material","actual material price","actual material price per unit","actual price per unit"),"cash"),
 "standard_price":(("standard price per unit of material","standard material price","standard material price per unit","standard price per unit"),"cash"),
 "actual_quantity":(("actual quantity used","actual materials used","actual quantity purchased"),"number"),
 "standard_quantity":(("standard quantity allowed","standard material quantity allowed","standard quantity for actual output"),"number"),
 "actual_rate":(("actual wage rate","actual rate per hour","actual labor rate"),"cash"),
 "standard_rate":(("standard wage rate","standard rate per hour","standard labor rate"),"cash"),
 "actual_hours":(("actual labor hours","actual direct labor hours"),"number"),
 "standard_hours":(("standard hours allowed","standard labor hours allowed"),"number"),
 "actual_overhead":(("actual variable overhead","actual variable manufacturing overhead"),"cash"),
 "budget_fixed":(("budgeted fixed overhead","budget fixed overhead"),"cash"),
 "standard_fixed_rate":(("standard fixed overhead rate","standard fixed overhead rate per hour"),"cash"),
 "actual_fixed":(("actual fixed overhead","actual fixed manufacturing overhead"),"cash"),
 "operating_income":(("net operating income","segment operating income"),"cash"),
 "average_assets":(("average operating assets","average invested capital","average investment"),"cash"),
 "sales":(("net sales","sales revenue"),"cash"),
 "required_return":(("required rate of return","minimum required return"),"rate"),
 "cost_pool":(("overhead cost pool","activity cost pool"),"cash"),
 "total_driver":(("total activity driver units","total cost driver units"),"number"),
 "used_driver":(("used activity driver units","product activity driver units","product cost driver units"),"number"),
}

def _label(t, v, choices, trace):
    # All signed cost variances are actual minus standard; negative is favourable.
    if t.endswith("absolute variance"):
        return output("managerial","variance_magnitude",trace,abs(v),choices,"cash")
    target = "favorable" if v<0 else "unfavorable" if v>0 else "zero"
    import re
    from mmlu_model_support import clean,number,NUM
    hits=[]
    for i,c in enumerate(choices):
        s=clean(c).replace("favourable","favorable")
        m=re.fullmatch(rf"\$?\s*({NUM})\s*(?:dollars?\s*)?(favorable|unfavorable|f|u|zero)",s)
        if m and number(m[1])==abs(v) and {"f":"favorable","u":"unfavorable"}.get(m[2],m[2])==target:
            hits.append(i)
    if len(hits)==1:
        return hits[0],"managerial_cost_variance",trace,str(v)
    if hits:return None
    if "signed" in t:
        return output("managerial","signed_variance",trace,v,choices,"cash")
    return None

def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if not p:return None
        d,t=p
        get=lambda *k:require(d,*k)
        emit=lambda rule,trace,v,kind="number":output("managerial",rule,trace,v,choices,kind)
        if t in ("unit contribution margin","contribution margin per unit","contribution margin ratio","break-even units","break even units","break-even sales revenue","break even sales revenue","units for target operating income","units for target pretax profit","units for target after-tax income","operating profit","operating income","margin of safety in units","margin of safety in sales dollars","margin of safety ratio","degree of operating leverage","total contribution margin"):
            keys=["selling_price","variable_cost"]
            if t not in ("unit contribution margin","contribution margin per unit","contribution margin ratio","total contribution margin"):keys+=["fixed_cost"]
            if t in ("units for target operating income","units for target pretax profit"):keys+=["target_profit"]
            elif t=="units for target after-tax income":keys+=["target_net_income","tax_rate"]
            elif t in ("operating profit","operating income","margin of safety in units","margin of safety in sales dollars","margin of safety ratio","degree of operating leverage","total contribution margin"):keys+=["units"]
            get(*keys)
            p,v=d["selling_price"],d["variable_cost"];positive(p);nonnegative(v)
            c=p-v
            if c<=0:return None
            if "fixed_cost" in d:nonnegative(d["fixed_cost"])
            if "units" in d:nonnegative(d["units"])
            fixed=d.get("fixed_cost",0);n=d.get("units",0)
            if t in ("unit contribution margin","contribution margin per unit"):amt=c;kind="cash"
            elif t=="contribution margin ratio":amt=c/p;kind="rate"
            elif t in ("break-even units","break even units"):amt=ceil(fixed/c);kind="number"
            elif "break" in t:amt=fixed*p/c;kind="cash"
            elif t.startswith("units for"):
                if "tax_rate" in d:
                    rates(d["tax_rate"]);positive(1-d["tax_rate"]);goal=d["target_net_income"]/(1-d["tax_rate"])
                else:goal=d["target_profit"]
                nonnegative(goal);amt=ceil((fixed+goal)/c);kind="number"
            elif t=="total contribution margin":amt=n*c;kind="cash"
            elif t.startswith("margin of safety"):
                amt=n-fixed/c;kind="number"
                if t.endswith("dollars"):amt*=p;kind="cash"
                if t.endswith("ratio"):positive(n);amt/=n;kind="rate"
            elif t=="degree of operating leverage":positive(n*c-fixed);amt=n*c/(n*c-fixed);kind="number"
            else:amt=n*c-fixed;kind="cash"
            return emit("cvp","contribution per unit = price - variable cost; profit = units * contribution - fixed cost; preserve target units and taxes",amt,kind)
        vtarget=t.replace("signed ","").replace("absolute variance","variance")
        if vtarget in ("material price variance","materials price variance","material quantity variance","materials quantity variance","total material cost variance","labor rate variance","labour rate variance","labor efficiency variance","labour efficiency variance","total labor cost variance","variable overhead spending variance","variable overhead efficiency variance","total variable overhead variance","fixed overhead budget variance","fixed overhead volume variance","total fixed overhead variance"):
            if "material" in vtarget:
                keys=("actual_price","standard_price","actual_quantity") if "price" in vtarget else ("standard_price","actual_quantity","standard_quantity") if "quantity" in vtarget else ("actual_price","standard_price","actual_quantity","standard_quantity")
                nonnegative(*get(*keys));a,s,q,n=(d.get(k,0) for k in ("actual_price","standard_price","actual_quantity","standard_quantity"))
                value=(a-s)*q if "price" in vtarget else (q-n)*s if "quantity" in vtarget else a*q-s*n
            elif "labor" in vtarget or "labour" in vtarget:
                keys=("actual_rate","standard_rate","actual_hours") if "rate" in vtarget else ("standard_rate","actual_hours","standard_hours") if "efficiency" in vtarget else ("actual_rate","standard_rate","actual_hours","standard_hours")
                nonnegative(*get(*keys));a,s,q,n=(d.get(k,0) for k in ("actual_rate","standard_rate","actual_hours","standard_hours"))
                value=(a-s)*q if "rate" in vtarget else (q-n)*s if "efficiency" in vtarget else a*q-s*n
            elif "variable overhead" in vtarget:
                keys=("actual_overhead","standard_rate","actual_hours") if "spending" in vtarget else ("standard_rate","actual_hours","standard_hours") if "efficiency" in vtarget else ("actual_overhead","standard_rate","standard_hours")
                nonnegative(*get(*keys));a,s,q,n=(d.get(k,0) for k in ("actual_overhead","standard_rate","actual_hours","standard_hours"))
                value=a-s*q if "spending" in vtarget else (q-n)*s if "efficiency" in vtarget else a-s*n
            else:
                keys=("actual_fixed","budget_fixed") if "budget" in vtarget else ("budget_fixed","standard_fixed_rate","standard_hours") if "volume" in vtarget else ("actual_fixed","standard_fixed_rate","standard_hours")
                nonnegative(*get(*keys));a,b,s,n=(d.get(k,0) for k in ("actual_fixed","budget_fixed","standard_fixed_rate","standard_hours"))
                value=a-b if "budget" in vtarget else b-s*n if "volume" in vtarget else a-s*n
            return _label(t,value,choices,"signed actual cost minus standard cost; isolate requested price/rate, efficiency/volume, or total effect")
        if t in ("return on investment","roi","residual income","operating margin","asset turnover"):
            keys=("operating_income","average_assets","required_return") if t=="residual income" else ("operating_income","sales") if t=="operating margin" else ("sales","average_assets") if t=="asset turnover" else ("operating_income","average_assets")
            get(*keys)
            if "average_assets" in d:positive(d["average_assets"])
            if "sales" in d:positive(d["sales"])
            if t=="residual income":rates(d["required_return"]);amt=d["operating_income"]-d["average_assets"]*d["required_return"];kind="cash"
            elif t=="asset turnover":amt=d["sales"]/d["average_assets"];kind="number"
            else:amt=d["operating_income"]/d["sales" if t=="operating margin" else "average_assets"];kind="rate"
            return emit("segment_evaluation","evaluate segment using stated average capital, sales and operating income",amt,kind)
        if t in ("activity rate","cost driver rate","overhead allocation","allocated overhead","activity cost assigned"):
            keys=("cost_pool","total_driver") if "rate" in t else ("cost_pool","total_driver","used_driver")
            get(*keys);nonnegative(d["cost_pool"]);positive(d["total_driver"])
            value=d["cost_pool"]/d["total_driver"]
            if "used_driver" in d:
                if not 0<=d["used_driver"]<=d["total_driver"]:return None
                value*=d["used_driver"]
            return emit("activity_based_costing","activity cost pool / total driver units; optionally multiply by product driver",value,"cash")
    except (ValueError, KeyError, ZeroDivisionError, OverflowError):return None
