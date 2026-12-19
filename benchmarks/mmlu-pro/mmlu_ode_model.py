# SPDX-License-Identifier: Apache-2.0
"""Constant coefficient, homogeneous second order ODEs and separable logistic models.
No external modules: analytic trajectories and monotone bracketing.
"""
from __future__ import annotations
import math
import re
from dataclasses import dataclass
from fractions import Fraction as F
from mmlu_series import _expression,_jet,_clean,_agree

@dataclass(frozen=True)
class Oscillator:
    a: float
    b: float
    c: float
    initial: float
    velocity: float
    def roots(self):
        return -self.b/(2*self.a),(self.b*self.b-4*self.a*self.c)/(4*self.a*self.a)
    def solution(self,t):
        r,d=self.roots();y=self.initial;z=self.velocity-r*y
        if d<0:
            w=math.sqrt(-d);return math.exp(r*t)*(y*math.cos(w*t)+z/w*math.sin(w*t))
        if d==0:return math.exp(r*t)*(y+z*t)
        h=math.sqrt(d);A=(y+z/h)/2;B=(y-z/h)/2
        return A*math.exp((r+h)*t)+B*math.exp((r-h)*t)
    def oscillatory_extrema(self):
        r,d=self.roots()
        if not d<0:raise ValueError
        w=math.sqrt(-d);A=self.initial;B=(self.velocity-r*A)/w
        # y'=exp(rt)[C cos(wt)+D sin(wt)]
        C=r*A+w*B;D=r*B-w*A
        if C==D==0:raise ValueError
        phase=math.atan2(-C,D)%math.pi
        return w,phase
    def last_crossing(self,threshold):
        r,d=self.roots()
        if not (r<0 and d<0 and threshold>0):raise ValueError
        w,p=self.oscillatory_extrema()
        A=self.initial;B=(self.velocity-r*A)/w
        envelope=math.hypot(A,B)
        if envelope<threshold:return 0.
        if math.isclose(envelope,threshold,rel_tol=1e-12):raise ValueError
        bound=math.log(envelope/threshold)/(-r)
        if bound<=0 or bound*w>5000:raise ValueError
        # The absolute trajectory reaches a nonzero maximum only at an extremum or
        # at the initial boundary. The final excursion ends before the next zero.
        peaks=[0.]+[(p+n*math.pi)/w for n in range(int(bound*w/math.pi)+2) if 0<(p+n*math.pi)/w<=bound]
        if any(math.isclose(abs(self.solution(t)),threshold,rel_tol=1e-12) for t in peaks):raise ValueError
        valid=[t for t in peaks if abs(self.solution(t))>threshold]
        if not valid:return 0.
        low=max(valid); hi=min(bound+1e-9,low+math.pi/w)
        # the next zero may precede the endpoint; isolate the descending segment.
        z=(math.atan2(-A,B)%math.pi)/w
        nxt=z+(math.floor((low-z)*w/math.pi)+1)*math.pi/w
        if nxt<=low+1e-10:nxt+=math.pi/w
        hi=min(hi,nxt)
        return bisect(lambda t:abs(self.solution(t))-threshold,low,hi)
    def first_crossing(self,threshold):
        r,d=self.roots()
        if not(d<0 and r>0 and threshold>abs(self.initial)):raise ValueError
        w,p=self.oscillatory_extrema()
        low=0.
        for n in range(1_000):
            hi=(p+n*math.pi)/w
            if hi<=low+1e-10:continue
            if abs(self.solution(hi))>=threshold:
                # Bracket the crossing in the monotone portion of signed trajectory.
                return bisect(lambda t:abs(self.solution(t))-threshold,low,hi)
            low=hi
        raise ValueError

def bisect(fun,lo,hi):
    a,b=fun(lo),fun(hi)
    if a==0:return lo
    if b==0:return hi
    if not all(map(math.isfinite,(a,b))) or (a>0)==(b>0):raise ValueError
    for _ in range(80):
        m=(lo+hi)/2;v=fun(m)
        if v==0:return m
        if (v>0)==(a>0):lo=m;a=v
        else:hi=m
    return (lo+hi)/2

