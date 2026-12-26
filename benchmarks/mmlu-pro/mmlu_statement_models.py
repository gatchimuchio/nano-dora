# SPDX-License-Identifier: Apache-2.0
"""Financial statements, operating leverage, reconciliation and cost variance."""
from mmlu_record_model import parse, require, nonnegative, positive, rates, output

def _cash(*a): return (a, "cash")
def _count(*a): return (a, "count")
def _rate(*a): return (a, "rate")
FIELDS = {
    "sales": _cash("revenue","net sales","sales revenue"),
    "cogs": _cash("cost of goods sold","cost of sales"),
    "expenses": _cash("operating expenses"),
    "interest": _cash("interest expense"),
    "tax": _cash("income tax","tax expense"),
    "net_income": _cash("net profit","profit after tax"),
    "preferred": _cash("preferred dividends","preferred stock dividends"),
    "shares": _count("weighted average common shares","weighted-average shares","weighted average shares outstanding"),
    "current_assets": _cash(),
    "inventory": _cash("inventories"),
    "prepaid": _cash("prepaid expenses"),
    "current_liabilities": _cash(),
    "assets": _cash("total assets"),
    "liabilities": _cash("total liabilities"),
    "equity": _cash("total equity","shareholders' equity","owners' equity"),
    "average_assets": _cash("average total assets"),
    "average_equity": _cash("average shareholders' equity"),
    "beginning_re": _cash("beginning retained earnings","opening retained earnings"),
    "dividend": _cash("dividends","dividends declared"),
    "beginning_cash": _cash("opening cash","cash at beginning"),
    "receipts": _cash("cash receipts","cash inflows"),
    "payments": _cash("cash payments","cash outflows"),
    "bank_balance": _cash("bank statement balance","balance per bank"),
    "deposits": _cash("deposits in transit"),
    "checks": _cash("outstanding checks","unpresented cheques"),
    "book_balance": _cash("balance per books"),
    "fees": _cash("bank charges","bank service charges"),
    "collections": _cash("bank collections","notes collected by bank"),
    "nsf": _cash("nsf checks","dishonored checks"),
    "fixed": _cash("fixed costs","total fixed costs"),
    "selling_price": _cash("selling price per unit","unit selling price","price per unit"),
    "variable_cost": _cash("variable cost per unit","unit variable cost"),
    "target_profit": _cash("desired profit","target operating income","target operating profit"),
    "quantity": _count("units sold","actual sales units","sales volume"),
    "actual_quantity": _count("actual input quantity","actual material quantity","actual hours"),
    "standard_quantity": _count("standard quantity allowed","standard material quantity","standard hours allowed"),
    "actual_price": _cash("actual price per unit","actual rate","actual wage rate","actual material price"),
    "standard_price": _cash("standard price per unit","standard rate","standard wage rate","standard material price"),
}

