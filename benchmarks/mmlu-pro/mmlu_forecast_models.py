# SPDX-License-Identifier: Apache-2.0
"""Time-series smoothing, forecasting accuracy and index construction."""
import re
from math import sqrt
from fractions import Fraction as F
from mmlu_model_support import clean,number,NUM,seq,SEQ,result

def infer(question,choices):
    q=clean(question).replace("%age","percentage")
    try:
        def emit(rule,trace,value,kind="number"):return result("forecast_"+rule,trace,value,choices,kind,approximate=True)
        m=re.fullmatch(rf"(?:simple moving average|moving-average) (?:forecast(?:ing)? )?model:\s*(?:actuals?|observations?|demand)\s*[:=]\s*({SEQ});\s*(?:window(?: length)?|periods?)\s*[:=]\s*(\d+)\s*[.;]\s*(?:find|forecast|calculate|what is)(?: the)? next(?: period)? forecast",q)
        if m:
            x=seq(m[1]);k=int(m[2])
            if not 1<=k<=len(x):return None
            return emit("moving_average","average only the k most recent observations",sum(x[-k:])/k)
        m=re.fullmatch(rf"(?:weighted moving average|weighted moving-average) (?:forecast(?:ing)? )?model:\s*(?:actuals?|observations?|demand)\s*[:=]\s*({SEQ});\s*weights (?:from oldest to newest|in observation order)\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|calculate|what is)(?: the)? next(?: period)? forecast",q)
        if m:
            x,w=seq(m[1]),seq(m[2])
            if len(x)!=len(w) or min(w)<0 or sum(w)!=1:return None
            return emit("weighted_average","pair chronological weights and observations; sum products",sum(a*b for a,b in zip(x,w)))
        m=re.fullmatch(rf"(?:simple|single) exponential smoothing(?: model)?:\s*(?:actuals?|observations?|demand)\s*[:=]\s*({SEQ});\s*(?:initial forecast|forecast for first observation)\s*[:=]\s*({NUM});\s*(?:alpha|smoothing constant)\s*[:=]\s*({NUM})\s*[.;]\s*(?:find|calculate|what is)(?: the)? next(?: period)? forecast",q)
        if m:
            x=seq(m[1]);f,a=number(m[2]),number(m[3])
            if not 0<=a<=1:return None
            for v in x:f=a*v+(1-a)*f
            return emit("single_smoothing","F_(t+1)=alpha*A_t+(1-alpha)*F_t, sequentially",f)
        m=re.fullmatch(rf"holt(?:'s)? additive linear trend(?: smoothing)? model:\s*(?:actuals?|observations?)\s*[:=]\s*({SEQ});\s*initial level\s*[:=]\s*({NUM});\s*initial trend\s*[:=]\s*({NUM});\s*alpha\s*[:=]\s*({NUM});\s*beta\s*[:=]\s*({NUM})\s*[.;]\s*(?:find|calculate|what is)(?: the)? forecast (\d+) periods? after last observation",q)
        if m:
            x=seq(m[1]);l,b,a,t=map(number,m.group(2,3,4,5));k=int(m[6])
            if not 0<=a<=1 or not 0<=t<=1 or not 1<=k<=10**4:return None
            for v in x:
                old=l;l=a*v+(1-a)*(old+b);b=t*(l-old)+(1-t)*b
            return emit("holt","update additive level and trend before h-step extrapolation",l+k*b)
        m=re.fullmatch(rf"forecast (?:evaluation|accuracy|errors)\s*:\s*actuals?\s*[:=]\s*({SEQ});\s*forecasts?\s*[:=]\s*({SEQ})\s*[.;]\s*(?:calculate|find|what is) (?:the )?(.+)",q)
        if m:
            a,f=seq(m[1]),seq(m[2]);t=m[3]
            if len(a)!=len(f):return None
            e=tuple(x-y for x,y in zip(a,f));n=len(e)
            mad=sum(map(abs,e))/n;mse=sum(x*x for x in e)/n
            kind="number"
            if t in ("mean absolute deviation","mean absolute error","mad","mae"):v=mad
            elif t in ("mean squared error","mse"):v=mse
            elif t in ("root mean squared error","rmse"):v=sqrt(mse)
            elif t in ("mean forecast error (actual minus forecast)","mean error (actual minus forecast)","bias (actual minus forecast)"):v=sum(e)/n
            elif t=="tracking signal (actual minus forecast)":v=sum(e)/mad
            elif t in ("mean absolute percentage error","mape"):
                if min(a)<=0:return None
                v=sum(abs(x-y)/x for x,y in zip(a,f))/n;kind="rate"
            else:return None
            return emit("forecast_errors","align actual and forecast periods; compute requested error aggregation",v,kind)
        m=re.fullmatch(rf"price index model:\s*base prices\s*[:=]\s*({SEQ});\s*current prices\s*[:=]\s*({SEQ});\s*base quantities\s*[:=]\s*({SEQ});\s*current quantities\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(laspeyres|paasche|fisher) price index(?: \(base 100\))?",q)
        if m:
            p0,p1,q0,q1=map(seq,m.group(1,2,3,4))
            if len({len(p0),len(p1),len(q0),len(q1)})!=1 or min(*p0,*p1)<=0 or min(*q0,*q1)<0:return None
            dot=lambda a,b:sum(x*y for x,y in zip(a,b))
            l=dot(p1,q0)/dot(p0,q0);p=dot(p1,q1)/dot(p0,q1)
            v=l if m[5]=="laspeyres" else p if m[5]=="paasche" else sqrt(l*p)
            return emit("price_index","hold base quantities (Laspeyres), current quantities (Paasche), or geometric mean (Fisher); base 100",100*v)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