def norm(s):
    s=s.replace(r"^{\prime \prime}","''").replace(r"^{\prime}","'").replace(r'\quad',' ').replace(r'\leq','<=').replace(r'\geq','>=').replace(r'\gamma','g').replace(r'\beta','b').replace(r'\delta','delta').replace(r'\%','%')
    for _ in range(4):s=re.sub(r'\\frac\{([^{}]+)\}\{([^{}]+)\}',r'(\1/\2)',s)
    return _clean(s).replace('\\left','').replace('\\right','')
def value(s,env=None):
    if not s:return 1.
    if s in ('+','-'):return float(s+'1')
    
    # Replace explicitly bound scalar parameters before the bounded parser.
    for k,v in (env or {}).items():s=re.sub(r"(?<![a-z])"+re.escape(k)+r"(?![a-z])",f"({v})",s)
    return _jet(_expression(s),{})[0]
def oscillator(q):
    # Recognize an explicitly stated IVP with all coefficients and initial values.
    # Tokenize equation by differential variable atoms, not by arithmetic spacing.
    m=re.match(r"(?:consider|solve|given) (?:the )?(?:initial value )?(?:problem|equation)(?: \([^)]*\))?\s+(.+?)=0\s*,\s*([uy])\(0\)=([^, ]+)\s*,\s*\2'\(0\)=([+-]?(?:\d+(?:\.\d+)?|\.\d+)(?![\d.]))",q)
    if not m:return
    if re.search(r"\b(?:except|unless|piecewise|approximate|ignore|negative damping)\b",q):return
    s=m[1].replace(' ',''); var=m[2]
    x=re.fullmatch(r"(.*?)"+var+r"''(.*?)"+var+r"'(.*?)"+var,s)
    if not x or any(not z.startswith(('+','-')) for z in x.groups()[1:]):return
    env={}
    for k,n in re.findall(r'\b(?:for|with|let) ([a-z])=([+-]?\d+(?:\.\d+)?)(?![\d./])',q):
        if k in env and env[k]!=float(n):raise ValueError
        env[k]=float(n)
    vals=[value(t,env) for t in (*x.groups(),m[3],m[4])]
    if not vals[0] or any(not math.isfinite(x) or abs(x)>1e5 for x in vals):return
    return Oscillator(*vals),var,m.end()
def choose(c,x):
    hits=[]
    for i,o in enumerate(c):
        try:
            if _agree(norm(o),x):hits.append(i)
        except (ValueError,ArithmeticError,IndexError,KeyError,TypeError):pass
    return hits[0] if len(hits)==1 else None
