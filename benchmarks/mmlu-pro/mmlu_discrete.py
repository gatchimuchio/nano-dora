# SPDX-License-Identifier: Apache-2.0
"""Small textbook matrices, finite counting and algebraic propositions.

The grammar consumes one entire request. Every result includes a derivation
or the applicable theorem and hypotheses. A non-unique or unchecked answer
is left to the ordinary judgment path. Integer searches are deliberately
bounded to small classroom examples.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import comb, factorial, gcd, isqrt, lcm, prod
import re

_POS = r"[1-9][0-9]{0,4}"
_INT = r"-?(?:0|[1-9][0-9]{0,4})"
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_ASK = r"(?:find|calculate|determine|what is) (?:the )?"


def _number(s):
    if re.fullmatch(r"[+-]?\d{1,80}(?:/\d{1,20}|\.\d{1,16})?", s):
        return Fraction(s)
    if m := re.fullmatch(r"\\frac\{(-?\d+)\}\{([1-9]\d*)\}", s):
        return Fraction(int(m[1]), int(m[2]))
    if s in _WORDS:
        return Fraction(_WORDS.index(s))
    return None


def _select(c, key, trace, value, parse=_number):
    hits = [i for i, x in enumerate(c) if parse(x) == value]
    if len(hits) == 1:
        return hits[0], "discrete_" + key, trace, str(value)
    return None


def _vec(s):
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1]
    if re.fullmatch(_INT + r"(?:,\s*" + _INT + r")*", s):
        return tuple(map(int, s.split(",")))
    return ()


def _rows(s):
    if not re.fullmatch(r"\[\[[0-9, \[\]\-]{1,480}\]\]", s) or s.count("[") > 8:
        raise ValueError
    a = [_vec(row.strip()) for row in re.split(r"\]\s*,\s*\[",s[2:-2])]
    if (not 1 <= len(a) <= 6 or any(len(row) != len(a) or "[" in raw or "]" in raw
            or any(abs(x)>1000 for x in row)
            for row,raw in zip(a,re.split(r"\]\s*,\s*\[",s[2:-2])))):
        raise ValueError
    return a


def _det(a):
    if not a:
        return 1
    return sum((-1)**j * x * _det([row[:j] + row[j+1:] for row in a[1:]])
               for j, x in enumerate(a[0]) if x)


def _matrix(q, c):
    direct = re.fullmatch(_ASK + r"(determinant|trace) of (?:the )?matrix (?:a\s*=\s*)?(\[\[.+\]\])", q)
    indirect = re.fullmatch(r"for (?:the )?matrix a\s*=\s*(\[\[.+\]\]), what is its (determinant|trace)", q)
    if direct or indirect:
        a = _rows(direct[2] if direct else indirect[1])
        op = direct[1] if direct else indirect[2]
        value = _det(a) if op == "determinant" else sum(row[i] for i, row in enumerate(a))
        return _select(c, op, f"{op}({a}); cofactor expansion or diagonal sum", value)
    if m := re.fullmatch(r"(?:for matrix a\s*=\s*(\[\[.+\]\]), what are its eigen ?values|"
                         r"what are the (?:real )?eigen ?values of (?:the )?matrix (\[\[.+\]\]))", q):
        a = _rows(m[1] or m[2])
        n = len(a)
        if n > 4:
            return None
        # All offered eigenvalues must account for all degrees, including
        # multiplicities. Evaluate the characteristic polynomial at n+1 points.
        def characteristic(x):
            return _det([[int(i == j)*x-a[i][j] for j in range(n)] for i in range(n)])
        # Bound by maximum absolute row sum. Inspect only small integer spectra.
        bound = max(sum(map(abs, row)) for row in a)
        if bound > 50:
            return None
        roots = [x for x in range(-bound, bound+1) if characteristic(x) == 0]
        if not roots:
            return None
        for powers in product(range(1, n+1), repeat=len(roots)):
            if (sum(powers) == n and all(characteristic(x) == prod((x-v)**k for v,k in zip(roots,powers))
                                         for x in range(n+1))):
                return _select(c, "spectrum", f"det(xI-A) has roots {roots} with multiplicities {powers}",
                               tuple(roots), lambda s: tuple(sorted(set(_vec(s)))))
        return None
    if m := re.fullmatch(r"what is the vector that spans the kernel of a\s*=\s*(\[\[.+\]\])", q):
        a = _rows(m[1])
        n = len(a)
        if _det(a) or not any(_det([row[:j]+row[j+1:] for row in a[:i]+a[i+1:]])
                              for i in range(n) for j in range(n)):
            return None
        hits = [v for s in c if len(v := _vec(s)) == n and any(v)
                and all(sum(x*y for x,y in zip(row,v)) == 0 for row in a)]
        if len(hits) == 1:
            return _select(c, "kernel", f"rank={n-1}, A*v=0", hits[0], _vec)
        return None
    if m := re.fullmatch(r"if matrix a has dimensions (\d+) [x×] (\d+) and matrix b has dimensions "
                         r"(\d+) [x×] (\d+), what are the dimensions of (?:the )?(?:product matrix )?ab", q):
        a,b,d,e = map(int, m.groups())
        if b == d and min(a,b,e) > 0:
            return _select(c, "shape", f"({a},{b})*({d},{e}); inner dimensions agree",
                           f"{a}x{e}", lambda s:s.replace(" ", "").replace("×", "x"))
    if m := re.fullmatch(r"consider the basis b of r\^2 consisting of vectors v_1 = (\[.+?\]) and "
                         r"v_2 = (\[.+?\])\. if x = (\[.+?\]), find the b-coordinate vector of x", q):
        v,w,x = map(_vec, m.groups())
        if len(v)==len(w)==len(x)==2 and (d:=_det([v,w])):
            value = (Fraction(_det([x,w]),d), Fraction(_det([v,x]),d))
            return _select(c, "basis", f"Cramer det={d}; columns {v},{w} target {x}", value, _vec)
    if m := re.fullmatch(r"let v be the real vector space of all real (\d+) x (\d+) matrices, and let w be "
                         r"the real vector space of all real (\d+) x (\d+) (?:column vectors|matrices)\. "
                         r"if t is a linear transformation from v onto w, what is the dimension of "
                         r"the (?:subspace )?kernel of t", q):
        a,b,d,e = map(int, m.groups())
        if a*b >= d*e > 0 and ("column" not in q or e == 1):
            return _select(c, "nullity", f"onto: rank={d*e}; domain dimension={a*b}", a*b-d*e)
    if m := re.fullmatch(r"let v be the space spanned by functions cos\((\d+)x\) and sin\(\1x\)\. "
                         r"find the determinant of the linear transformation d\(f\) = f' from v to v", q):
        w = int(m[1])
        if w:
            return _select(c, "diff_operator", f"D on cos,sin gives [[0,{w}],[-{w},0]]", w*w)
    if m := re.fullmatch(r"let v be the vector space, under the usual operations, of real polynomials that "
                         r"are of degree at most (\d+)\. let w be the subspace of all polynomials p ?\(x\) "
                         r"in v such that ((?:p ?\(-?\d+\) = )+)0\. then dim v ([+-]) dim w is", q):
        dim = int(m[1])+1
        n = len(set(map(int,re.findall(r"-?\d+",m[2]))))
        free = max(0,dim-n)
        return _select(c, "vanishing_space", f"dimension={dim}; {n} distinct roots; nullity={free}",
                       dim+free if m[3]=="+" else dim-free)
    return None


def _divisors(n):
    return [k for k in range(1,n+1) if n%k==0]


def _prime(n):
    return n > 1 and all(n%i for i in range(2,isqrt(n)+1))


def _arithmetic(q,c):
    if m := re.fullmatch(_ASK + r"(greatest common (?:factor|divisor)|least common multiple) of "
                         rf"({_POS}) and ({_POS})", q):
        a,b = map(int,m.groups()[1:])
        op = lcm if m[1].startswith("least") else gcd
        return _select(c, op.__name__, f"{op.__name__}({a},{b})", op(a,b))
    if m := re.fullmatch(rf"how many positive integers are factors of ({_POS}) and also factors of ({_POS})", q):
        a,b = map(int,m.groups())
        return _select(c, "common_divisors", f"count divisors of gcd({a},{b})", len(_divisors(gcd(a,b))))
    if m := re.fullmatch(rf"how many positive and negative integers is ({_POS}) a multiple of", q):
        n = int(m[1])
        return _select(c, "signed_divisors", f"both signs for each divisor of {n}", 2*len(_divisors(n)))
    if m := re.fullmatch(r"what is the smallest positive integer with factors of (\d+), (\d+), and (\d+)", q):
        args = tuple(map(int,m.groups()))
        if min(args) > 0:
            return _select(c,"common_multiple", f"lcm{args}", lcm(*args))
    if m := re.fullmatch(r"the least common multiple of two integers is (\d+), and the greatest common "
                         r"divisor is (\d+)\. given that one of the integers is (\d+), what is the other integer", q):
        mult,d,a = map(int,m.groups())
        if min(mult,d,a)>0 and mult*d % a == 0:
            b = mult*d//a
            if gcd(a,b)==d and lcm(a,b)==mult and all(_number(s) is not None and _number(s)>0 for s in c):
                return _select(c,"other_factor",f"positive options; {a}*b={mult}*{d}; gcd,lcm rechecked",b)
    if m := re.fullmatch(r"what is the (?:sum|number) of all positive integer values of n such that n\^"
                         rf"([1-9]) is a factor of ({_POS})", q):
        power,n = map(int,m.groups())
        values = [k for k in _divisors(n) if n % (k**power)==0]
        return _select(c,"power_divisors",f"k^{power} divides {n}; count={len(values)}",
                       sum(values) if "sum" in q else len(values))
    if m := re.fullmatch(r"what is the least possible positive integer-value of n such that "
                         r"\\sqrt\{(\d{1,3})\\cdot n \\cdot (\d{1,3})\} is an integer", q):
        a,b = map(int,m.groups())
        if 0 < a*b <= 50000:
            value = next(i for i in range(1,a*b+1) if isqrt(a*b*i)**2==a*b*i)
            return _select(c,"square_multiplier",f"least k>=1 with {a*b}k square",value)
    if m := re.fullmatch(r"(?:find the smallest positive integer that leaves|what is the smallest whole number "
                         r"that has) ((?:a remainder of \d{1,3} when divided by [1-9]\d{0,2}, )+(?:and )?"
                         r"a remainder of \d{1,3} when divided by [1-9]\d{0,2})",q):
        pairs = tuple((int(a),int(b)) for a,b in re.findall(r"(\d+) when divided by (\d+)",m[1]))
        if len(pairs)<=8 and all(a < b for a,b in pairs):
            start = int("positive" in q)
            value = next((x for x in range(start,10001) if all(x%b==a for a,b in pairs)),None)
            if value is not None:
                return _select(c,"remainders",f"first x>={start} with (remainder,divisor)={pairs}",value)
    if m := re.fullmatch(r"how many of the (\d+) integers from (-?\d+) to (-?\d+) are congruent to "
                         r"(-?\d+) \\pmod\{(\d+)\}",q):
        n,lo,hi,v,mod = map(int,m.groups())
        if 0 < n == hi-lo+1 and mod>0:
            return _select(c,"residue_count",f"count {v} mod {mod} on [{lo},{hi}]",
                           (hi-v)//mod - (lo-1-v)//mod)
    if m := re.fullmatch(r"how many integers between (-?\d+) \(included\) and (-?\d+) \(included\) are "
                         r"divisible by either (\d+), (\d+), or (\d+)",q):
        lo,hi,*ds = map(int,m.groups())
        if 0<=hi-lo<=10000 and min(ds)>0:
            return _select(c,"union",f"union of multiples {ds} in [{lo},{hi}]",
                           sum(any(k%d==0 for d in ds) for k in range(lo,hi+1)))
    if m := re.fullmatch(r"what is the probability that a randomly selected integer in the set "
                         r"\\\{1,2,3,\\ldots,(\d+)\\\} is divisible by (\d+) and not divisible by (\d+)"
                         r"(?:\? express your answer as a common fraction)?",q):
        n,a,b = map(int,m.groups())
        if n>=4 and a*b:
            return _select(c,"fraction",f"uniform 1..{n}; multiples of {a} excluding multiples of {b}",
                           Fraction(n//a-n//lcm(a,b),n))
    if m := re.fullmatch(r"how many pairs of \(a, b\) can we substitute for a and b in ([0-9ab]{2,20}) "
                         r"so that the resulting integer is divisible by (\d+)",q):
        word,div = m[1],int(m[2])
        if div and "a" in word and "b" in word and word[0] in "123456789":
            count = sum(int(word.replace("a",str(a)).replace("b",str(b)))%div==0
                        for a,b in product(range(10),repeat=2))
            return _select(c,"digit_pairs",f"100 ordered digit pairs in {word}, multiple of {div}",count)
    if m := re.fullmatch(r"how many triangles are there whose sides are all integers and whose maximum side length equals "
                         r"(\d{1,3})", q):
        n = int(m[1])
        if n:
            count = sum(max(0,b-max(n-b+1,1)+1) for b in range(1,n+1))
            return _select(c,"triangles", f"count 1<=a<=b<={n}, a+b>{n}",count)
    if m := re.fullmatch(r"in a set of (\d+) positive integers, at least how many pairs of numbers have a "
                         r"difference that is a multiple of (\d+)",q):
        n,d=map(int,m.groups())
        if d>0:
            a,b=divmod(n,d)
            return _select(c,"pigeonhole",f"balanced residue classes: {b} of size {a+1}, {d-b} of size {a}",
                           b*comb(a+1,2)+(d-b)*comb(a,2))
    if m := re.fullmatch(r"find the largest integer for which \(x([+-]\d+)\)/\(x([+-]\d+)\) is an integer",q):
        a,b = map(int,m.groups())
        if a != b:
            return _select(c,"rational_integer",f"x+({b}) must divide {a-b}",abs(a-b)-b)
    if m := re.fullmatch(r"what is the sum of all integer solutions to \|n\| < \|n([+-]\d{1,4})\| < (\d{1,4})",q):
        b,n=map(int,m.groups())
        return _select(c,"absolute_range",f"sum |x|<|x+({b})|<{n}",
                       sum(i for i in range(-b-n,-b+n+1) if abs(i)<abs(i+b)<n))
    if m := re.fullmatch(r"what is the smallest positive integer n such that \\frac\{1\}\{n\} is "
                         r"a terminating decimal and n contains the digit (\d)",q):
        candidates = [2**a * 5**b for a,b in product(range(17),repeat=2)]
        good = [k for k in candidates if k<=100000 and m[1] in str(k)]
        if good:
            return _select(c,"decimal_reciprocal",f"least 2^a*5^b containing digit {m[1]}",min(good))
    if m := re.fullmatch(r"what is the smallest prime whose digits sum to (\d{1,2})",q):
        n = int(m[1])
        value = next((x for x in range(2,10001) if sum(map(int,str(x))) == n and _prime(x)),None)
        if value:
            return _select(c,"digit_sum",f"least prime below 10001 with digit sum {n}",value)
    if m := re.fullmatch(r"find the sum of the primes between (\d{1,4}) and (\d{1,4}), inclusive, that are "
                         r"(\d{1,3}) or (\d{1,3}) more than a perfect square",q):
        lo,hi,a,b=map(int,m.groups())
        if lo<=hi:
            out=sum(k for k in range(lo,hi+1) if _prime(k) and
                    any(k>=d and isqrt(k-d)**2==k-d for d in (a,b)))
            return _select(c,"prime_sum",f"sum primes in [{lo},{hi}] at offsets {a},{b} from squares",out)
    if m := re.fullmatch(r"how many ([a-z]+|\d+)-digit positive integers are there",q):
        n = _WORDS.index(m[1]) if m[1] in _WORDS else int(m[1])
        if 0<n<=40:
            return _select(c,"digits",f"9 leading choices, 10 per remaining digit, length {n}",9*10**(n-1))
    if q == "which set of integers is in order from least to greatest":
        vecs = list(map(_vec,c))
        if all(len(row)>=2 for row in vecs):
            hits = [row for row in vecs if row==tuple(sorted(row))]
            if len(hits)==1:
                return _select(c,"ascending",f"nondecreasing order: {hits[0]}",hits[0],_vec)
    return None


def _elementary(q,c):
    if m:=re.fullmatch(r"for how many positive integers k does the ordinary decimal representation "
                       r"of the integer k! end in exactly (\d{1,3}) zeros",q):
        n=int(m[1])
        def trailing(k):
            t=0
            while k:
                k//=5
                t+=k
            return t
        count=sum(trailing(i)==n for i in range(1,5*n+5))
        return _select(c,"trailing_zeros",f"sum of floors k/5^j = {n}; k<={5*n+4}",
                       count,lambda s:0 if s=="none" else _number(s))
    if m:=re.fullmatch(r"the symbol (\d{1,2})! means ([0-9 \\cdot]+)\. what is the greatest odd "
                       r"integer that is a factor of (\d+)!",q):
        n,k=int(m[1]),int(m[3])
        if (1<=n<=30 and 1<=k<=30 and
                [int(x) for x in m[2].split("\\cdot")] == list(range(n,0,-1))):
            v=factorial(k)
            while v%2==0:
                v//=2
            return _select(c,"odd_factor",f"divide all powers of 2 from {k}!",v)
    if m:=re.fullmatch(r"given that n > 1, what is the smallest positive integer n whose positive "
                       r"divisors have a product of n\^(\d{1,2})",q):
        exponent=int(m[1])
        def count(n):
            return prod(k+1 for k in _factor_powers(n).values())
        first=next((n for n in range(2,10001) if count(n)==2*exponent),None)
        if first:
            return _select(c,"divisor_product",f"pair d and n/d; first divisor count {2*exponent}",first)
    if m:=re.fullmatch(r"if m and n are odd integers, how many terms in the expansion of "
                       r"\(m\+n\)\^(\d{1,3}) are odd",q):
        n=int(m[1])
        value=sum(comb(n,k)%2 for k in range(n+1))
        return _select(c,"odd_coefficients",f"odd bases; count odd binomial coefficients in row {n}",
                       value,lambda s:n+1 if s=="all the terms are odd" else _number(s))
    if m:=re.fullmatch(r"for how many positive integral values of x ≤ (\d{1,3}) is (\d{1,3})\^x "
                       r"([+-]) x\^([1-9]) divisible by (\d{1,3})",q):
        n,a,sign,p,d=m.groups()
        n,a,p,d=map(int,(n,a,p,d))
        if d:
            count=sum((a**x + (1 if sign=="+" else -1)*x**p)%d==0 for x in range(1,n+1))
            return _select(c,"expo_count",f"enumerate 1..{n}: {a}^x {sign} x^{p} divisible by {d}",count)
    if m:=re.fullmatch(r"suppose x([+-]\d+) and y([+-]\d+) are multiples of (\d+)\. what is the smallest "
                       r"positive integer, n, for which x\^2\+xy\+y\^2\+n is a multiple of \3",q):
        a,b,d=map(int,m.groups())
        if d:
            return _select(c,"residual",f"x,y residues {-a},{-b}; subtract quadratic residue from {d}",
                           d-(a*a+a*b+b*b)%d)
    if m:=re.fullmatch(r"what is the magnitude of the vector [a-z] = \(([0-9, -]+)\)",q):
        coords=_vec(m[1])
        values=tuple(_number(s) for s in c)
        if coords and all(v is not None and v>=0 for v in values):
            square=sum(v*v for v in coords)
            figures=max(len(s.partition(".")[2]) for s in c)
            scaled=square*10**(2*figures)
            floor=isqrt(scaled)
            ans=Fraction(floor+int((2*floor+1)**2<4*scaled),10**figures)
            return _select(c,"vector_norm",f"sqrt({square}), to {figures} decimal places",ans)
    if m:=re.fullmatch(r"find all cosets of the subgroup (\d{1,2})z of (\d{1,2})z",q):
        n,k=map(int,m.groups())
        if n>0 and k and n%k==0:
            def reps(s):
                parsed=[re.fullmatch(rf"(?:(-?\d+) \+ )?{n}z",part) for part in s.split(", ")]
                if all(parsed):
                    return tuple(sorted(int(r[1] or "0")%n for r in parsed))
                return ()
            return _select(c,"cosets",f"distinct residues of {k}Z modulo {n}",tuple(range(0,n,k)),reps)
    return None


def _poly(text):
    """A sparse integer-coefficient polynomial in one indeterminate."""
    text = re.sub(r"\s*([+-])\s*", r"\1", text)
    term = r"(?:\d{1,5})?x(?:\^(?:[1-9]|1[0-2]))?|\d{1,5}"
    if not re.fullmatch(rf"[+-]?(?:{term})(?:[+-](?:{term}))*",text):
        return None
    out = {}
    for piece in re.findall(r"[+-]?[^+-]+",text):
        if "x" in piece:
            a,b = piece.split("x")
            coef = int(a+"1" if a in ("+","-","") else a)
            k = int(b[1:]) if b else 1
        else:
            k,coef = 0,int(piece)
        out[k] = out.get(k,0)+coef
    return {k:v for k,v in out.items() if v}


def _polynomial(q,c):
    if m := re.fullmatch(r"determine whether the polynomial in z\[x\] satisfies an eisenstein criterion "
                         r"for irreducibility over q\. (.+)",q):
        poly = _poly(m[1])
        if not poly or max(poly)<2:
            return None
        top = max(poly)
        common = gcd(*(abs(v) for k,v in poly.items() if k!=top))
        if not 1<common<=10000:
            return None
        allowed=[p for p in _divisors(common) if _prime(p) and poly[top]%p and poly.get(0,0)%(p*p)]
        hits=[p for p in allowed if f"yes, with p={p}" in c]
        if len(hits)==1:
            return _select(c,"eisenstein",f"nonleading gcd={common}; p∤lead, p²∤constant; primes={allowed}",
                           f"yes, with p={hits[0]}",str)
    if m := re.fullmatch(r"find all zeros in the indicated finite field of the given polynomial with "
                         r"coefficients in that field\. (.+) in z_(\d{1,2})",q):
        poly,p = _poly(m[1]),int(m[2])
        if poly and _prime(p):
            roots = tuple(x for x in range(p) if sum(a*x**k for k,a in poly.items())%p==0)
            if 0<len(roots)<p:
                return _select(c,"finite_zeros",f"evaluate all {p} elements of Z_{p}",roots,
                               lambda s:tuple(sorted(_vec(s))))
    if m := re.fullmatch(r"find the (sum|product) of the given polynomials in the given polynomial ring\. "
                         r"f\(x\) = (.+), g\(x\) = (.+) in z_(\d{1,2})\[x\]",q):
        f,g,d=_poly(m[2]),_poly(m[3]),int(m[4])
        if f and g and d>1:
            def norm(poly):
                if poly is not None:
                    return tuple(sorted((k,v%d) for k,v in poly.items() if v%d))
                return None
            ans={}
            if m[1]=="sum":
                ans={k:f.get(k,0)+g.get(k,0) for k in f.keys() | g.keys()}
            else:
                for i,a in f.items():
                    for j,b in g.items():
                        ans[i+j]=ans.get(i+j,0)+a*b
            return _select(c,"poly_"+m[1],f"{m[1]} coefficients reduced mod {d}",norm(ans),
                           lambda s:norm(_poly(s)))
    if m := re.fullmatch(r"find the number of integers n, (-?\d{1,4}) ≤ n ≤ (-?\d{1,4}) such that "
                         r"([0-9 n+^-]+) is divisible by (\d+)",q):
        lo,hi,poly,div = int(m[1]),int(m[2]),_poly(m[3].replace("n","x")),int(m[4])
        if poly and lo<=hi and div>0:
            count = sum(sum(a*i**k for k,a in poly.items()) % div == 0 for i in range(lo,hi+1))
            return _select(c,"multiple_count",f"evaluate {poly} over [{lo},{hi}] checking divisor {div}",count)
    if m := re.fullmatch(r"suppose the graph of a polynomial f\(t\) = a \+ bt \+ ct\^2 passes through points "
                         r"\((-?\d+), (-?\d+)\), \((-?\d+), (-?\d+)\), and \((-?\d+), (-?\d+)\)\. "
                         r"what is f\((-?\d+)\)",q):
        a,b,d,e,g,h,t=map(int,m.groups())
        pairs=((a,b),(d,e),(g,h))
        if len({a,d,g})==3:
            answer=sum(y*prod(Fraction(t-u,x-u) for u,_ in pairs if u!=x) for x,y in pairs)
            return _select(c,"interpolation",f"degree<=2; Lagrange interpolation at {t} via {pairs}",answer)
    return None


def _factor_powers(n):
    """Prime powers of positive classroom integers no larger than 99999."""
    if not 1 <= n <= 99999:
        raise ValueError
    data={}
    for d in range(2,isqrt(n)+1):
        while n%d==0:
            n//=d
            data[d]=data.get(d,0)+1
    if n>1:
        data[n]=1
    return data


def _abelian_count(n):
    result=1
    for m in _factor_powers(n).values():
        partitions=[1]+[0]*m
        for k in range(1,m+1):
            for j in range(k,m+1):
                partitions[j]+=partitions[j-k]
        result*=partitions[m]
    return result


def _classes(q,c):
    if m := re.fullmatch(r"how many structurally distinct abelian groups have order (\d+)",q):
        n=int(m[1])
        return _select(c,"abelian_classes",f"product of partition counts for exponents of {_factor_powers(n)}",
                       _abelian_count(n))
    if m := re.fullmatch(r"what is the order of (?:the )?group ([sz])_(?:([0-9]{1,3})|\{(\d{1,3})\})"
                         r"(?: [x×*] ([sz])_(\d{1,3}))?",q):
        orders = []
        for family,n in ((m[1],m[2] or m[3]),(m[4],m[5])):
            if family:
                if not 0<int(n)<=24:
                    return None
                orders.append(int(n) if family=="z" else factorial(int(n)))
        return _select(c,"group_order",f"product of finite group orders {orders}",prod(orders))
    if m := re.fullmatch(r"what is the largest order of an element in the group of permutations of "
                         r"(\d{1,2}) objects",q):
        n=int(m[1])
        if 1<=n<=30:
            possible=[{1}]
            for i in range(1,n+1):
                possible.append({lcm(length,v) for length in range(1,i+1) for v in possible[i-length]})
            return _select(c,"permutation_order",f"maximum lcm among partitions of {n}",max(possible[n]))
    if m := re.fullmatch(r"how many homomorphisms are there of z(?:_(\d+))? into z_(\d+)",q):
        a,b=int(m[1] or "0"),int(m[2])
        if b:
            return _select(c,"cyclic_hom",f"image of 1 must satisfy {a}x=0 in Z_{b}",gcd(a,b))
    if m := re.fullmatch(r"find the characteristic of the ring ((?:\d+)?z(?:_\d+)?) [x×] "
                         r"((?:\d+)?z(?:_\d+)?)",q):
        if all(not ("_" in ring and ring[0].isdigit()) and not ring.startswith("0") for ring in m.groups()):
            a,b=(int(ring.split("_")[1]) if "_" in ring else 0 for ring in m.groups())
            return _select(c,"characteristic",f"direct product characteristic lcm({a},{b})",lcm(a,b))
    if m := re.fullmatch(r"find the order of the factor group \(z_(\d+) [x×] z_(\d+)\)/"
                         r"\(<(-?\d+), (-?\d+)>\)",q):
        n,k,a,b=map(int,m.groups())
        if n*k:
            d=lcm(n//gcd(n,a),k//gcd(k,b))
            return _select(c,"quotient",f"order {n*k} / generator order {d}",n*k//d)
    if m := re.fullmatch(r"the set of integers z with the binary operation \"\*\" defined as "
                         r"a\*b *= *a *\+ *b *([+-]) *(\d+) for a, b in z, is a group\. "
                         r"the identity element of this group is",q):
        d=int(m[1]+m[2])
        return _select(c,"identity",f"a+e+({d})=a=e+a+({d})",-d)
    if m := re.fullmatch(r"for which integers n such that (\d{1,2}) <= n <= (\d{1,2}) is there only one "
                         r"group of order n \(up to isomorphism\)",q):
        lo,hi=map(int,m.groups())
        if 1<=lo<=hi:
            good=tuple(n for n in range(lo,hi+1) if gcd(n,sum(gcd(j,n)==1 for j in range(1,n+1)))==1)
            if good and len(good)<hi-lo+1:
                def parse(s):
                    if s.startswith("for ") and s.endswith(" only"):
                        return _vec(s[4:-5].replace(", and ",", ").replace(" and ", ", "))
                    return ()
                return _select(c,"cyclic_orders",f"gcd(n,phi(n))=1 on [{lo},{hi}]",good,parse)
    return None


# Type implications and concrete counterexamples are properties of the
# mathematics, independent of the order/phrasing of either statement.
_IMPLICATIONS = {
    "field": {"integral domain"},
    "integral domain": {"commutative ring", "ring with unity"},
    "commutative ring": {"ring"},
    "ring with unity": {"ring", "ring with a multiplicative identity"},
    "cyclic group": {"abelian group"},
    "free abelian group": {"abelian group", "torsion free group"},
    "finitely generated torsion free abelian group": {"free abelian group"},
    "abelian group": {"solvable group"},
    "solvable group": {"group"},
    "group of prime-power order": {"solvable group"},
    "cycle": {"permutation"},
    "permutation": {"bijection"},
    "bijection": {"one-to-one function", "surjective function"},
    "one-to-one function": {"function"},
    "surjective function": {"function"},
}
# Use the convention in which rings are allowed to lack a unit.
_WITNESSES = (
    ("2Z", "commutative ring", {"ring with a multiplicative identity","ring with unity","field"}),
    ("Z", "integral domain", {"field"}),
    ("C2 x C2", "abelian group", {"cyclic group","free abelian group"}),
    ("C6", "cyclic group", {"group of prime-power order", "free abelian group"}),
    ("S3", "solvable group", {"abelian group","cyclic group"}),
    ("(12)(34)", "permutation", {"cycle"}),
    ("n->n+1 on N", "one-to-one function", {"permutation","bijection","surjective function"}),
)


def _closure(subject):
    known = {subject}
    while True:
        bigger = known.union(*(_IMPLICATIONS.get(k, set()) for k in known))
        if bigger == known:
            return known
        known = bigger


def _noun(text):
    x = re.sub(r"^(?:also )?(?:an? )?", "", text.strip())
    x = x.replace("torsion-free", "torsion free")
    if x in {"abelian", "free abelian", "cyclic", "solvable", "torsion free"}:
        x += " group"
    if x.startswith("of "):
        x = "group " + x
    return x


def _implication(left, right):
    if left not in _IMPLICATIONS and left not in set.union(*_IMPLICATIONS.values()):
        return None
    if right in _closure(left):
        return True, f"closure({left}) contains {right}"
    for example, kind, excluded in _WITNESSES:
        if left in _closure(kind) and right in excluded:
            return False, f"{example}: {left} without {right}"
    return None


def _assertion(s, inverse):
    if m:=re.fullmatch(r"every group of order (\d+) has a nontrivial proper normal subgroup",s):
        n=int(m[1])
        if 1<n<=10000:
            if _prime(n):
                return False,"prime order excludes proper nonidentity subgroups"
            for p,k in _factor_powers(n).items():
                m=n//(p**k)
                if 1<m and [d for d in _divisors(m) if d%p==1]==[1]:
                    return True,f"unique Sylow {p}-subgroup of order {p**k} by congruence and divisibility"
    if m:=re.fullmatch(r"the (?:external )?direct product of (cyclic|abelian) groups is (cyclic|abelian)",s):
        if m[2]=="abelian":
            return True,"componentwise commutation"
        return False,"C2 x C2 has no element of order four"
    if m:=re.fullmatch(r"the (?:external )?direct product of ([dzs])_(\d+) and ([dzs])_(\d+) "
                       r"is isomorphic to ([dzs])_(\d+)",s):
        size={"d":lambda k:2*k,"s":factorial,"z":int}
        a,b,k=map(int,(m[2],m[4],m[6]))
        if 3<=min(a,b,k)<=max(a,b,k)<=30:
            left=size[m[1]](a)*size[m[3]](b)
            right=size[m[5]](k)
            if left!=right:
                return False,f"orders {left}!={right}, D_n acts on n-gon"
    if m:=re.fullmatch(r"for every positive integer ([a-z]) there is a (cyclic|finite|abelian) group of order \1",s):
        return True,"additive group Z/nZ exists for all n>=1"
    if m:=re.fullmatch(r"every finite (cyclic|abelian) group contains (?:an element|a subgroup) of "
                       r"every order that divides the order of the group",s):
        if m[1]=="cyclic":
            return True,"for d|n the generator raised to n/d has order d"
        if "element" in s:
            return False,"C2 x C2 has order four and exponent two"
    if m:=re.fullmatch(r"the unity of a (?:proper )?subring must be the same as the unity of the ring",s):
        return False,"Z x {0} in Z x Z has unit (1,0) under non-unital inclusion"
    if m:=re.fullmatch(r"every non-constant polynomial over a field has a (zero|root) in some extension field",s):
        return True,"quotient by any irreducible factor adjoins a root"
    if m:=re.fullmatch(r"if ([a-z]) is a field then every ideal of \1\[([a-z])\] is principal",s):
        return True,"one variable over a field permits Euclidean division by a least-degree element"
    if m:=re.fullmatch(r"if (?:a )?([a-z]) is an integral domain, then \1\[([a-z])\] is an integral domain",s):
        return True,"leading coefficient product in an integral domain is nonzero"
    if m:=re.fullmatch(r"if r is a (ring|field) and f\(x\) and g\(x\) are in r\[x\], then deg "
                       r"\(f\(x\)(\+?)g\(x\)\) = (.+)",s):
        if m[2]=="+" and m[3]=="maximum (deg f(x), deg g(x))":
            return False,"f=x, g=1-x have degree 1, sum degree 0"
        if not m[2] and m[1]=="ring" and m[3]=="deg f(x) + deg g(x)":
            return False,"in Z/4Z the product (2x+1)^2=1"
    if m:=re.fullmatch(r"if ([a-z]) and ([a-z]) are elements of a group and \1 is not equal to \2, "
                       r"then \1\^(\d+) is not equal to \2\^\3",s):
        n=int(m[3])
        if n>1:
            return False,f"all elements of C_{n} have the same {n}th power"
    if re.fullmatch(r"the set of rotations in a dihedral group form a (?:cyclic|normal) subgroup",s):
        return True,"generated by one elementary rotation and of index 2"
    if m:=re.fullmatch(r"(?:every group|all groups) of order p\^(\d+) where p is prime (?:is|are) abelian",s):
        exponent=int(m[1])
        if 1<=exponent<=2:
            return True,"nontrivial center; cyclic quotient by center implies abelian"
        if exponent>=3:
            return False,"D_4 x C2^(k-3) is nonabelian and has order 2^k"
    if re.fullmatch(r"for a fixed prime p a sylow p-subgroup of a group ([a-z]) is a normal subgroup "
                    r"of \1 if and only if it is the only sylow p-subgroup of \1",s):
        return True,"Sylow conjugacy for finite groups"
    if m:=re.fullmatch(r"every quotient ring of every (commutative ring|integral domain) is again "
                       r"an? (commutative ring|integral domain)",s):
        if m[2]=="commutative ring":
            return True,"commutativity descends to cosets"
        return False,"Z/4Z has zero divisors"
    if re.fullmatch(r"an ideal ([a-z]) in a ring ([a-z]) with unity 1 is all of \2 if and only if 1 in \1",s):
        return True,"every x=x*1 belongs to an ideal containing 1"
    if m:=re.fullmatch(r"every function is a (permutation|bijection) if and only if it is one to one",s):
        return _implication("one-to-one function",m[1])
    if m:=re.fullmatch(r"if ([a-z]) is connected, the closure of \1 must be connected",s):
        return True,"a separation of the closure restricts to a separation of the dense subset"
    if m:=re.fullmatch(r"every continuous function ([a-z]) : \((-?\d+), (-?\d+)\) → "
                       r"\(\2, \3\) has a fixed point",s):
        if int(m[2])<int(m[3]):
            return False,f"x->(x+{m[3]})/2 has no fixed point in the open interval"
    if inverse and (m:=re.fullmatch(r"(?:the function )?([a-z]) must (?:necessarily )?be "
                                   r"(injective|surjective)",s)):
        inner,outer = inverse
        if m[1] not in inverse:
            return None
        property_ = "injective" if m[1]==inner else "surjective"
        return (property_ == m[2],
                f"{outer}∘{inner}=id; {m[1]} {property_}; strict inclusion with retraction rules out converse")
    if m := re.fullmatch(r"every ([a-z -]+) is (not )?([a-z -]+)",s):
        left, right = _noun(m[1]), _noun(m[3])
        if m[2]:
            # Existence of a counterexample to inclusion does not prove disjointness.
            return None
        if answer:=_implication(left, right):
            return answer
    if m:=re.fullmatch(r"every ([a-z -]+) has a multiplicative identity",s):
        return _implication(_noun(m[1]),"ring with a multiplicative identity")
    if m:=re.fullmatch(r"there (?:is|exists) a field with (\d+) elements",s):
        n=int(m[1])
        powers=_factor_powers(n)
        return (len(powers)==1, f"finite field iff prime power; {n} has {len(powers)} prime factors")
    if m:=re.fullmatch(r"([rq]) is (?:an ideal in|a splitting field of some polynomial over) ([rq])",s):
        if m[1]==m[2]:
            return True, "whole field ideal; x already splits"
        if "ideal" in s:
            return False, "field ideals are 0 and the whole field"
        return False, "only finite algebraic extensions can split a single polynomial; R/Q transcendental"
    if m:=re.fullmatch(r"([qr]) is an extension field of z_(\d+)",s):
        p=int(m[2])
        if p<=1000 and _prime(p):
            return False,f"the characteristics 0 and {p} differ"
    if m:=re.fullmatch(r"there exists a free abelian group of every positive integer rank",s):
        return True,"Z^r has the standard basis of rank r"
    if m:=re.fullmatch(r"every (nonzero )?free abelian group(?: of rank (at least )?(\d+))? "
                       r"has an infinite number of bases",s):
        n=int(m[3] or "1")
        return (True,"shear e1->e1+k*e2 gives distinct bases") if n>=2 else (False,"rank 1 Z has bases +1,-1")
    if m:=re.fullmatch(r"every (?:integral domain|field|ring with unity) with (?:characteristic (0)|"
                       r"(prime) characteristic) is (infinite|finite)",s):
        if m[1]:
            return m[3]=="infinite", "0 characteristic embeds distinct n*1"
        return False, ("F_p[t] is infinite" if m[3]=="finite" else "F_p is finite")
    if m:=re.fullmatch(r"(?:a|every) (ring |group )?homomorphism is (?:one to one|one-to-one|injective) "
                       r"if and only if the kernel (is \{0\}|consists of the identity element alone)",s):
        if (m[1]=="ring ") != (m[2]=="is {0}"):
            return None
        return True, "equal images iff difference or quotient lies in kernel"
    if re.fullmatch(r"a (?:ring |group )?homomorphism may have an empty kernel",s):
        return False,"identity maps to identity"
    if re.fullmatch(r"every (?:group )?homomorphism is a one-to-one map",s):
        return False,"trivial map C2->C2 is constant"
    if re.fullmatch(r"for any two groups [a-z]'? and [a-z]'?, there exists a homomorphism of "
                    r"[a-z]'? into [a-z]'?",s):
        names=re.fullmatch(r"for any two groups ([a-z]'?) and ([a-z]'?), there exists a homomorphism of "
                           r"([a-z]'?) into ([a-z]'?)",s)
        if set(names.groups()[:2])==set(names.groups()[2:]):
            return True,"trivial homomorphism to identity"
    if m:=re.fullmatch(r"the image of a group of (\d+) elements under (?:a|some) homomorphism may have "
                       r"(\d+) elements",s):
        n,k=map(int,m.groups())
        if n*k:
            return n%k==0, f"image order divides {n}; cyclic quotient realizes each divisor, candidate={k}"
    if m:=re.fullmatch(r"there is a homomorphism of some group of (\d+) elements into some group of "
                       r"(\d+) elements",s):
        if all(int(v)>0 for v in m.groups()):
            return True, "trivial homomorphism between cyclic examples"
    if re.fullmatch(r"it is not possible to have a nontrivial homomorphism of some finite group "
                    r"into some infinite group",s):
        return False,"C2 embeds into C2 x Z"
    if m:=re.fullmatch(r"the homomorphic image of an? (cyclic|abelian) group is (cyclic|abelian)",s):
        a,b=m.groups()
        return _implication(a+" group",b+" group")
    if m:=re.fullmatch(r"([+-]?\d*)x\s*([+-])\s*(\d+) is irreducible over ([zq])",s):
        a,b=int(m[1] or "1"),int(m[3])
        if a:
            return m[4]=="q" or gcd(a,b)==1,f"linear degree over Q; content over Z is {gcd(a,b)}"
    if m:=re.fullmatch(r"every group of order (\d+) has a normal subgroup of order (\d+)",s):
        n,k=map(int,m.groups())
        if not 0<n<=10000 or not k:
            return None
        if n%k:
            return False, f"{k} does not divide {n}"
        if k in {1,n}:
            return True, "identity and whole group are normal"
        primes=_factor_powers(k)
        if len(primes)==1:
            p=next(iter(primes))
            options=[d for d in _divisors(n//k) if (d-1)%p==0]
            if (n//k)%p and options==[1]:
                return True, f"unique Sylow subgroup: count divides {n//k} and is 1 mod {p}"
    if m:=re.fullmatch(r"every group of order (\d+) is cyclic",s):
        n=int(m[1])
        if 0<n<=10000:
            phi=sum(gcd(i,n)==1 for i in range(1,n+1))
            return gcd(n,phi)==1,f"cyclic number test gcd({n},{phi})"
    if m:=re.fullmatch(r"if a group has an element of order (\d+), then it has elements of orders "
                       r"(\d+(?:, \d+)*(?:,? and \d+))",s):
        n=int(m[1])
        orders=tuple(map(int,re.findall(r"\d+",m[2])))
        if n and min(orders)>0:
            return all(n%d==0 for d in orders), f"C_{n} has exactly the divisor orders; requested {orders}"
    if m:=re.fullmatch(r"if a group has an element of order (\d+) and an element of order (\d+), "
                       r"then it has an element of order (\d+)",s):
        a,b,d=map(int,m.groups())
        if min(a,b,d)>0:
            if a%d==0 or b%d==0:
                return True,"a cyclic subgroup has every divisor order"
            if lcm(a,b)%d:
                return False,"example C_a x C_b has exponent lcm(a,b)"
            if min(a,b)==2 and max(a,b)%2 and d==2*max(a,b):
                return False,f"dihedral group with {max(a,b)} rotations lacks order {d}"
    if m:=re.fullmatch(r"if a group has (an element|more than \d+ elements) of order (\d+),? "
                       r"(?:then )?it must have at least (\d+) elements of order (\d+)",s):
        n,k=int(m[2]),int(m[3])
        if n==int(m[4]) and 1<=n<=10000:
            phi=sum(gcd(x,n)==1 for x in range(1,n+1))
            low=1 if m[1]=="an element" else int(m[1].split()[2])+1
            if (low+phi-1)//phi*phi>=k:
                return True,f"generators occur in disjoint blocks of phi({n})={phi}"
            if low<=phi:
                return False, f"C_{n} has {phi} generators"
    if m:=re.fullmatch(r"the set of (\d+) x (\d+) matrices with integer entries and "
                       r"(nonzero determinant|determinant -?\d+) is a group under matrix multiplication",s):
        if m[1]==m[2] and int(m[1])>0:
            if m[3]=="nonzero determinant":
                return False, "2I has no integer inverse"
            if m[3]=="determinant 1":
                return True,"det=1 is closed and adjugates are integer inverses"
    if m:=re.fullmatch(r"any set of (two|three|\d+) vectors in r\^(\d+) is linearly independent",s):
        k=int(m[1]) if m[1].isdigit() else _WORDS.index(m[1])
        if k and int(m[2])>0:
            return False,"set may contain zero"
    if re.fullmatch(r"if v = span\(v1, \.\.\. , vk\) and \{v1, \.\.\. , vk\} are linearly independent, "
                    r"then dim\(v\) = k",s):
        return True,"a spanning independent family is a basis"
    if re.fullmatch(r"in a finite dimensional vector space every linearly independent set of vectors "
                    r"is contained in a basis",s):
        return True,"basis extension by adjoining vectors outside the current span"
    if re.fullmatch(r"if b_1 and b_2 are bases for the same vector space, then \|b_1\| = \|b_2\|",s):
        return True,"basis cardinality is intrinsic by exchange"
    return None


def _pair(q,c):
    if "statement" not in q:
        return None
    m = re.fullmatch(r"(.*?)statement 1 *\| *(.+?)\.? statement 2 *\| *(.+)",q)
    if not m:
        return None
    inverse=None
    if m[1]:
        ctx=re.fullmatch(r"let a and b be sets, ([fg]): a -> b and ([fg]): b -> a be functions "
                         r"such that for all a \\in a, \2\(\1\(a\)\) = a\. ",m[1])
        if ctx is None or ctx[1]==ctx[2]:
            return None
        inverse = ctx.groups()
    parts = [_assertion(x.strip(),inverse) for x in m.groups()[1:]]
    if any(part is None for part in parts):
        return None
    flags=tuple(v for v,_ in parts)
    def answer(text):
        pair=re.fullmatch(r"(?:statement 1 is )?(true|false), (?:statement 2 is )?(true|false)",text)
        return tuple(x=="true" for x in pair.groups()) if pair else None
    return _select(c,"truth_pair"," | ".join(proof for _,proof in parts),flags,answer)


def infer(question: str, choices: tuple[str,...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question,str) or not 1<=len(question)<=1024 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or not all(isinstance(s,str) and 1<=len(s)<=240 for s in choices)):
        return None
    def clean(s):
        if s.count("$")%2 or re.search(r"\d\$\d",s):
            raise ValueError
        return " ".join(s.replace("−","-").replace("$","").lower().split()).removesuffix(".").removesuffix("?").strip()
    try:
        q=clean(question)
        opts=tuple(map(clean,choices))
        if not q or any(not s for s in opts):
            return None
        for solve in (_pair,_matrix,_arithmetic,_polynomial,_classes,_elementary):
            hit=solve(q,opts)
            if hit is not None:
                return hit
    except (ValueError, ZeroDivisionError, SyntaxError, IndexError, OverflowError):
        return None
    return None
