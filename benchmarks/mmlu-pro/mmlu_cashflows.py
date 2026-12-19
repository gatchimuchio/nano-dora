"""Deterministic cash-flow algebra for closed hypothetical textbook problems.
No actual financial advice. Rates are annual nominal unless stated otherwise.
"""
import re
from math import isfinite
from fractions import Fraction as F
from decimal import Decimal,localcontext
N=r'(?:\d{1,12}(?:\.\d{1,8})?)'
M=rf'\$\s*({N})'
R=rf'({N})\s*(?:%|percent)'
FREQ={'annually':1,'yearly':1,'semiannually':2,'semi-annually':2,'quarterly':4,'monthly':12,'weekly':52}
def clean(s):
 s=s.casefold().replace('−','-').replace('’',"'")
 s=re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))','',s)
 return ' '.join(s.split()).rstrip('?. ')
def present(cashflows,r):
 if r<=-1:raise ValueError
 return sum(F(c)/(1+r)**t for t,c in cashflows)
def periodic_payment(principal,r,n):
 if r==0:return principal/n
 return principal*r/(1-(1+r)**(-n))
def annuity_value(payment,r,n):
 return payment*n if r==0 else payment*(1-(1+r)**(-n))/r
def pick(c,value,rule,trace,rate=False):
 hits=[]
 for i,o in enumerate(c):
  m=re.fullmatch(rf'(\$)?\s*({N})\s*(%)?',o)
  if not m or (rate and m[1]) or (not rate and m[3]):continue
  v=F(m[2])/(100 if m[3] else 1)
  step=F(1,10**len(m[2].partition('.')[2]))/(100 if m[3] else 1)
  if abs(v-value)<=step/2 and abs(v-value)<=max(F('0.002')*abs(value),F('0.00000001')):hits.append(i)
 if len(hits)==1:return hits[0],'cashflow_'+rule,trace,format(float(value),'.12g')
def infer(q,c):
 if len(q)>700 or any(len(x)>100 for x in c):return None
 q=clean(q);c=tuple(clean(x) for x in c)
 try:
  if m:=re.fullmatch(rf'calculate the interest rate(?: \(between 0 and 1\))? for an account that started with {M} and now has {M} and has been compounded (annually|yearly|semiannually|quarterly|monthly) for the past (\d+) years(?:\. answer with the numeric value)?',q):
   p,a=map(F,m.groups()[:2]);f=FREQ[m[3]];n=int(m[4])*f
   if p>0 and a>p and 0<n<=1200:
    with localcontext() as ctx:
     ctx.prec=45
     ratio=Decimal(a.numerator*p.denominator)/Decimal(a.denominator*p.numerator)
     v=F((ratio**(Decimal(1)/n)-1)*f)
    return pick(c,v,'compound_inverse','A=P(1+r/f)^(fy); isolate r',True)
  if m:=re.fullmatch(rf'.{{1,60}} bought .{{1,45}} in (\d{{4}}), and financed the loan for (\d+) years at an interest rate of {R}\. (?:his|her) monthly payment was {M}\. in (\d{{4}}), .{{1,55}} decides to pay off the loan\. find the balance of the loan (?:he|she) still owes',q):
   start,years,r,payment,end=m.groups();n=12*(int(start)+int(years)-int(end));r=F(r)/1200
   if 0<n<=1200 and F(payment)>0 and 0<r<1:return pick(c,annuity_value(F(payment),r,n),'remaining_balance','present value of remaining end-of-month payments')
  if m:=re.fullmatch(rf'.{{1,45}} issues a (\d+) year {M} bond that pays {M} every (six months|year|three months|month)\. if the current market interest rate is {R}, what is the fair market value of the bond',q):
   y,face,p,freq,r=m.groups();f={'six months':2,'year':1,'three months':4,'month':12}[freq];n=int(y)*f;r=F(r)/(100*f)
   if 0<n<=1200 and F(face)>0 and F(p)>0:return pick(c,annuity_value(F(p),r,n)+F(face)/(1+r)**n,'bond_value','discount coupon annuity and face value')
  if m:=re.fullmatch(rf'.{{1,45}} deposited {M} in (?:his|her) savings account at an interest rate of {R}, compounded (annually|semiannually|quarterly|monthly)\. if (?:he|she) leaves the money in the account for (\d+) years, how much will (?:he|she) have at the end of that period of time\? how much interest will (?:he|she) have earned',q):
   p,r=map(F,m.groups()[:2]);f=FREQ[m[3]];n=int(m[4])*f
   if 0<n<=1200:
    a=p*(1+r/(100*f))**n;hits=[]
    for i,o in enumerate(c):
     x=re.fullmatch(M+r' and '+M,o)
     if x and all(abs(F(t)-v)<=F('0.005') for t,v in zip(x.groups(),(a,a-p))):hits.append(i)
    if len(hits)==1:return hits[0],'cashflow_balance_interest','compound growth and principal subtraction',str((float(a),float(a-p)))
 except (ValueError,ArithmeticError,OverflowError):return None