def calculate(question):
    q=norm(question)
    if len(q)>1800:return
    if re.search(r'\b(?:problem|equation)\b',q) and "''" in q:
        parsed=oscillator(q)
        if parsed:
            model,var,end=parsed
            tail=q[end:].strip(' .,')
            tail=re.sub(r'^(?:for|with|let) [a-z]=[+-]?\d+(?:\.\d+)?[ ,.]+','',tail)
            tail=re.sub(r'^for t>0[ ,.]+','',tail)
            if m:=re.fullmatch(r"find the smallest ([a-z]) such that \|"+var+r"\(t\)\|\s*(?:<|<=)\s*(\d+(?:\.\d+)?) for (?:all )?t>\1",tail):
                if not re.search(r'\bT\b',question) or not re.search(r't\s*>\s*\$?T\b',question):return
                val=model.last_crossing(float(m[2]));return 'last_threshold_crossing',val,repr(model)
            if m:=re.fullmatch(r'find the first time at which \|'+var+r'\(t\)\|=(\d+(?:\.\d+)?)',tail):
                val=model.first_crossing(float(m[1]));return 'first_threshold_crossing',val,repr(model)
    # Separable logistic y'=t*y*(K-y)/(linear t or a constant).
    m=re.fullmatch(r"(?:consider|given) (?:the )?initial value problem y'=t\s*y\((\d+(?:\.\d+)?)-y\)/\s*(\(1\+t\)|\d+(?:\.\d+)?),\s*y\(0\)=y_0(?:>0)?[ .]+(?:suppose that|if|with) y_0=(\d+(?:\.\d+)?)[.,] find the time (?:t )?at which the solution first reaches the value (\d+(?:\.\d+)?)",q)
    if m:
        K,y0,Y=map(float,(m[1],m[3],m[4]))
        if 0<y0<Y<K:
            # log[y/(K-y)] increases by K * integral of coefficient.
            L=math.log((Y/(K-Y))/(y0/(K-y0)))/K
            if m[2]=='(1+t)':v=bisect(lambda t:t-math.log1p(t)-L,0,max(10.,3*L+10))
            else:
                denominator=float(m[2])
                if denominator<=0:raise ValueError
                v=math.sqrt(2*denominator*L)
            return 'separable_logistic',v,f'K={K}, initial={y0}, target={Y}; integrated coefficient={L}'
    if m:=re.fullmatch(r"(?:a certain vibrating system satisfies the equation|consider the equation) ([uy])''\+g\s*\1'\+\1=0[.,] find the value of the damping coefficient g for which the quasi period of the damped motion is (\d+(?:\.\d+)?)\s*% greater than the period of the corresponding undamped motion",q):
        ratio=1+float(m[2])/100
        return 'damped_period',2*math.sqrt(1-1/ratio**2),'positive damping; frequency sqrt(1-g^2/4)'
def extra(question):
    q=norm(question)
    if len(q)>1800:return
    # Positive unit impulse from rest. Derivative jump fixed by the leading coefficient.
    m=re.fullmatch(r"consider the initial value problem ([uy])''\+g \1'\+\1=k delta\(t-([0-9.]+)\), \1\(0\)=0, \1'\(0\)=0 (?:where k is the magnitude of an impulse at t=\2 and g is the damping coefficient(?: \(or resistance\))?\. )?let g=\((\d+/\d+)\)\. find the value of k for which the response has a peak value of (\d+(?:\.\d+)?)(?: ; call this value k_1)?",q)
    if m and float(m[2])>0:
        g=float(F(m[3]));target=float(m[4])
        if 0<g<2 and target>0:
            r=-g/2;w=math.sqrt(1-r*r);t=math.atan2(w,-r)/w
            peak=math.exp(r*t)*math.sin(w*t)/w
            # first positive maximum dominates every later extremum by exponential decay
            return 'impulse_peak_amplitude',target/peak,f'unit impulse jump in velocity; first maximum at lag {t}, peak={peak}'
    # Real-root saddle: vanishing coefficient of the growing mode is the boundary
    # between a trajectory turning upward and a strictly decreasing trajectory.
    m=re.fullmatch(r"(?:\d+\. )?consider the initial value problem (\d+) y''\+(\d+) y'-(\d+) y=0, y\(0\)=(\d+), y'\(0\)=-b, where b>0\. find the smallest value of b for which the solution has no minimum point",q)
    if m:
        a,b,c,y0=map(float,m.groups());disc=b*b+4*a*c
        if a>0 and c>0 and y0>0:
            rminus=(-b-math.sqrt(disc))/(2*a)
            return 'saddle_minimum_boundary',-rminus*y0,f'negative growing-mode coefficient eliminates positive turning point; boundary growing coefficient zero; r-={rminus}'
def infer(q,c):
    if not isinstance(q,str) or len(q)>1800 or re.search(r"\b(?:except|unless|piecewise|approximate|ignore|negative damping)\b",q,re.I):return
    try:
        r=extra(q) or calculate(q)
        if r:
            tag,v,trace=r; idx=choose(c,v)
            if idx is not None:return idx,'ode_model_'+tag,trace,str(v)
    except (ValueError,OverflowError,ArithmeticError,IndexError,KeyError,TypeError):return
