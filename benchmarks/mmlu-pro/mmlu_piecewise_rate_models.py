# SPDX-License-Identifier: Apache-2.0
"""Marginal bracket charges for explicitly declared piecewise-rate schedules."""
from fractions import Fraction as F
import re
from mmlu_extended_model_support import *

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"(progressive tax|graduated commission|tiered charge) model:\s*lower bracket bounds\s*=\s*({V})\s*;\s*marginal rates\s*=\s*({V})\s*;\s*(taxable income|sales|billable amount)\s*=\s*\$?({NUM})\s*[.;]\s*{ASK}(total tax|total commission|total charge|effective tax rate|average charge rate|marginal tax rate on next dollar|marginal rate on next unit|income after tax)",q):
            mode=m[1];b,r=seq(m[2]),seq(m[3]);amount=number(m[5]);t=m[6]
            if m[4]!={"progressive tax":"taxable income","graduated commission":"sales","tiered charge":"billable amount"}[mode]:return None
            valid={"progressive tax":{"total tax","effective tax rate","marginal tax rate on next dollar","income after tax"},"graduated commission":{"total commission","marginal rate on next unit"},"tiered charge":{"total charge","average charge rate","marginal rate on next unit"}}
            if t not in valid[mode] or len(b)!=len(r) or b[0]!=0 or any(a>=z for a,z in zip(b,b[1:])) or min(r)<0 or (mode!="tiered charge" and max(r)>1) or amount<0:return None
            charge=F(0)
            for i,(l,rate) in enumerate(zip(b,r)):
                if amount>l:charge+=rate*(min(amount,b[i+1]) if i+1<len(b) else amount)-rate*l
            if t in ("effective tax rate","average charge rate"):
                if amount==0:return None
                v=charge/amount;kind="rate" if mode=="progressive tax" else "number"
            elif t.startswith("marginal"):
                v=r[max(i for i,z in enumerate(b) if z<=amount)];kind="rate" if mode!="tiered charge" else "number"
            elif t=="income after tax":v=amount-charge;kind="cash"
            else:v=charge;kind="cash"
            return result("piecewise_marginal_charge","apply each declared marginal rate only to the occupied width of that bracket",v,choices,kind,approximate=True)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
