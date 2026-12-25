# SPDX-License-Identifier: Apache-2.0
"""Reusable process/communication engineering models with exact units.

Queueing uses the steady-state M/M/c birth-death distribution. Finite
convolution uses zero extension. Digital sampling calculations require the
stated bit-count and timing convention. The full model precedes choices.
"""
from fractions import Fraction as F
from math import factorial
import re

N=r"(?:\d{1,12}(?:\.\d{1,12})?|\.\d{1,12})(?:/\d{1,12})?"
S=rf"[+-]?{N}"
V=rf"\[\s*{S}(?:\s*,\s*{S}){{0,31}}\s*\]"
ASK=r"(?:calculate|compute|find|determine|what is|what are|how many) (?:the )?"
FREQ={"hz":F(1),"khz":F(10**3),"mhz":F(10**6),"ghz":F(10**9)}
TIMES={"s":F(1),"sec":F(1),"second":F(1),"seconds":F(1),"ms":F(1,1000),
       "us":F(1,10**6),"ns":F(1,10**9),"min":F(60),"minute":F(60),"minutes":F(60),
       "h":F(3600),"hr":F(3600),"hour":F(3600),"hours":F(3600)}
BITRATES={"bps":F(1),"bit/s":F(1),"bits/s":F(1),"kbps":F(1000),"kbit/s":F(1000),
          "mbps":F(10**6),"mbit/s":F(10**6),"gbps":F(10**9),"gbit/s":F(10**9)}
METRIC={
    "utilization":"rho","server utilization":"rho","traffic intensity":"rho",
    "probability of an empty system":"p0","probability that the system is empty":"p0",
    "probability an arrival must wait":"wait","probability of waiting":"wait",
    "mean number in queue":"lq","average number in queue":"lq","mean queue length":"lq",
    "mean number in system":"l","average number in system":"l","mean system size":"l",
    "mean time in queue":"wq","mean waiting time in queue":"wq","average waiting time in queue":"wq",
    "mean time in system":"w","mean response time":"w","average time in system":"w",
}
_QL=r"(?:customers?|jobs?|arrivals?|requests?|tasks?|packets?)?"
_RUNIT=r"(?:s|sec|seconds?|min|minutes?|h|hr|hours?)"


def _unsafe_unit_case(s):
    # Distinguish metric milli vs mega, and byte vs bit rates.
    return re.search(r"(?<!\w)(?:mHz|MV|[kKmMgG]?B(?:ps|/s)|[MGT]s)(?!\w)",s) is not None


def norm(q):
    return " ".join(q.lower().replace("−","-").replace("µ","u").replace("μ","u").split()).rstrip("?. ")


def queue_metrics(arrival,service,servers):
    """Rate units must already agree; service is per server.

    Returns dimensionless occupancy/probabilities and wait durations in the
    reciprocal unit of the rates. Independent model invariants are checked.
    """
    a,m=map(F,(arrival,service)); c=servers
    if type(c) is not int or not 1<=c<=32 or a<0 or m<=0 or a>=c*m:raise ValueError("unstable or invalid queue")
    load=a/m
    rho=load/c
    tail=load**c/factorial(c)/(1-rho)
    p0=1/(sum((load**k/factorial(k) for k in range(c)),F(0))+tail)
    p_wait=tail*p0
    lq=p_wait*rho/(1-rho)
    wq=p_wait/(c*m-a)
    w=wq+1/m
    l=lq+load
    if any(not 0<=z<=1 for z in (rho,p0,p_wait)) or l!=a*w or lq!=a*wq:raise ValueError("queue invariant")
    return {"rho":rho,"p0":p0,"wait":p_wait,"lq":lq,"l":l,"w":w,"wq":wq}


def convolution(values,kernel):
    if not 1<=len(values)<=32 or not 1<=len(kernel)<=32:raise ValueError("bounded sequence")
    out=[F(0)]*(len(values)+len(kernel)-1)
    for i,x in enumerate(values):
        for j,h in enumerate(kernel):
            out[i+j]+=x*h
    # Independent total and boundary consistency for a zero-extended sequence.
    if sum(out)!=sum(values)*sum(kernel) or out[0]!=values[0]*kernel[0] or out[-1]!=values[-1]*kernel[-1]:
        raise ValueError("convolution invariant")
    return tuple(out)


def alias_frequency(signal,sampling):
    if signal<0 or sampling<=0:raise ValueError("frequency")
    remainder=signal%sampling
    return min(remainder,sampling-remainder)


