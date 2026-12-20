# SPDX-License-Identifier: Apache-2.0
"""Typed continuous-distribution observations and bounded task lowering.

No benchmark identifiers, answers or retrieval data enter the model. A complete
task must establish the random variable, distribution and requested functional
before any candidate comparison. Unmatched precision is not a nearest-choice
problem.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import atan, cos, erfc, exp, inf, isfinite, lgamma, log, pi, sin, sqrt
import re

NUM = r"[+-]?(?:\d{1,10}(?:\.\d{1,10})?|\.\d{1,10})"


@dataclass(frozen=True)
class Interval:
    lower: float = -inf
    upper: float = inf

    def intersect(self, other):
        return Interval(max(self.lower, other.lower), min(self.upper, other.upper))


@dataclass(frozen=True)
class Gaussian:
    mean: float
    variance: float

    def __post_init__(self):
        if not isfinite(self.mean) or not isfinite(self.variance) or self.variance <= 0:
            raise ValueError("invalid Gaussian parameters")

    def average(self, count):
        if not 1 <= count <= 10**9:
            raise ValueError("invalid sample count")
        return Gaussian(self.mean, self.variance/count)

    def probability(self, event):
        if event.lower >= event.upper:
            return 0.0
        scale = sqrt(self.variance)
        lo, hi = (event.lower-self.mean)/scale, (event.upper-self.mean)/scale
        # Avoid subtraction of near-unit CDFs in the upper tail.
        if hi <= 0:
            return (erfc(-hi/sqrt(2))-erfc(-lo/sqrt(2)))/2
        return (erfc(lo/sqrt(2))-erfc(hi/sqrt(2)))/2

    def conditional(self, event, given):
        denominator = self.probability(given)
        if denominator <= 1e-100:
            raise ValueError("undefined or underflowing conditioning mass")
        return self.probability(event.intersect(given))/denominator


@dataclass(frozen=True)
class ChiSquare:
    degrees: int

    def __post_init__(self):
        if type(self.degrees) is not int or not 1 <= self.degrees <= 256:
            raise ValueError("unsupported degrees of freedom")

    def survival(self, x):
        if x <= 0:
            return 1.0
        if x == inf:
            return 0.0
        y = x/2
        # Q(a+1,y) = Q(a,y)+y**a*exp(-y)/Gamma(a+1).
        a = .5 if self.degrees % 2 else 1.0
        total = erfc(sqrt(y)) if a == .5 else exp(-y)
        while a < self.degrees/2:
            total += exp(a*log(y)-y-lgamma(a+1))
            a += 1
        return min(1.0, total)

    def probability(self, event):
        if event.lower >= event.upper:
            return 0.0
        return self.survival(event.lower)-self.survival(event.upper)


def student_two_sided(t, degrees):
    """Exact transformed t-density integral for integer degrees of freedom.

    t = sqrt(df)*tan(theta) leaves a density proportional to
    cos(theta)**(df-1). Integral recurrence on [theta, pi/2] yields a tail.
    """
    if not isfinite(t) or type(degrees) is not int or not 1 <= degrees <= 512:
        raise ValueError("unsupported Student t distribution")
    theta = atan(abs(t)/sqrt(degrees))
    # I_m(theta) = ((m-1) I_{m-2}(theta) -
    # sin(theta) cos(theta)**(m-1))/m.
    def integral(angle):
        m = degrees-1
        start = m % 2
        result = pi/2-angle if start == 0 else 1-sin(angle)
        for k in range(start+2,m+1,2):
            result = ((k-1)*result-sin(angle)*cos(angle)**(k-1))/k
        return result
    p = integral(theta)/integral(0)
    # Do not adopt underresolved tail mass.
    if not 0 <= p <= 1:
        raise ValueError("numerical Student t tail outside unit interval")
    return p


def exponential_order_means(count, mean):
    """Expected order statistics of iid exponential lifetimes.

    By memorylessness the independent successive spacings have means
    mean/count, mean/(count-1), ..., mean.
    """
    if type(count) is not int or not 1<=count<=256 or mean<=0:
        raise ValueError("unsupported exponential sample")
    mean=Fraction(mean)
    totals=[]
    total=Fraction(0)
    for remaining in range(count,0,-1):
        total += mean/remaining
        totals.append(total)
    return tuple(totals)


def weighted_symmetric_limit(power, factor, amplitude):
    """Limit variance of c*n**(-p-1/2) sum k**p X_k for iid symmetric ±a.

    Integral of t**(2p) on [0,1] is 1/(2p+1). The maximum squared
    coefficient is O(1/n), so the bounded independent terms satisfy Lindeberg.
    """
    if type(power) is not int or not 0 <= power <= 32 or factor <= 0 or amplitude <= 0:
        raise ValueError("unsupported weighted sum")
    return Fraction(0), Fraction(factor)*Fraction(amplitude)**2/(2*power+1)


def _clean(q):
    q = q.lower().replace("−", "-").replace("$", "").replace(r"\leq", "<=").replace(r"\geq", ">=")
    q = q.replace(r"\bar{x}", "xbar").replace(r"\left", "").replace(r"\right", "")
    q = " ".join(q.split())
    # Numeric book section labels never contribute to calculation.
    return re.sub(r"^\d+\.\d+-\d+\. ", "", q).rstrip(" .?")


def _event(text, variable):
    v = re.escape(variable)
    if m := re.fullmatch(rf"({NUM})\s*<=?\s*{v}\s*<=?\s*({NUM})", text):
        a,b = map(float,m.groups())
        if a >= b:
            raise ValueError("inverted interval")
        return Interval(a,b)
    if m := re.fullmatch(rf"{v}\s*(<=?|>=?)\s*({NUM})",text):
        x=float(m[2])
        return Interval(x,inf) if m[1][0]==">" else Interval(-inf,x)
    if m := re.fullmatch(rf"({NUM})\s*(<=?|>=?)\s*{v}",text):
        x=float(m[1])
        return Interval(x,inf) if m[2][0]=="<" else Interval(-inf,x)
    raise ValueError("unbound event")


def _scalar(value, choices, *, probability=False):
    if not isfinite(value) or (probability and not 0 < value < 1):
        return None
    hits=[]
    for i,c in enumerate(choices):
        if not re.fullmatch(NUM,c):
            return None
        places=len(c.partition(".")[2])
        if probability and places<2:
            return None
        if abs(value-float(c))*10**places < .5-1e-8:
            hits.append(i)
    return hits[0] if len(hits)==1 else None


def _probability(question):
    # An explicitly named Gaussian plus a symbolic event (optional condition).
    if m := re.fullmatch(
            rf"(?:if |let )?([a-z]) (?:has a normal distribution|is normally distributed)(?:,)? with "
            rf"mean (?:of )?({NUM}) and standard deviation (?:of )?({NUM})[.,] "
            r"(?:find|compute|calculate) p\((.+)\)", question):
        var,mu,sd,events=m.groups()
        if float(sd)<=0:
            return None
        d=Gaussian(float(mu),float(sd)**2)
        pieces=events.split("|")
        if len(pieces) not in (1,2):
            return None
        e=_event(pieces[0].strip(),var)
        if len(pieces)==2:
            g=_event(pieces[1].strip(),var)
            return "conditional", f"{d}: P({e} intersect {g})/P({g})",d.conditional(e,g)
        return "interval", f"{d}: P({e})",d.probability(e)
    # Sum of squares, only when every independent standard-normal sample
    # member occurs once; verify first, last and dimension of abbreviated sum.
    if m := re.fullmatch(
            r"let ([a-z])_1, \1_2, \\ldots, \1_(?:\{(\d+)\}|(\d+)) be a random sample "
            r"from the standard normal distribution n\(0,\s*1\)\. "
            r"let ([a-z])\s*=\s*\1_1\^2\s*\+\s*\1_2\^2\s*\+\s*\\cdots\s*\+\s*"
            r"\1_(?:\{(\d+)\}|(\d+))\^2\. (?:find|compute|calculate) p\((.+)\)",question):
        n=int(m[2] or m[3])
        if n<3 or n!=int(m[5] or m[6]) or m[1]==m[4]:
            return None
        event=_event(m[7],m[4])
        d=ChiSquare(n)
        return "chi_square", f"sum of {n} iid N(0,1) squares; {d}; P({event})", d.probability(event)
    # Explicit chi-square distribution, with no implicit normality.
    if m := re.fullmatch(
            r"(?:if |let )?([a-z]) (?:has|follows) a chi[- ]square distribution with "
            r"(\d+) degrees of freedom[.,] (?:find|compute|calculate) p\((.+)\)",question):
        d=ChiSquare(int(m[2]))
        event=_event(m[3],m[1])
        return "chi_square", f"{d}; P({event})", d.probability(event)


def _sample_location(question):
    # A rectangular LaTeX table is consumed only as a single numeric sample.
    # The surrounding text must explicitly declare that the table is the data.
    m=re.fullmatch(
        r"(?:[^\\{}]|\\%){0,500}here are data on (\w+) of them:\s*"
        r"\\begin\{array\}\{(l+)\}\s*(.+?)\s*\\end\{array\}\s*"
        r"assume that these data are a random sample from a normal distribution "
        r"n\(\\mu,\s*\\sigma\^2\)\. (?:\([a-z]\) )?"
        r"find the value of a point estimate of \\mu",question)
    if not m:
        return None
    words="one two three four five six seven eight nine ten eleven twelve".split()
    count=int(m[1]) if m[1].isdigit() else words.index(m[1])+1
    cells=[s.strip() for s in m[3].split("&")]
    if count!=len(m[2]) or count!=len(cells) or not all(re.fullmatch(NUM,s) for s in cells):
        return None
    data=tuple(map(Fraction,cells))
    return "sample_mean",f"normal mean point estimate: sum({data})/{count}",sum(data)/count


def _weighted(question):
    m=re.fullmatch(
        rf"let x_1, x_2,\s*\.\.\. be independent variables each taking values \+({NUM}) or -\1 "
        r"with probabilities 1/2 and 1/2\. it is know(?:n)? that "
        rf"\\sqrt\{{({NUM})/n\^(\d+)\}}\s*\*\s*\\sum_\{{k=1\}}\^n\s*(k(?:\^(\d+))?)\s*\*\s*x_k "
        r"converges in distribution (?:to a? ?)?normal distribution n\(a,b\) as n goes to infinity\. "
        r"here a is the expectation and b is the variance\. what are the values of a and b\? "
        r"return the answers as a list(?:\. for example, if a=[+-]?\d+, b=[+-]?\d+, return \[[+-]?\d+,\s*[+-]?\d+\])?",question)
    if not m:
        return None
    power=int(m[5] or 1)
    if int(m[3])!=2*power+1:
        return None
    vals=weighted_symmetric_limit(power,Fraction(m[2]),Fraction(m[1]))
    return "weighted_limit", f"E=0; Var limit {m[2]}*{m[1]}^2/(2*{power}+1); Lindeberg",vals


def _correlation_size(q):
    m=re.fullmatch(
        r"let ([a-z]) and ([a-z]) have a bivariate normal distribution with correlation coefficient \\rho\. "
        r"to test h_0: \\rho\s*=\s*0 against h_1: \\rho\s*\\neq\s*0, a random sample of n pairs of observations is selected\. "
        rf"suppose that the sample correlation coefficient is r\s*=\s*({NUM})\. "
        rf"using a significance level of \\alpha\s*=\s*({NUM}), find the smallest value of the sample size n so that h_0 is rejected",q)
    if not m or m[1]==m[2]:
        return None
    r,alpha=map(float,m.groups()[2:])
    if not 0<abs(r)<1 or not 1e-8<alpha<1:
        return None
    previous=1.0
    for n in range(3,515):
        t=abs(r)*sqrt((n-2)/(1-r*r))
        p=student_two_sided(t,n-2)
        if p<alpha:
            if alpha-p<=1e-9 or previous-alpha<=1e-9:
                return None
            return "correlation_size",f"t=r*sqrt((n-2)/(1-r^2)); p(n-1)={previous}, p(n)={p}; alpha={alpha}",n
        previous=p


def _order_expectation(q):
    # Require explicit mean: an unspecified exponential theta could be
    # a rate or a scale and therefore is not sufficient.
    m=re.fullmatch(
        r"(?:let|suppose) x_1 and x_2 (?:be|are) independent(?: and identically distributed)? "
        rf"(?:random variables )?(?:from|with) an exponential distribution with mean ({NUM})\. "
        r"let y_1\s*=\s*\\min\s*\(x_1,\s*x_2\) and y_2\s*=\s*\\max\s*\(x_1,\s*x_2\)\. "
        rf"let z\s*=\s*({NUM})?\s*y_1\s*([+-])\s*({NUM})?\s*y_2\. (?:compute|find) e\(z\)",q)
    if not m:
        return None
    a,b=exponential_order_means(2,Fraction(m[1]))
    k,l=Fraction(m[2] or 1),Fraction(m[4] or 1)*(1 if m[3]=="+" else -1)
    return "order_expectation",f"exponential spacings: E[min]={a}, E[max]={b}; {k}*{a}+{l}*{b}",k*a+l*b


def infer(question, choices):
    if not isinstance(question,str) or not 1<=len(question)<=1500 or not 2<=len(choices)<=26:
        return None
    if not re.search(r"normal|chi[- ]square|exponential",question,re.I):
        return None
    q=_clean(question)
    c=tuple(map(_clean,choices))
    try:
        if r:=_probability(q):
            tag,trace,value=r
            index=_scalar(value,c,probability=True)
        elif r:=(_sample_location(q) or _correlation_size(q) or _order_expectation(q)):
            tag,trace,value=r
            index=_scalar(value,c)
        elif r:=_weighted(q):
            tag,trace,value=r
            pairs=[re.fullmatch(rf"\[\s*({NUM}(?:/[1-9]\d*)?),\s*({NUM}(?:/[1-9]\d*)?)\s*\]",s) for s in c]
            if not all(pairs):
                return None
            hits=[i for i,m in enumerate(pairs) if tuple(map(Fraction,m.groups()))==value]
            index=hits[0] if len(hits)==1 else None
        else:
            return None
        if index is not None:
            return index,"distribution_"+tag,trace,str(value)
    except (ArithmeticError,ValueError,IndexError):
        return None
