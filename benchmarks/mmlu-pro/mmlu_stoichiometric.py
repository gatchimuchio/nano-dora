"""Exact conservation of elements for neutral, explicitly stated equations.
No reaction prediction or experimental procedure. Symbols retain case.
"""
from fractions import Fraction as F
from collections import Counter
from math import gcd,lcm
import re
# Conventional atomic weights for ordinary classroom calculations.
MASS=dict(zip("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce W Pt Au Hg Pb Bi".split(),
"1.008 4.0026 6.94 9.0122 10.81 12.011 14.007 15.999 18.998 20.180 22.990 24.305 26.982 28.085 30.974 32.06 35.45 39.948 39.0983 40.078 44.9559 47.867 50.9415 51.9961 54.938 55.845 58.933 58.6934 63.546 65.38 69.723 72.630 74.9216 78.971 79.904 83.798 85.4678 87.62 88.9058 91.224 92.9064 95.95 101.07 102.9055 106.42 107.8682 112.414 114.818 118.710 121.760 127.60 126.9045 131.293 132.9055 137.327 138.9055 140.116 183.84 195.084 196.9666 200.592 207.2 208.9804".split()))
MASS={k:F(v) for k,v in MASS.items()}
NAMES=dict(zip("hydrogen helium lithium beryllium boron carbon nitrogen oxygen fluorine neon sodium magnesium aluminum silicon phosphorus sulfur chlorine argon potassium calcium vanadium chromium manganese iron cobalt nickel copper zinc bromine silver iodine barium".split(),"H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca V Cr Mn Fe Co Ni Cu Zn Br Ag I Ba".split()))
NAMES['aluminium']='Al'
def clean(s):
 s=s.replace('−','-').replace('→','->').replace('—>','->').replace(r'\rightarrow','->').replace(r'\to','->').replace('$','')
 s=re.sub(r'\\(?:mathrm|text)\{([^{}]+)\}',r'\1',s)
 s=re.sub(r'_\{(\d+)\}',r'\1',s);s=re.sub(r'_(\d+)',r'\1',s)
 s=s.translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789'))
 return ' '.join(s.split())
def formula(s):
 s=re.sub(r'\((?:s|l|g|aq)\)$','',s.replace(' ',''));ts=re.findall(r'[A-Z][a-z]?|\d+|[()]',s)
 if ''.join(ts)!=s or not ts or len(ts)>60 or any(t.isdigit() and len(t)>3 for t in ts):raise ValueError('formula')
 stack=[Counter()];i=0
 while i<len(ts):
  t=ts[i];i+=1
  if t=='(':
   if len(stack)>5:raise ValueError
   stack.append(Counter());continue
  if t==')':
   if len(stack)<2 or not stack[-1]:raise ValueError
   f=stack.pop()
  elif t in MASS:f={t:1}
  else:raise ValueError
  n=1
  if i<len(ts) and ts[i].isdigit():n=int(ts[i]);i+=1
  if not 1<=n<=500:raise ValueError
  stack[-1].update({k:v*n for k,v in f.items()})
 if len(stack)!=1 or not stack[0]:raise ValueError
 return dict(stack[0])
def molar(s):return sum(MASS[k]*v for k,v in formula(s).items())
def balance(left,right):
 forms=[formula(x) for x in left+right]; n=len(forms);k=len(left)
 if not 2<=n<=10 or len({tuple(sorted(x.items())) for x in forms})!=n:raise ValueError
 rows=[[F(f.get(e,0)*(1 if j<k else -1)) for j,f in enumerate(forms)] for e in sorted(set().union(*forms))]
 piv=[];r=0
 for c in range(n):
  p=next((j for j in range(r,len(rows)) if rows[j][c]),None)
  if p is None:continue
  rows[r],rows[p]=rows[p],rows[r];v=rows[r][c];rows[r]=[x/v for x in rows[r]]
  for j in range(len(rows)):
   if j!=r:
    v=rows[j][c];rows[j]=[x-v*y for x,y in zip(rows[j],rows[r])]
  piv.append(c);r+=1
 if len(piv)!=n-1:raise ValueError('nonunique')
 free=next(i for i in range(n) if i not in piv);x=[F(0)]*n;x[free]=F(1)
 for r,c in enumerate(piv):x[c]=-rows[r][free]
 if min(x)<=0:raise ValueError('not positive')
 den=lcm(*(v.denominator for v in x));result=tuple(int(v*den) for v in x)
 if max(result)>1000:raise ValueError
 # Independent conservation check.
 for e in set().union(*forms):
  if sum(v*f.get(e,0) for v,f in zip(result[:k],forms[:k]))!=sum(v*f.get(e,0) for v,f in zip(result[k:],forms[k:])):raise ValueError
 return result
