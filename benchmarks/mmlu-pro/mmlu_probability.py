# SPDX-License-Identifier: Apache-2.0
"""Finite sampling, event algebra and distribution calculations.

All syntax is anchored. Exact probabilities are compared as fractions.
For rounded numerical problems a choice must agree to its displayed places
and be unique. Numeric subquestion headings have no effect on the result.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from math import ceil, comb, exp, factorial, fsum, prod, sqrt
import re
from statistics import NormalDist, median


_NUMBER = r"-?(?:\d{1,10}(?:\.\d{1,10})?|\.\d{1,10})"
_PROB = r"(?:0?\.\d{1,10}|[01]|\d{1,8}/[1-9]\d{0,7})"
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_ORDER = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth".split()
_COUNT = r"(?:\d{1,4}|" + "|".join(_WORDS) + ")"
_ORDINAL = "(?:" + "|".join(_ORDER[1:]) + ")"


def _clean(s):
    s = s.lower().replace("$", "").replace("−", "-").replace("–", "-")
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", s)
    s = re.sub(r"\\(?:geq?|leq?)\b", lambda m: ">=" if "g" in m[0] else "<=", s)
    s = re.sub(r"(?<=\d)\s*/\s*(?=\d)", "/", s)
    s = re.sub(r"\s*([=<>%])\s*", r"\1", s.replace(r"\%", "%"))
    return re.sub(r" \.(?!\d)", ".", " ".join(s.split())).replace("%", "% ").strip().removesuffix(".").removesuffix("?").strip()


def _int(s):
    return int(s) if s.isdecimal() else _WORDS.index(s)


def _number(s):
    if re.fullmatch(rf"(?:{_NUMBER}|-?\d{{1,50}}/[1-9]\d{{0,50}})", s):
        return F(s)
    raise ValueError


def _choose(c, tag, trace, value, parse=_number, rounded=False):
    hits = []
    for i, s in enumerate(c):
        try:
            v = parse(s)
        except (ValueError, ArithmeticError):
            continue
        if v == value:
            hits.append(i)
        elif rounded and re.fullmatch(_NUMBER, s) and "." in s:
            places = len(s.partition(".")[2])
            if places >= 2 and abs(float(value) - float(v)) < 0.5*10**-places - 1e-12:
                hits.append(i)
    if len(hits) == 1:
        return hits[0], "probability_" + tag, trace, str(value)


def _prob(s):
    p = _number(s)
    if not 0 <= p <= 1:
        raise ValueError
    return p


def _series(s):
    # A comma is a separator rather than a grouping mark in a data series.
    if re.search(r"\d,\d{3}(?!\d)", s):
        raise ValueError
    nums = re.split(r", *(?:and *)?| and *", s)
    if not 2 <= len(nums) <= 100:
        raise ValueError
    return tuple(_number(t) for t in nums)


def _description(q, c):
    if m := re.fullmatch(r"find the mode or modes of the sample (.+)|"
                         r"use the list of numbers: (.+)\. what is the mode", q):
        xs = _series(m[1] or m[2])
        counts = Counter(xs)
        k = max(counts.values())
        if k == 1:
            return _choose(c, "no_mode", "no value occurs more than once", "no mode", str)
        def modes(s):
            if s.endswith(" only"):
                return (_number(s[:-5]),)
            if re.fullmatch(_NUMBER, s):
                return (_number(s),)
            return tuple(sorted(_series(s)))
        result = tuple(sorted(v for v, n in counts.items() if n == k))
        return _choose(c, "modes", f"all observations with frequency {k}", result, modes)
    if m := re.fullmatch(r"what is the value of the median for the numbers (.+)|"
                         r"the scores of [a-z]+'s team on the [a-z]+ were: (.+)\. the median of the team's scores is", q):
        xs = _series(m[1] or m[2])
        return _choose(c, "median", f"middle order statistic of {len(xs)} observations", median(xs))
    if m := re.fullmatch(r"[a-z]+'s (?:quiz|test|exam) scores were (.+)\. what was (?:his|her|their) mean score", q):
        xs = _series(m[1])
        return _choose(c, "mean", f"sum {sum(xs)} over {len(xs)} scores", sum(xs)/len(xs))
    if m := re.fullmatch(r"find the mean weight of the sample of [a-z]+ that weighed (.+) (lbs|kg|g)", q):
        xs = tuple(_number(t.removesuffix(".").removesuffix(" "+m[2])) for t in
                   re.split(r", (?:and )?", m[1]+" "+m[2]) if t.endswith((" "+m[2]+".", " "+m[2])))
        if len(xs) >= 2 and len(xs) == m[1].count(",")+1 and all(x > 0 for x in xs):
            return _choose(c, "weight", f"{sum(xs)}/{len(xs)} {m[2]}", sum(xs)/len(xs),
                           lambda s: _number(s.removesuffix(" "+m[2])) if s.endswith(" "+m[2]) else None)
    if m := re.fullmatch(r"in a group of (\d+) scores, the (?:largest|smallest) score is (increased|decreased) "
                         rf"by ({_NUMBER}) points\. what will happen to the mean", q):
        n, direction, d = int(m[1]), m[2], F(m[3])
        if n and d > 0:
            def delta(s):
                t = re.fullmatch(rf"it will (increase|decrease) by ({_NUMBER}) points?", s)
                return F(t[2]) if t and t[1]+"d" == direction else None
            return _choose(c, "mean_change", f"one observation {direction} by {d} among {n}", d/n, delta)
    if m := re.fullmatch(rf"a couple has ({_COUNT}) children whose ages are (.+)\. find the variance in ages", q):
        xs = _series(m[2])
        if len(xs) == _int(m[1]) and min(xs) >= 0:
            v = sum(x*x for x in xs)/len(xs) - (sum(xs)/len(xs))**2
            def tenth(s):
                return _number(s) if re.fullmatch(_NUMBER, s) else None
            estimate = F(round(v*10), 10)
            if v not in [F(t) for t in c if re.fullmatch(_NUMBER, t)] and all(
                    re.fullmatch(r"\d+(?:\.\d)?", t) for t in c):
                return _choose(c, "population_variance", f"entire family; E[X²]-E[X]²={v}, nearest tenth",
                               estimate, tenth)
            return _choose(c, "population_variance", "entire family; E[X²]-E[X]²", v)
    if m := re.fullmatch(rf"suppose x and y are random variables with μx=({_NUMBER}), σx=({_NUMBER}), "
                         rf"μy=({_NUMBER}), and σy=({_NUMBER})\. given that x and y are independent, "
                         r"what are the mean and standard deviation of the random variable x ([+-]) y", q):
        a, b, d, e = map(F, m.groups()[:4])
        if b >= 0 and e >= 0:
            def mean_var(s):
                op = re.escape(m[5])
                t = re.fullmatch(rf"μx{op}y=({_NUMBER}), σx{op}y=({_NUMBER})", s)
                if t and F(t[2]) >= 0:
                    return F(t[1]), F(t[2])**2
            return _choose(c, "independent_sum", "linear expectation; covariance is zero",
                           (a+d if m[5] == "+" else a-d, b*b+e*e), mean_var)


def _events(q, c):
    if m := re.fullmatch(rf"given the probabilities p\(a\)=({_PROB}) and p\(b\)=({_PROB}), what is the "
                         r"probability of the union p\(a ∪ b\) if a and b are mutually exclusive\? "
                         r"if a and b are independent\? if b is a subset of a", q):
        a, b = map(_prob, m.groups())
        if b <= a and a+b <= 1:
            return _choose(c, "union", "disjoint sum, independent inclusion-exclusion, subset absorption",
                           (a+b, a+b-a*b, a), lambda s: tuple(map(_prob, s.split(", "))))
    if m := re.fullmatch(r"suppose that a, b, and c are mutually independent events and that "
                         rf"p\(a\)=({_PROB}), p\(b\)=({_PROB}), and p\(c\)=({_PROB})\. "
                         r"find the probabilit(?:y|ies) that all three events occur", q):
        return _choose(c, "independent_three", "multiply mutually independent marginals", prod(map(_prob, m.groups())))
    if m := re.fullmatch(rf"suppose you did (\d+) independent tests of the form h0: μ=({_NUMBER}) versus ha: μ[<>]\2, "
                         rf"each at the α=({_PROB}) significance level\. what is the probability of committing a type i "
                         r"error and incorrectly rejecting a true h0 with at least one of the \1 tests", q):
        n, a = int(m[1]), _prob(m[3])
        if 1 <= n <= 200:
            return _choose(c, "familywise", f"all nulls true, 1-(1-{a})^{n}", 1-(1-a)**n, rounded=True)
    if m := re.fullmatch(rf"let n be a spatial poisson process with constant intensity ({_NUMBER}) in r\^d, where d>=\d+\. "
                         r"let s be the ball of radius r centered at zero\. denote \|s\| to be the volume of the "
                         r"ball\. what is n\(s\)/\|s\| as r\\rightarrow\\infty", q):
        if F(m[1]) > 0:
            return _choose(c, "spatial_rate", "strong law over growing balls gives homogeneous intensity", F(m[1]))
    if m := re.fullmatch(rf"a point \(x, ?y\) is randomly picked from inside the rectangle with vertices "
                         rf"\(0, ?0\), \(({_NUMBER}), ?0\), \(\1, ?({_NUMBER})\), and \(0, ?\2\)\. "
                         r"what is the probability that x([<>])y", q) or re.fullmatch(
                         rf"if a real number x is chosen at random in the interval \[0, ({_NUMBER})\] and "
                         rf"a real number y is chosen at random in the interval \[0, ({_NUMBER})\], "
                         r"what is the probability that x([<>])y", q):
        a, b = F(m[1]), F(m[2])
        if min(a, b) > 0:
            p = b/(2*a) if a >= b else 1-a/(2*b)
            return _choose(c, "rectangle", f"uniform area fraction cut by diagonal y=x in {a} by {b}",
                           p if m[3] == "<" else 1-p)
    if m := re.fullmatch(rf"the probability that a point \(x, y\) in r\^2 is chosen follows a uniform random "
                         rf"distribution within the region described by the inequality 0<\|x\| \+ \|y\|<({_NUMBER})\. "
                         rf"what is the probability that (\d+)\(x \+ y\)>([-\d.]+)", q):
        radius, scale, t = map(F, m.groups())
        if radius > 0 and scale > 0:
            p = min(F(1), max(F(0), (radius - t/scale)/(2*radius)))
            return _choose(c, "diamond", "constant Jacobian maps x+y,x-y to a uniform square", p)


def _trials(q, c):
    if m := re.fullmatch(rf'what is the probability of throwing a "({_COUNT})" with a single die', q):
        if 1 <= _int(m[1]) <= 6:
            return _choose(c, "die", "one specified face of a standard fair die", F(1, 6))
    if m := re.fullmatch(r"what is the probability of getting a (\d+) on each of "
                         rf"({_COUNT}) successive rolls of a balanced die", q):
        k, n = int(m[1]), _int(m[2])
        if 1 <= k <= 6 and 1 <= n <= 60:
            return _choose(c, "rolls", f"one specified face on each of {n} independent trials", F(1, 6**n))
    if m := re.fullmatch(r"in a single throw of a single die, find the probability of obtaining either a "
                         r"(\d+) or a (\d+)", q):
        faces = set(map(int, m.groups()))
        if faces <= set(range(1, 7)):
            return _choose(c, "either", "count distinct faces of a standard fair die", F(len(faces), 6))
    if m := re.fullmatch(r"we roll a fair (\d+)-sided die (\d+) times\. what is the probability that we get a "
                         r"(\d+) in (at least|exactly|at most) (\d+) of the rolls", q):
        d, n, x, k = (int(m[i]) for i in (1, 2, 3, 5))
        if 1 <= x <= d <= 100 and 0 <= k <= n <= 200:
            lo = k if m[4] != "at most" else 0
            hi = k if m[4] != "at least" else n
            ways = sum(comb(n, j)*(d-1)**(n-j) for j in range(lo, hi+1))
            return _choose(c, "roll_count", f"binomial n={n}, p=1/{d}, {lo}..{hi}", F(ways, d**n))
    if m := re.fullmatch(r"a (?:fair coin|coin|penny) is (?:to be )?tossed (\d+) times\. what is the probability "
                         r"(?:that )?there will be (\d+) heads? and (\d+) tails?", q):
        n, h, t = map(int, m.groups())
        if n == h+t and 0 < n <= 200:
            return _choose(c, "coin", f"fair independent tosses C({n},{h})/2^{n}", F(comb(n, h), 2**n))
    if m := re.fullmatch(r"toss a coin repeatedly until ("+_COUNT+r") consecutive heads appear\. assume that the "
                         rf"probability of the coin landing on heads is ({_PROB})\. calculate the average number of "
                         r"times the coin needs to be tossed before the experiment can end", q):
        k, p = _int(m[1]), _prob(m[2])
        if 1 <= k <= 30 and p > 0:
            value = sum(p**(-j) for j in range(1, k+1))
            return _choose(c, "waiting", f"independent trials, E(k)=sum p^-j, j=1..{k}", value, rounded=True)
    if m := re.fullmatch(rf"there are (\d+) ([a-z]+), (\d+) of which are ([a-z]+)\. ({_COUNT}) \2 are "
                         r"selected at random\. what is the probability that exactly (\d+) are \4", q):
        n, a, k, d = (int(m[1]), int(m[3]), _int(m[5]), int(m[6]))
        if 0 <= a <= n <= 1000 and 0 <= d <= k <= n:
            p = F(comb(a, d)*comb(n-a, k-d), comb(n, k))
            return _choose(c, "hypergeometric", f"without replacement: C({a},{d}) C({n-a},{k-d}) / C({n},{k})", p)
    if m := re.fullmatch(rf"an urn contains ({_COUNT}) ([a-z]+) and ({_COUNT}) ([a-z]+) balls\. the balls are "
                         rf"drawn from the urn at random, one at a time\. find the probability that the ({_ORDINAL}) "
                         rf"([a-z]+) ball is the ({_ORDINAL}) ball drawn if the sampling is done (with|without) replacement", q):
        counts = {m[2]: _int(m[1]), m[4]: _int(m[3])}
        n, good = sum(counts.values()), counts.get(m[6])
        r, k = _ORDER.index(m[5]), _ORDER.index(m[7])
        if len(counts) != 2 or not good or k < r:
            return None
        if m[8] == "with":
            p = F(good, n)
            result = comb(k-1, r-1)*p**r*(1-p)**(k-r)
        elif k <= n:
            result = F(comb(good, r)*comb(n-good, k-r), comb(n, k))*F(r, k)
        else:
            return None
        return _choose(c, "urn_arrival", f"{r} successes in {k} draws {m[8]} replacement; last is success", result)
    if m := re.fullmatch(rf"an urn contains ({_COUNT}) colored balls: ({_COUNT}) ([a-z]+) and ({_COUNT}) ([a-z]+)\. "
                         r"two balls are selected at random without replacement, and you are told that at least "
                         r"one of them is ([a-z]+)\. what is the probability that the other ball is also \6", q):
        n, a, b = _int(m[1]), _int(m[2]), _int(m[4])
        g = {m[3]: a, m[5]: b}.get(m[6])
        if a+b == n and m[3] != m[5] and g and n >= 2:
            return _choose(c, "conditional_pair", "both successful pairs / pairs with at least one success",
                           F(comb(g, 2), comb(n, 2)-comb(n-g, 2)))
    if m := re.fullmatch(r"(?:a poker hand is defined as drawing 5 cards at random without replacement "
                         r"from a deck of 52 playing cards\. )?find the probability of "
                         r"(four of a kind|a full house|exactly one pair|two pairs|three of a kind)"
                         r"(?: in a standard five-card poker hand| \(four cards of equal face value and one "
                         r"card of a different value\))?", q):
        if not (q.startswith("a poker hand") or "in a standard five-card poker hand" in q):
            return None
        if "equal face value" in q and m[1] != "four of a kind":
            return None
        sizes = {"four of a kind": (4,1), "a full house": (3,2), "three of a kind": (3,1,1),
                 "exactly one pair": (2,1,1,1), "two pairs": (2,2,1)}[m[1]]
        ranks = prod(range(14-len(sizes), 14)) // prod(factorial(n) for n in Counter(sizes).values())
        ways = ranks * prod(comb(4, k) for k in sizes)
        return _choose(c, "rank_pattern", f"13 ranks, 4 suits, multiplicities {sizes}, unordered hands",
                       F(ways, comb(52, 5)), rounded=True)


def _concentration(q, c):
    if m := re.fullmatch(rf"if the distribution of ([a-z]) is b\(n, ?({_PROB})\), give a lower bound for "
                         rf"p\(\|\1 */ *n *- *\2\|<({_NUMBER})\) when (?:\([a-z]\) )?n=(\d+)", q):
        p, r, n = _prob(m[2]), F(m[3]), int(m[4])
        if r > 0 and n > 0:
            v = p*(1-p)/n
            return _choose(c, "binomial_bound", f"Chebyshev for Y/n, variance {v}, radius {r}", max(0, 1-v/r**2))
    if m := re.fullmatch(rf"if ([a-z]) is a random variable with mean ({_NUMBER}) and variance ({_NUMBER}), "
                         r"use chebyshev's inequality to find (?:\([a-z]\) )?(.+)", q):
        x, mu, variance = m[1], F(m[2]), F(m[3])
        if variance < 0:
            return None
        if t := re.fullmatch(rf"a lower bound for p\(({_NUMBER})<{x}<({_NUMBER})\)", m[4]):
            r = mu-F(t[1])
            if r == F(t[2])-mu and r > 0:
                return _choose(c, "chebyshev_inside", f"1-var/r², variance {variance}, radius {r}",
                               max(0, 1-variance/r**2), rounded=True)
        elif t := re.fullmatch(rf"an upper bound for p\(\|{x} *- *({_NUMBER})\|>=({_NUMBER})\)", m[4]):
            r = F(t[2])
            if F(t[1]) == mu and r > 0:
                return _choose(c, "chebyshev_outside", f"var/r², variance {variance}, radius {r}",
                               min(1, variance/r**2), rounded=True)
    if m := re.fullmatch(r"suppose a fair coin is tossed (\d+) times\. the bound on the probability that the "
                         r"number of heads will be greater than (\d+) or less than (\d+) can be found using "
                         r"chebyshev's inequality\. what is the upper bound of the probability", q):
        n, hi, lo = map(int, m.groups())
        if n == lo+hi and lo < hi <= n:
            r = F(hi-lo, 2)
            return _choose(c, "coin_bound", f"Chebyshev, variance n/4, radius {r}", min(1, F(n, 4)/r**2))
    if m := re.fullmatch(rf"you need to construct a ({_NUMBER})% confidence interval for a population proportion\. "
                         r"what is the upper critical value of z to be used in constructing this interval", q):
        level = F(m[1])/100
        if 0 < level < 1:
            return _choose(c, "critical_z", f"two-sided confidence, quantile {(1+level)/2}",
                           NormalDist().inv_cdf(float((1+level)/2)), rounded=True)
    if m := re.fullmatch(r"let x equal the [a-z ]{1,60}\. assume that the distribution of x is n\(\\mu, ?"
                         rf"({_NUMBER})\)\. find the sample size n that is needed so that we are ({_NUMBER})% "
                         rf"confident that the maximum error of the estimate of \\mu is ({_NUMBER})", q):
        v, level, e = map(float, m.groups())
        if v > 0 and 0 < level < 100 and e > 0:
            z = NormalDist().inv_cdf(.5+level/200)
            return _choose(c, "sample_mean", "known normal variance, ceil(z² variance / error²)", ceil(z*z*v/e**2))
    if m := re.fullmatch(r"for a public opinion poll for a close [a-z ]{1,40} election, let p denote the proportion "
                         r"of voters who favor candidate [a-z]\. how large a sample should be taken if we want the "
                         rf"maximum error of the estimate of p to be equal to (?:\([a-z]\) )?({_NUMBER}) with "
                         rf"({_NUMBER})% confidence", q):
        e, level = map(float, m.groups())
        if 0 < e < 1 and 0 < level < 100:
            z = NormalDist().inv_cdf(.5+level/200)
            return _choose(c, "sample_proportion", "normal approximation, worst variance 1/4, ceil(z²/(4e²))",
                           ceil(z*z/(4*e**2)))


def _continuous(q, c):
    if m := re.fullmatch(rf"let x and y be independent with distributions n\(({_NUMBER}), ?({_NUMBER})\) and "
                         rf"n\(({_NUMBER}), ?({_NUMBER})\), respectively\. evaluate p\(x>y\)=p\(x-y>0\)", q):
        u, v, w, r = map(float, m.groups())
        if min(v, r) > 0:
            p = NormalDist().cdf((u-w)/sqrt(v+r))
            return _choose(c, "normal_difference", f"X-Y normal, mean {u-w}, variance {v+r}", p, rounded=True)
    if m := re.fullmatch(r"let x_1, x_2, \\ldots, x_\{(\d+)\} be a random sample from a normal distribution "
                         rf"n\(({_NUMBER}), ?({_NUMBER})\)\. compute (?:\([a-z]\) )?p\(({_NUMBER})<\\bar\{{x\}}<({_NUMBER})\)", q):
        n, u, v, lo, hi = map(float, m.groups())
        if 2 < n <= 10**9 and v > 0 and lo < hi:
            dist = NormalDist(u, sqrt(v/n))
            return _choose(c, "normal_average", f"normal sample average with variance {v/n}",
                           dist.cdf(hi)-dist.cdf(lo), rounded=True)
    if m := re.fullmatch(rf"random variable x is normally distributed, with a mean of ({_NUMBER}) and a standard "
                         rf"deviation of ({_NUMBER})\. which of the following is the approximate interquartile "
                         r"range for this distribution", q):
        u, sigma = map(float, m.groups())
        if sigma <= 0:
            return None
        d = sigma*NormalDist().inv_cdf(.75)
        def quartiles(s):
            z = re.fullmatch(r"([\d.-]+) - ([\d.-]+)=([\d.-]+)", s)
            if z:
                a,b,diff = map(F, z.groups())
                return a-b == diff and abs(a-u-d) < .005 and abs(b-u+d) < .005
            return False
        return _choose(c, "normal_iqr", f"subtract theoretical quartiles {u+d} and {u-d} to two places", True, quartiles)
    if m := re.fullmatch(r"let \{n\(t\), t(?:=| \\in )\[0, \\infty[)\]]\} be a poisson process with rate "
                         rf"(?:of )?\\lambda=({_NUMBER})(.+)", q):
        rate = F(m[1])
        if rate <= 0:
            return None
        if z := re.fullmatch(rf"\. find the probability of no arrivals in \[({_NUMBER}), ?({_NUMBER})\)", m[2]):
            a, b = map(F, z.groups())
            if 0 <= a < b:
                return _choose(c, "no_arrival", f"exp(-rate*duration), rate {rate}, duration {b-a}",
                               exp(-float(rate*(b-a))), rounded=True)
        if z := re.fullmatch(r" and x_1 be the first arrival time\. given n\(t\)=1, then what is "
                             r"p\(x_1<=t */ *(\d+)\)", m[2]):
            return _choose(c, "conditional_arrival", "one arrival given the count is uniform on the interval", F(1,int(z[1])))
        if z := re.fullmatch(r"\. find (?:its?|the) covariance function c_n\(t1, t2\) for t1, t2 \\in "
                             rf"\[0, \\inf(?:ty|y)\)\. what is c_n\(({_NUMBER}), ?({_NUMBER})\)", m[2]):
            a, b = map(F, z.groups())
            if min(a,b) >= 0:
                return _choose(c, "poisson_covariance", "independent increments leave variance of shorter interval",
                               rate*min(a,b))
    if m := re.fullmatch(rf"a doorman at a hotel is trying to get ({_COUNT}) taxicabs for \1 different couples\. "
                         rf"the arrival of empty cabs has an exponential distribution with mean ({_NUMBER}) "
                         r"(minutes|seconds|hours)\. assuming independence, what is the probability that the doorman "
                         rf"will get all \1 couples taken care of within ({_NUMBER}) \3", q):
        k, mean, t = _int(m[1]), F(m[2]), F(m[4])
        if 1 <= k <= 50 and mean > 0 and t >= 0:
            rate = float(t/mean)
            if rate <= 100:
                p = 1-exp(-rate)*fsum(rate**i/factorial(i) for i in range(k))
                if 0 < p < 1:
                    return _choose(c, "erlang", f"at least {k} Poisson arrivals with mean {rate}", p, rounded=True)
    if m := re.fullmatch(r"determine the constant c such that f\(x\)=c ?x\^(\d+)\(1-x\)\^(\d+), "
                         r"0<x<1 is a pdf", q):
        a, b = map(int, m.groups())
        if max(a, b) <= 100:
            return _choose(c, "beta_density", "inverse beta integral (a+b+1)!/(a!b!)", (a+b+1)*comb(a+b, a))
    if m := re.fullmatch(r"let x_1, x_2 be a random sample of size n=2 from a distribution with pdf "
                         rf"f\(x\)=(\d+) ?x\^(\d+), 0<x<1\. determine (?:\([a-z]\) )?p\(\\max x_i<({_PROB})\)"
                         r"=p\(x_1<\3, x_2<\3\)", q):
        a, n, p = int(m[1]), int(m[2]), _prob(m[3])
        if a == n+1 and n <= 50:
            return _choose(c, "max_sample", f"both observations below cutoff, CDF={p}^{a}", p**(2*a))


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 500 or not isinstance(choices, tuple)
            or not 2 <= len(choices) <= 26 or not all(isinstance(s, str) and 1 <= len(s) <= 250 for s in choices)):
        return None
    if not re.search(r"probabilit|variance|poisson|mean|median|distribution|mode|independent|confidence|"
                     r"coin|chebyshev|pdf|confident|sample", question, re.I):
        return None
    q = _clean(question)
    q = re.sub(r"^\d+\.\d+-\d+\. ", "", q)
    c = tuple(map(_clean, choices))
    if not q or any(not s for s in c):
        return None
    try:
        for solve in (_description, _events, _trials, _concentration, _continuous):
            chosen = solve(q, c)
            if chosen is not None:
                return chosen
    except (ArithmeticError, ValueError, IndexError):
        return None
    return None
