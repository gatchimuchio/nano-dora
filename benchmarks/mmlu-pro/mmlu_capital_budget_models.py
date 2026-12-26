# SPDX-License-Identifier: Apache-2.0
"""Capital budgeting for explicitly timed cash flows, depreciation and tax adjustments."""
from fractions import Fraction as F
import re
from mmlu_extended_model_support import *
from mmlu_record_model import parse,require,positive,nonnegative,rates,output

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"capital project\s*:\s*cash flows from time zero through final year\s*=\s*({V})\s*;\s*annual discount rate\s*=\s*({NUM})\s*(%)?\s*[.;]\s*{ASK}(profitability index|discounted payback period with uniform within-year recovery|equivalent annual annuity|net present value)",q):
            cash=seq(m[1]);r=number(m[2])/(100 if m[3] else 1);t=m[4]
            if not 2<=len(cash)<=100 or not -1<r<=10 or cash[0]>=0:return None
            dp=tuple(x/(1+r)**i for i,x in enumerate(cash));npv=sum(dp);years=len(cash)-1
            if t=="net present value":v=npv
            elif t=="profitability index":
                if min(cash[1:])<0:return None
                v=sum(dp[1:])/-dp[0]
            elif t=="equivalent annual annuity":
                factor=sum((1/(1+r)**i for i in range(1,len(cash))),F(0))
                v=npv/factor
            else:
                if min(cash[1:])<0:return None
                bal=dp[0]
                for i,x in enumerate(dp[1:],1):
                    if bal+x>=0 and x>0:v=i-1-bal/x;break
                    bal+=x
                else:return None
            kind="cash" if t in ("net present value","equivalent annual annuity") else "number"
            return result("capital_budget_discounted","discount cash flows by explicit year, then evaluate the requested project functional",v,choices,kind,approximate=True)
        f={
             "original_cost":(("asset cost","acquisition cost"),"cash"),
             "salvage_value":(("residual value","estimated salvage value"),"cash"),
             "life":(("useful life","service life"),"count"),
             "year":(("asset year","year number"),"count"),
             "total_units":(("estimated lifetime units",),"count"),
             "units":(("units produced this year",),"count"),
             "book_value":(("asset book value","tax basis"),"cash"),
             "sale_price":(("asset sale price","selling price"),"cash"),
             "tax_rate":(("income tax rate",),"rate"),
             "revenue":(("incremental revenue",),"cash"),
             "cash_costs":(("cash operating costs","operating cash costs"),"cash"),
             "depreciation":(("depreciation expense",),"cash"),
        }
        parsed=parse(question,f)
        if parsed:
            d,t=parsed;g=lambda *x:require(d,*x)
            if t in ("sum-of-the-years-digits depreciation expense","double declining balance depreciation expense","double declining balance ending book value"):
                c,s,n,k=g("original_cost","salvage_value","life","year");nonnegative(c,s)
                if c<s or not 1<=k<=n<=100 or n.denominator!=1 or k.denominator!=1:return None
                if t.startswith("sum"):
                    v=(c-s)*(n-k+1)/(n*(n+1)/2)
                else:
                    book=c
                    if n<2:return None
                    for j in range(int(k)):
                        dep=min(book-s,book*2/n);book-=dep
                    if k==n and book!=s:return None
                    v=dep if t.endswith("expense") else book
                return output("capital_budget","depreciation","apply requested depreciation convention, respecting stated salvage floor",v,choices,"cash")
            if t=="units-of-production depreciation expense":
                c,s,n,k=g("original_cost","salvage_value","total_units","units");nonnegative(c,s,k);positive(n)
                if c<s or k>n:return None
                return output("capital_budget","unit_depreciation","depreciable basis times current share of lifetime production",(c-s)*k/n,choices,"cash")
            if t=="after-tax sale proceeds":
                b,p,r=g("book_value","sale_price","tax_rate");nonnegative(b,p);rates(r)
                if p<b:return None
                return output("capital_budget","asset_sale","sale price less tax on gain relative to basis",p-(p-b)*r,choices,"cash")
            if t=="incremental operating cash flow":
                r,c,d,tax=g("revenue","cash_costs","depreciation","tax_rate");nonnegative(r,c,d);rates(tax)
                if r-c-d<0:return None # treatment of loss tax shield unspecified
                return output("capital_budget","cash_flow","after-tax EBIT plus noncash depreciation",(r-c-d)*(1-tax)+d,choices,"cash")
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,IndexError):return None
