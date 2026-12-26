# SPDX-License-Identifier: Apache-2.0
"""Linear-output competition, monopoly, duopoly and welfare under explicit models."""
from fractions import Fraction as F
from mmlu_record_model import parse,require,positive,nonnegative,output
from mmlu_model_support import clean,number,NUM,result
import re
FIELD={
 "demand_intercept":(("inverse demand intercept","price intercept","market choke price"),"number"),
 "demand_slope":(("inverse demand slope magnitude","inverse demand slope","absolute inverse demand slope"),"number"),
 "marginal_cost":(("constant marginal cost","unit marginal cost"),"number"),
 "marginal_cost_1":(("firm 1 marginal cost","firm a marginal cost","leader marginal cost"),"number"),
 "marginal_cost_2":(("firm 2 marginal cost","firm b marginal cost","follower marginal cost"),"number"),
 "firm_count":(("number of firms","number of identical firms"),"count"),
 "fixed_cost":(("total fixed cost","monopolist fixed cost","fixed cost per firm"),"number"),
}
ASK=r"(?:find|calculate|compute|determine|what is)\s+(?:the\s+)?"
def infer(question,choices):
    q=clean(question)
    try:
        m=re.fullmatch(rf"(?:(?:symmetric )?cournot (?:competition|oligopoly|model)|(?:linear )?monopoly model|stackelberg (?:duopoly|model)|asymmetric cournot duopoly|perfectly competitive market)\s*:\s*(.+?)\s*[.;]\s*{ASK}(.+)",q)
        if m:
            model=q[:q.index(":")]
            parsed=parse("data: "+m[1]+". calculate "+m[2],FIELD)
            if not parsed:return None
            d,t=parsed
        else:
            # A compact algebraic statement of one linear inverse-demand market.
            m=re.fullmatch(rf"(?:in |consider )?(?:a )?(monopoly|perfect competition|cournot duopoly|stackelberg duopoly) (?:market )?with (?:inverse demand )?p\s*=\s*({NUM})\s*-\s*({NUM})\s*q and constant marginal cost\s*(?:is|=|of)?\s*({NUM})[.,;]\s*{ASK}(.+)",q)
            if not m:return None
            model=m[1];d=dict(zip(("demand_intercept","demand_slope","marginal_cost"),map(number,m.group(2,3,4))));t=m[5]
            if "cournot" in model:d["firm_count"]=F(2)
            if "stackelberg" in model:
                mc=d.pop("marginal_cost");d["marginal_cost_1"]=mc;d["marginal_cost_2"]=mc
        a,b=(d[k] for k in ("demand_intercept","demand_slope"));positive(a,b)
        fixed=d.get("fixed_cost",0);nonnegative(fixed)
        extras=("fixed_cost",) if "fixed_cost" in d else ()
        base=("demand_intercept","demand_slope")
        qi=qj=None
        if model.startswith(("monopoly","linear monopoly")):
            _,_,c,*_=require(d,*base,"marginal_cost",*extras);nonnegative(c);positive(a-c)
            qi=Q=(a-c)/(2*b);variable_profit=(a-b*Q-c)*Q;cost=c*Q
            n=1
        elif "perfect" in model:
            _,_,c=require(d,*base,"marginal_cost");nonnegative(c);positive(a-c);Q=(a-c)/b;cost=c*Q;variable_profit=0;n=1
        elif "asymmetric" in model or "stackelberg" in model:
            _,_,c1,c2,*_=require(d,*base,"marginal_cost_1","marginal_cost_2",*extras);nonnegative(c1,c2)
            qi=(a-2*c1+c2)/(2*b if "stackelberg" in model else 3*b);qj=(a-c2-b*qi)/(2*b)
            positive(qi,qj);Q=qi+qj;cost=c1*qi+c2*qj;variable_profit=(a-b*Q)*Q-cost;n=2
        else:
            _,_,c,n,*_=require(d,*base,"marginal_cost","firm_count",*extras);nonnegative(c);positive(a-c)
            if n.denominator!=1 or not 2<=n<=10**4:return None
            qi=(a-c)/((n+1)*b);Q=n*qi;cost=c*Q;variable_profit=(a-b*Q-c)*Q
        price=a-b*Q; cs=(a-price)*Q/2
        vals={"market price":price,"equilibrium price":price,"price":price,"market output":Q,"total output":Q,"equilibrium quantity":Q,"total quantity":Q,"consumer surplus":cs,
              "total producer surplus":variable_profit,"producer surplus":variable_profit,"total welfare":cs+variable_profit,"total economic surplus":cs+variable_profit,
              "total profit":variable_profit-n*fixed}
        if qi is not None:
            if "marginal_cost" in d:
                vals["firm output"]=qi; vals["output per firm"]=qi;vals["quantity per firm"]=qi
                vals["profit per firm"]=(price-d["marginal_cost"])*qi-fixed
                vals["firm profit"]=vals["profit per firm"]
            elif qj is not None:
                for label,i,c in (("firm 1",qi,c1),("firm 2",qj,c2)):
                    vals[label+" output"]=i;vals[label+" profit"]=(price-c)*i-fixed
                if "stackelberg" in model:
                    vals["leader output"]=qi;vals["follower output"]=qj;vals["leader profit"]=(price-c1)*qi-fixed;vals["follower profit"]=(price-c2)*qj-fixed
        if "monopoly" in model:
            vals["monopoly output"]=Q;vals["monopoly price"]=price;vals["profit"]=variable_profit-fixed;vals["monopoly profit"]=vals["profit"]
            vals["deadweight loss"]=(a-c-b*Q)*((a-c)/b-Q)/2
            vals["lerner index"]=(price-c)/price
        if t not in vals or "profit" in t and "fixed_cost" not in d:return None
        v=vals[t]
        return result("industrial_linear_market","solve the model's profit first-order conditions; positive interior outputs, market clearing and requested welfare identity; fixed costs affect profit only",v,choices,"rate" if t=="lerner index" else "number",approximate=True,units=("units","dollars"))
    except (ValueError,KeyError,ZeroDivisionError,OverflowError,IndexError):return None