def composition(c, amounts, total=None):
 # All candidate formulae must represent exactly the observed elements; reduced ratio.
 hits=[]
 for i,o in enumerate(c):
  try:f=formula(o)
  except ValueError:continue
  if set(f)!=set(amounts) or gcd(*f.values())!=1:continue
  weight=sum(MASS[k]*v for k,v in f.items())
  if all(abs(float((MASS[k]*f[k]/weight)*100 - a))<=max(.15,abs(float(a))*.006) for k,a in amounts.items()):hits.append((i,f))
 if len(hits)==1:return hits[0]
def infer(q,c):
 if len(q)>1500 or any(len(x)>250 for x in c):return None
 q=clean(q);c=tuple(clean(x) for x in c)
 try:
  if re.search(r'\bempirical formula\b',q,re.I) and not re.search(r'\b(?:not|except|molecular formula|mixture)\b',q,re.I):
   pairs=re.findall(r'(\d+(?:\.\d+)?)\s*%\s*([A-Za-z]+)',q)
   amounts={NAMES[k.lower()]:F(v) for v,k in pairs if k.lower() in NAMES}
   if len(amounts)==len(pairs)>=2 and abs(sum(amounts.values())-100)<=F('0.2'):
    if r:=composition(c,amounts):return r[0],'stoichiometry_composition','elemental mass fractions and primitive integer ratio',str(sorted(r[1].items()))
   m=re.fullmatch(r'A sample of a compound known to consist of only ([a-z, ]+) is found to have a total mass of (\d+(?:\.\d+)?) g\. If the mass of the ([a-z]+) is (\d+(?:\.\d+)?) g and the mass of the ([a-z]+) is (\d+(?:\.\d+)?) g, what is the empirical formula of the compound\??',q,re.I)
   if m:
    all_e={NAMES[x] for x in re.findall(r'[a-z]+',m[1].lower()) if x!='and'}
    t,a,b=map(F,(m[2],m[4],m[6]));e1,e2=NAMES[m[3].lower()],NAMES[m[5].lower()]
    if len(all_e)==3 and {e1,e2}<=all_e and e1!=e2 and t>a+b:
     e3=next(iter(all_e-{e1,e2}));amounts={e1:100*a/t,e2:100*b/t,e3:100*(t-a-b)/t}
     if r:=composition(c,amounts):return r[0],'stoichiometry_composition','mass conservation and primitive integer ratio',str(sorted(r[1].items()))
  # Explicit abstract equation and coefficient vector only. No missing product or reaction prediction.
  m=re.fullmatch(r'(?:Balance|What are the (?:smallest integer )?coefficients of) (?:the (?:chemical )?equation[: ]+)?(.+?)\s*->\s*(.+?)[? .]*',q,re.I)
  if m:
   sides=[re.split(r'\s*\+\s*',m[j]) for j in (1,2)]
   k=balance(*sides);hits=[]
   for i,o in enumerate(c):
    if re.fullmatch(r'\d+(?:\s*[,;:]\s*\d+)+',o) and tuple(map(int,re.findall(r'\d+',o)))==k:hits.append(i)
   if len(hits)==1:return hits[0],'stoichiometry_balance','unique positive nullspace and independent conservation check',str(k)
 except (ValueError,KeyError,ArithmeticError,TypeError):return None