def sampling_rate(freq,bits,channels):
    if freq<=0 or type(bits) is not int or not 1<=bits<=128 or type(channels) is not int or not 1<=channels<=256:raise ValueError("sampling parameters")
    return freq*bits*channels


def vector(raw):
    if not re.fullmatch(V,raw):raise ValueError("sequence")
    return tuple(F(x.strip()) for x in raw[1:-1].split(","))


def _rate(raw,unit):
    return F(raw)/TIMES[unit]


def _freq(raw,unit):
    return F(raw)*FREQ[unit]


def task(question):
    q=norm(question)
    # Explicit per-server service rate for parallel identical servers.
    keys="|".join(re.escape(k) for k in sorted(METRIC,key=len,reverse=True))
    if m:=re.fullmatch(rf"(?:an? |the )?m/m/(\d{{1,2}}) (?:queue|system)(?: has| with) (?:an? )?arrival rate (?:of |lambda\s*=\s*|λ\s*=\s*)?({N})\s*{_QL}\s*(?:/|per )\s*({_RUNIT})(?:, and|,| and) (?:an? )?service rate (?:per server )?(?:of |mu\s*=\s*|μ\s*=\s*)?({N})\s*{_QL}\s*(?:/|per )\s*({_RUNIT})(?: per server)?[.;]\s*{ASK}({keys})(?: in ({_RUNIT}))?",q):
        # In M/M/c notation μ is the service rate of one server.
        # Rate is explicitly a frequency, not a service duration.
        c=int(m[1]); a=_rate(m[2],m[3]); mu=_rate(m[4],m[5])
        key=METRIC[m[6]]; value=queue_metrics(a,mu,c)[key]
        if key in {"w","wq"}:
            unit=m[7] or (m[3] if m[3]==m[5] else None)
            if unit is None:return None
            value/=TIMES[unit]; kind="time:"+unit
        elif key in {"rho","p0","wait"}:
            if m[7]:return None
            kind="probability"
        else:
            if m[7]:return None
            kind="count"
        return "queue_"+key,f"M/M/{c}: lambda={a}/s, mu={mu}/s per server; steady-state birth-death probabilities; Little's law check",value,kind
    # Little's law does not assume a particular arrival distribution, but
    # the quantity must explicitly refer to a stable system and total time.
    if m:=re.fullmatch(rf"(?:a |the )?(?:stable|steady[- ]state) (?:system|process|queue) has (?:an? )?average arrival rate (?:of |lambda\s*=\s*)?({N})\s*{_QL}\s*(?:/|per )\s*({_RUNIT}) (?:and|, and) (?:an? )?(?:mean|average) (?:time in (?:the )?system|sojourn time) (?:of )?({N})\s*({_RUNIT})[.;]\s*{ASK}(?:mean|average) number (?:of \w+ )?in (?:the )?system",q):
        value=_rate(m[1],m[2])*F(m[3])*TIMES[m[4]]
        return "little",f"L=lambda*W; lambda={m[1]}/{m[2]}; W={m[3]} {m[4]}",value,"count"
    if m:=re.fullmatch(rf"{ASK}(?:the )?(?:linear|discrete[- ]time linear) convolution of (?:the (?:sequences|signals) )?(?:x(?:\[n\])?\s*=\s*)?({V}) and (?:h(?:\[n\])?\s*=\s*)?({V})",q):
        a,b=vector(m[1]),vector(m[2])
        return "linear_convolution",f"zero-extended finite sequences {a} * {b}",convolution(a,b),"vector"
    if m:=re.fullmatch(rf"(?:a |the )?(?:real )?(?:sinusoid|sinusoidal signal|sine wave) (?:with|of|has) (?:a )?frequency (?:of )?({N})\s*(hz|khz|mhz|ghz) (?:is )?sampled at (?:a )?(?:sampling (?:rate|frequency) (?:of )?)?({N})\s*(hz|khz|mhz|ghz)[.;]\s*{ASK}(?:baseband |folded )?alias frequency(?: in (hz|khz|mhz|ghz))?",q):
        f,fs=_freq(m[1],m[2]),_freq(m[3],m[4]); dst=m[5] or m[2]
        return "alias_fold",f"real-tone folding: r={f} mod {fs}; min(r,fs-r)",alias_frequency(f,fs)/FREQ[dst],"freq:"+dst
    # Nyquist's baseband condition explicitly says bandlimited to the highest
    # frequency, rather than using an unspecified passband bandwidth.
    if m:=re.fullmatch(rf"(?:a |the )?(?:real )?(?:baseband |lowpass )?signal (?:is bandlimited to|has (?:a )?(?:maximum|highest) frequency (?:of )?)\s*({N})\s*(hz|khz|mhz|ghz)[.;]\s*{ASK}(?:theoretical )?(?:minimum (?:nyquist )?sampling (?:rate|frequency)|nyquist rate)(?: in (hz|khz|mhz|ghz))?",q):
        f=_freq(m[1],m[2]); dst=m[3] or m[2]
        if f<=0:return None
        return "baseband_sampling",f"Nyquist theoretical minimum fs=2*fmax; fmax={f}Hz",2*f/FREQ[dst],"freq:"+dst
    # Multichannel PCM raw payload, excluding framing/coding overhead.
    if m:=re.fullmatch(rf"(?:a |the )?(?:pcm|digital audio|sampled data) (?:system|stream|signal)(?: uses| has| with) (\d{{1,3}}) channels?, (?:a )?(?:sample|sampling) (?:rate|frequency) (?:of )?({N})\s*(hz|khz|mhz) per channel, (?:and )?(\d{{1,3}}) bits per sample(?: per channel)?[.;]\s*(?:ignoring (?:any )?overhead, )?{ASK}(?:raw |payload )?bit rate(?: in (bps|kbps|mbps|gbps))?",q):
        if not any(word in q for word in ("ignoring ", "raw bit rate", "payload bit rate")):return None
        rate=sampling_rate(_freq(m[2],m[3]),int(m[4]),int(m[1]))
        dst=m[5] or "bps"
        return "pcm_rate",f"raw PCM payload = {m[1]} channels × {m[2]}{m[3]}/channel × {m[4]}bits/sample",rate/BITRATES[dst],"bitrate:"+dst
    # Distinguish total code space from step spacing. A finite converter has
    # 2^n codes. Range/levels step is allowed only with stated bin convention.
    if m:=re.fullmatch(rf"(?:an? |the )?(\d{{1,3}})[- ]bit (?:ideal )?(?:adc|quantizer|a/d converter|analog[- ]to[- ]digital converter)[.;]\s*{ASK}(?:number of (?:possible )?(?:quantization levels|distinct codes|output codes)|quantization levels)",q):
        n=int(m[1])
        if not 1<=n<=64:return None
        return "quantizer_codes",f"{n}-bit binary code space = 2^{n}",F(2**n),"count"
    if m:=re.fullmatch(rf"(?:an? |the )?(\d{{1,3}})[- ]bit (?:ideal )?(?:adc|quantizer|a/d converter) divides (?:the )?input range from ({S})\s*v to ({S})\s*v into equal[- ]width (?:quantization )?bins[.;]\s*{ASK}(?:bin width|quantization step size|resolution)(?: in (v|mv|uv))?",q):
        n=int(m[1]); a,b=F(m[2]),F(m[3]); dst=m[4] or "v"; units={"v":F(1),"mv":F(1,1000),"uv":F(1,10**6)}
        if not 1<=n<=64 or a>=b:return None
        return "quantizer_bin",f"equal bins: width=({b}-{a})/2^{n} V",(b-a)/2**n/units[dst],"volt:"+dst


