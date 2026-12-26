# SPDX-License-Identifier: Apache-2.0
"""Discrete-time finite signals: DFT, autocorrelation, difference equations and FIR response."""
from fractions import Fraction as F
from math import cos,sin,pi,hypot
import re
from mmlu_extended_model_support import *

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"discrete fourier transform\s*:\s*(?:input sequence|samples)\s*=\s*({V})\s*;\s*bin\s*=\s*(\d{{1,3}})\s*[.;]\s*{ASK}(real part|imaginary part|magnitude|power)",q):
            x=seq(m[1]);k=bounded_int(m[2],0,len(x)-1);n=len(x)
            a=sum(float(v)*cos(2*pi*k*j/n) for j,v in enumerate(x));b=-sum(float(v)*sin(2*pi*k*j/n) for j,v in enumerate(x))
            v={"real part":a,"imaginary part":b,"magnitude":hypot(a,b),"power":a*a+b*b}[m[3]]
            return result("signal_dft","unnormalized forward DFT sum x[n] exp(-j2pi kn/N)",v,choices,approximate=True)
        if m:=re.fullmatch(rf"finite signal\s*:\s*samples\s*=\s*({V})\s*[.;]\s*{ASK}(?:unnormalized )?(aperiodic autocorrelation at lag (\d{{1,3}})|energy|mean square value|root mean square value)",q):
            x=seq(m[1]);t=m[2]
            if m[3]:
                k=bounded_int(m[3],0,len(x)-1);v=sum(a*b for a,b in zip(x,x[k:]))
            elif t=="energy":v=sum(a*a for a in x)
            else:
                v=sum(a*a for a in x)/len(x)
                if t.startswith("root"):v=float(v)**.5
            return result("signal_finite_moment","sum products at lag over overlap, or specified squared-sample statistic",v,choices,approximate=t.startswith("root"))
        if m:=re.fullmatch(rf"(?:causal )?discrete-time difference equation\s*:\s*feedforward coefficients\s*=\s*({V})\s*;\s*feedback coefficients\s*=\s*({V})\s*;\s*input samples\s*=\s*({V})\s*;\s*zero initial state;\s*feedback is subtracted\s*[.;]\s*{ASK}(output samples|output sample at index (\d{{1,3}}))",q):
            b,a,x=seq(m[1]),seq(m[2]),seq(m[3]);y=[]
            if max(len(b),len(a))>30 or len(x)>100:return None
            for n in range(len(x)):
                v=sum(c*x[n-j] for j,c in enumerate(b) if n-j>=0)-sum(c*y[n-j-1] for j,c in enumerate(a) if n-j-1>=0)
                if abs(v)>10**18 or v.denominator>10**18:return None
                y.append(v)
            trace="y[n]=sum b[k]x[n-k] - sum a[k]y[n-k-1], prior samples zero"
            if m[5]:return result("signal_iir_recursion",trace,y[bounded_int(m[5],0,len(y)-1)],choices)
            return vector_result("signal_iir_recursion",trace,y,choices)
        if m:=re.fullmatch(rf"(?:causal )?fir filter\s*:\s*(?:impulse response|coefficients)\s*=\s*({V})\s*[.;]\s*{ASK}(dc gain|nyquist gain|dc magnitude|nyquist magnitude)",q):
            h=seq(m[1]);t=m[2];v=sum(h) if t.startswith("dc") else sum((-1)**i*x for i,x in enumerate(h))
            if t.endswith("magnitude"):v=abs(v)
            return result("signal_fir_frequency","complex exponential at zero is +1, at Nyquist alternates +/-1",v,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
