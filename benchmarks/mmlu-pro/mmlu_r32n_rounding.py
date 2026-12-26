# SPDX-License-Identifier: Apache-2.0
"""Exact decimal rounding; ties require an explicit convention."""
import re
from decimal import Decimal,localcontext,ROUND_HALF_UP,ROUND_HALF_EVEN
from mmlu_model_support import clean
from mmlu_r31n_projection import _NUM
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"(?:round|express) ({_NUM}) to (\d{{1,2}}) (significant figures|significant digits|decimal places)(?: (?:using|with) (round half up|round half to even|ties to even))?",q)
    if not m:return None
    try:
        x=Decimal(m[1].replace(",",""))
        n=int(m[2]);mode=m[3]
        if not x.is_finite() or abs(x.adjusted())>100 or n>24 or (n==0 and mode!="decimal places"):return None
        exponent=-n if mode=="decimal places" else x.adjusted()-n+1
        unit=Decimal(1).scaleb(exponent)
        with localcontext() as ctx:
            ctx.prec=256
            rem=abs(x/unit)%1
            if rem==Decimal("0.5") and not m[4]:return None
            rounding=ROUND_HALF_EVEN if m[4] in ("round half to even","ties to even") else ROUND_HALF_UP
            v=x.quantize(unit,rounding=rounding)
        hits=[]
        for i,c in enumerate(choices):
            if not re.fullmatch(_NUM,c.strip()):continue
            try:
                if Decimal(c.replace(",",""))==v:hits.append(i)
            except ArithmeticError:continue
        if len(hits)==1:return hits[0],"r32_exact_decimal_rounding",f"{n} {mode}; explicit quantization {unit}",str(v)
    except (ValueError,ArithmeticError):return None
    return None
