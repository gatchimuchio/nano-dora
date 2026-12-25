"""Exact staged discounts and tax on a closed, explicitly settled invoice."""
from fractions import Fraction
import re
from modules.evidence import Evidence

_MONEY=r"\$([0-9]{1,12}\.[0-9]{2})"
_HEADER="item | quantity | unit price | discount rate | net amount"

def _cents(s):return int(s.replace(".",""))
def _price(s):
    m=re.fullmatch(_MONEY,s)
    return _cents(m[1]) if m else None

def _ratio(s):
    m=re.fullmatch(r"([0-9]{1,3}(?:\.[0-9]{1,4})?)%",s)
    if not m:return None
    r=Fraction(m[1])/100
    return r if 0<=r<=1 else None

def recognizes(document):
    return any(" ".join(line.casefold().split())==_HEADER for line in document.splitlines())

def propose(q,choices,document):
    ask=re.fullmatch(r"what (?:is|was) the (gross subtotal|line discount total|net subtotal|invoice discount|taxable amount|sales tax|total)\?",q)
    if not ask:return None
    lines=[" ".join(x.casefold().split()) for x in document.splitlines() if x.strip()]
    if len(lines)<9 or lines[:2]!=["invoice",_HEADER] or lines.count("end items")!=1:return None
    end=lines.index("end items")
    if not 2<end<=502:return None
    rows={};gross=net=0
    for line in lines[2:end]:
        values=[x.strip() for x in line.split("|")]
        if len(values)!=5:return None
        item,count,unit,discount,extension=values
        if not item or item in rows or not re.fullmatch(r"[1-9][0-9]{0,5}",count):return None
        price,rate,ext=_price(unit),_ratio(discount),_price(extension)
        if price is None or rate is None or ext is None:return None
        original=int(count)*price;expected=original*(1-rate)
        if expected.denominator!=1 or expected!=ext:return None
        gross+=original;net+=ext;rows[item]=(original,rate,ext)
    fields={}
    for line in lines[end+1:]:
        key,sep,val=line.partition(": ")
        if not sep or key in fields:return None
        fields[key]=val
    required={"net subtotal","invoice discount rate","invoice discount","taxable amount","sales tax rate","sales tax","total"}
    allowed=required|{"gross subtotal","line discount total"}
    if not required<=fields.keys()<=allowed:return None
    discount,tax=_ratio(fields["invoice discount rate"]),_ratio(fields["sales tax rate"])
    if discount is None or tax is None:return None
    idiscount=net*discount; taxable=net-idiscount; taxes=taxable*tax; total=taxable+taxes
    calculated={"gross subtotal":gross,"line discount total":gross-net,"net subtotal":net,"invoice discount":idiscount,"taxable amount":taxable,"sales tax":taxes,"total":total}
    # No undocumented rounding convention: exact cents or no witness.
    if any(Fraction(v).denominator!=1 for v in calculated.values()):return None
    for key,val in fields.items():
        if key in calculated and _price(val)!=calculated[key]:return None
    values=[_price(" ".join(c.casefold().split())) for c in choices]
    if any(v is None for v in values):return None
    target=calculated[ask[1]]
    if values.count(target)!=1:return None
    return Evidence(values.index(target),"paperclip.staged_discount_tax",
                    tuple(f"{k}={v}" for k,v in calculated.items())+(f"items={len(rows)}",f"requested={ask[1]}"))