def _match(value,kind,choices):
    hits=[]
    for i,choice in enumerate(choices):
        s=norm(choice)
        if kind=="vector":
            n=vector(s)
        else:
            m=re.fullmatch(rf"({S})\s*([a-z/%]+(?:\s+[a-z]+)?)?",s)
            if not m:return None
            n,u=F(m[1]),m[2]
            if kind=="probability":
                if u=="%":n/=100
                elif u is not None:return None
            elif kind=="count":
                if u not in (None,"level","levels","code","codes","customer","customers","job","jobs","requests","tasks","packets","items"):return None
            else:
                k,dst=kind.split(":")
                units={"time":TIMES,"freq":FREQ,"bitrate":BITRATES,"volt":{"v":F(1),"mv":F(1,1000),"uv":F(1,10**6)}}[k]
                if u is not None:
                    if u not in units:return None
                    n=n*units[u]/units[dst]
        if n==value:hits.append(i)
    return hits[0] if len(hits)==1 else None


def infer(question,choices):
    if not isinstance(question,str) or len(question)>2000 or not 2<=len(choices)<=26:return None
    if any(not isinstance(s,str) or _unsafe_unit_case(s) for s in (question,*choices)):return None
    try:
        t=task(question)
        if t:
            rule,trace,value,kind=t
            i=_match(value,kind,choices)
            if i is not None:return i,"process_"+rule,trace,str(value)
    except (ValueError,TypeError,ArithmeticError,OverflowError,KeyError,IndexError):return None