def infer(question, choices):
    try:
        p=parse(question,FIELDS)
        if p is None: return None
        d,t=p
        def get(*k): return require(d,*k)
        def emit(rule,v,trace,kind="cash",units=()): return output("statement",rule,trace,v,choices,kind,units)
        if t in ("gross profit","gross profit margin","gross margin ratio","gross profit percentage","operating income","operating profit","operating margin","operating profit margin","net income","net profit","net profit margin"):
            is_gross=t.startswith("gross")
            is_operating=t.startswith("operating")
            keys=["sales","cogs"] + ([] if is_gross else ["expenses"]) + ([] if is_gross or is_operating else ["interest","tax"])
            sales,*costs=get(*keys); nonnegative(sales,*costs)
            net=sales-sum(costs)
            if "margin" in t or "percentage" in t or "ratio" in t:
                positive(sales)
                return emit(t.replace(" ","_"),net/sales,"(sales-specified costs)/sales","rate")
            return emit(t.replace(" ","_"),net,"sales minus specified cost layers")
        if t in ("current ratio","working capital","quick ratio","acid-test ratio"):
            a,l,*rest=get("current_assets","current_liabilities",*(("inventory","prepaid") if t in ("quick ratio","acid-test ratio") else ()))
            nonnegative(a,l,*rest)
            if sum(rest)>a:return None
            if t=="working capital":return emit("working_capital",a-l,"current assets - current liabilities")
            positive(l)
            return emit("liquidity", (a-sum(rest))/l,"eligible liquid assets/current liabilities","number")
        if t in ("equity","total equity","liabilities","total liabilities","assets","total assets"):
            if t.endswith("equity"):
                a,l=get("assets","liabilities");nonnegative(a,l);v=a-l
            elif t.endswith("liabilities"):
                a,e=get("assets","equity");nonnegative(a);v=a-e;nonnegative(v)
            else:
                l,e=get("liabilities","equity");nonnegative(l);v=l+e;nonnegative(v)
            return emit("accounting_identity",v,"assets = liabilities + equity")
        if t in ("debt-to-equity ratio","debt to equity ratio","debt ratio","equity ratio"):
            a,b=get(*(("liabilities","equity") if "to" in t else (("liabilities","assets") if t=="debt ratio" else ("equity","assets"))))
            nonnegative(a);positive(b)
            return emit("capital_structure",a/b,"specified financing component / denominator","rate")
        if t in ("return on assets","roa","return on equity","roe"):
            n,a=get("net_income","average_assets" if t in ("return on assets","roa") else "average_equity");positive(a)
            return emit("return",n/a,"net income / average resource base","rate")
        if t in ("earnings per share","basic earnings per share","eps","basic eps"):
            n,p,s=get("net_income","preferred","shares");nonnegative(p);positive(s)
            return emit("eps",(n-p)/s,"(net income - preferred dividends) / weighted shares",units=("per share","dollars per share"))
        if t in ("ending retained earnings","closing retained earnings"):
            a,n,p=get("beginning_re","net_income","dividend");nonnegative(p)
            return emit("retained_earnings",a+n-p,"opening retained earnings + net income - dividends")
        if t in ("ending cash","closing cash","ending cash balance","closing cash balance"):
            a,r,p=get("beginning_cash","receipts","payments");nonnegative(r,p)
            return emit("cash_budget",a+r-p,"opening cash + receipts - payments")
        if t in ("adjusted bank balance","adjusted bank statement balance"):
            a,i,o=get("bank_balance","deposits","checks");nonnegative(i,o)
            return emit("bank_reconciliation",a+i-o,"bank balance + deposits in transit - outstanding checks")
        if t in ("adjusted book balance","corrected book balance"):
            a,c,f,n=get("book_balance","collections","fees","nsf");nonnegative(c,f,n)
            return emit("books_reconciliation",a+c-f-n,"book balance + bank collections - fees - NSF checks")
        if t in ("contribution margin per unit","contribution margin ratio"):
            p,v=get("selling_price","variable_cost");positive(p);nonnegative(v)
            if t.endswith("ratio"):return emit("contribution_ratio",(p-v)/p,"unit contribution/unit price","rate")
            return emit("unit_contribution",p-v,"unit price - unit variable cost",units=("per unit",))
        if t in ("break-even units","break even units","break-even sales revenue","break even sales revenue","target sales units","units required for target profit","margin of safety in units","margin of safety in dollars","margin of safety ratio","operating leverage","degree of operating leverage"):
            keys=["fixed","selling_price","variable_cost"]
            if t in ("target sales units","units required for target profit"):keys.append("target_profit")
            if t.startswith("margin of safety") or "leverage" in t:keys.append("quantity")
            f,p,v,*extra=get(*keys);nonnegative(f,p,v,*extra);positive(p-v)
            breakeven=f/(p-v)
            if "break" in t:
                if t.endswith("units") and breakeven.denominator!=1:return None
                return emit("break_even",breakeven if t.endswith("units") else breakeven*p,"fixed cost / unit contribution; price converts units to revenue","number" if t.endswith("units") else "cash",("units",) if t.endswith("units") else ())
            if "target" in t:
                units=(f+extra[0])/(p-v)
                if units.denominator!=1:return None
                return emit("target_profit",units,"(fixed+target)/unit contribution","number",("units",))
            q=extra[0]
            if "leverage" in t:
                positive(q*(p-v)-f)
                return emit("operating_leverage",q*(p-v)/(q*(p-v)-f),"total contribution margin / operating income","number")
            if t.endswith("ratio"):
                positive(q)
                return emit("safety_ratio",(q-breakeven)/q,"(actual units - break-even units)/actual units","rate")
            return emit("safety",q-breakeven if t.endswith("units") else (q-breakeven)*p,"actual minus break-even sales","number" if t.endswith("units") else "cash",("units",))
        if t in ("materials price variance","material price variance","labor rate variance","materials quantity variance","material quantity variance","labor efficiency variance"):
            if "price" in t or "rate" in t:
                q,a,s=get("actual_quantity","actual_price","standard_price");nonnegative(q,a,s);v=q*(a-s)
            else:
                a,s,p=get("actual_quantity","standard_quantity","standard_price");nonnegative(a,s,p);v=(a-s)*p
            # Sign convention is not silently imposed: candidates must spell out favorable/unfavorable.
            label="unfavorable" if v>0 else "favorable" if v<0 else "zero"
            if v==0:return emit("cost_variance",v,"actual minus standard cost")
            import re
            from mmlu_model_support import clean, number, NUM
            found=[]
            for i,c in enumerate(choices):
                m=re.fullmatch(rf"\$?\s*({NUM})\s*(?:dollars?\s+)?({label})",clean(c))
                if m and number(m[1])==abs(v):found.append(i)
            return (found[0],"statement_cost_variance","actual minus standard flexible-budget cost",str(v)) if len(found)==1 else None
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None
