# SPDX-License-Identifier: Apache-2.0
"""Small witnesses for sampling, conditional probability and statistical inference.

Numerical claims must survive the precision printed in the options. In
particular, no nearest-option fallback is used when an interval is missing.
"""
from __future__ import annotations

from fractions import Fraction
import math
import re
from statistics import NormalDist, mean, median, multimode, stdev, variance


_N = r"(?:\d{1,9}(?:\.\d{1,9})?|\.\d{1,9})"
_X = rf"-?{_N}"
_F = rf"(?:{_X}|-?\d{{1,8}}/[1-9]\d{{0,7}})"
_SMALL = "zero one two three four five six seven eight nine ten eleven twelve".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_WORDS = {s: str(n) for n, s in enumerate(_SMALL)}
_WORDS.update({s: str(10*n) for n, s in enumerate(_TENS, 2)})
_WORD = re.compile(r"\b(" + "|".join(_WORDS) + r") (?=percent|ounces?|inches|grams?|pounds?|jars?|players?|minutes?)")
_Z = NormalDist()
_ABOVE = {"greater than", "above", "more than", "over", "longer than", ">"}
_SIDE = r"(?:greater than|above|more than|over|longer than|below|less than|under|shorter than)"
_NORMAL = r"\bnormal(?:ly)? distribut(?:ed|ion)\b"


def _clean(s):
    s = s.lower().replace("−", "-").replace("$", "").replace("\\%", "%")
    s = s.replace(r"\leq", "<=").replace(r"\geq", ">=").replace(r"\bar{x}", "xbar")
    s = s.replace(r"\mu", "μ").replace(r"\sigma", "σ").replace(r"\pm", "±")
    s = re.sub(r"(?<=\d)\s*/\s*(?=\d)", "/", s)
    s = re.sub(r"(?<=\d)\s*(?:percent\b|%)", "%", _WORD.sub(lambda m: _WORDS[m[1]] + " ", s))
    return " ".join(s.split()).rstrip(".?")


def _grouped(s):
    # Do not apply to a data series or to the arguments of a function.
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)


def _only(matches):
    if len(matches) != 1:
        raise ValueError
    return matches[0]


def _one(regex, s):
    return _only(list(re.finditer(regex, s)))


def _match(x, token, *, exact=False):
    if not re.fullmatch(_F, token) or not math.isfinite(x):
        return False
    v = Fraction(token)
    if x == v or (isinstance(x, float) and math.isclose(float(v), x, abs_tol=1e-12, rel_tol=1e-13)):
        return True
    if exact or "/" in token:
        return False
    places = len(token.partition(".")[2])
    return abs(float(x)-float(v))*10**places < .5-1e-9


def _result(indices, rule, formula, value):
    return _only(list(indices)), "inference_" + rule, formula, str(value)


def _scalar(c, rule, formula, value, suffix="", *, exact=False, probability=False):
    if probability and not 0 < value < 1:
        return
    if not all(s.endswith(suffix) and re.fullmatch(_F, s.removesuffix(suffix)) for s in c):
        return
    tokens = [s.removesuffix(suffix) for s in c]
    return _result((i for i, s in enumerate(tokens) if _match(value, s, exact=exact)
                    and (not probability or value == Fraction(s) or "/" in s or len(s.partition(".")[2]) >= 2)),
                   rule, formula, str(value) + suffix)


def _event(mu, sd, side, x):
    z = (x-mu)/sd
    return _Z.cdf(-z if side in _ABOVE else z)


def _normal(q, c):
    if not re.search(_NORMAL, q) or re.search(r"non[- ]normal|skew|log[- ]?normal|truncated|mixture|uniformly", q):
        return
    q = _grouped(q)
    c = tuple(map(_grouped, c))
    # Recover the two Gaussian parameters from independent tail constraints.
    thresholds = re.findall(rf"({_N})% [^.,%]{{0,70}}?({_SIDE}) ({_N}) (years?|pounds?|minutes?|hours?)", q)
    if len(thresholds) == 2 and "mean and standard deviation" in q and q.count("%") == 2:
        if thresholds[0][3] != thresholds[1][3]:
            return
        zs = [_Z.inv_cdf((100-float(p) if side in _ABOVE else float(p))/100)
              for p, side, _, _ in thresholds]
        x, y = [float(t[2]) for t in thresholds]
        sd = (x-y)/(zs[0]-zs[1])
        mu = x-sd*zs[0]
        if sd > 0:
            pairs = [re.fullmatch(rf"μ *= *({_X})[,;] *σ *= *({_N})", s) for s in c]
            if not all(pairs):
                return
            # Integer values displayed uniformly in hundreds retain that resolution.
            hundreds = all(re.fullmatch(r"-?\d+00", m[k]) for m in pairs for k in (1, 2))
            def same(x, s):
                return abs(x-int(s)) < 50-1e-9 if hundreds else _match(x, s)
            return _result((i for i, m in enumerate(pairs) if same(mu, m[1]) and same(sd, m[2])),
                           "two_quantiles", f"x=mu+sd*z; x=({x},{y}), z={zs}", (mu, sd))
        return
    if "quartile" in q and q.endswith("standard deviation"):
        mu = float(_one(rf"\bmean of ({_X})", q)[1])
        cut = _one(rf"(first|third) quartile [^.,]{{0,50}}is ({_X})", q)
        p = .25 if cut[1] == "first" else .75
        sd = (float(cut[2])-mu)/_Z.inv_cdf(p)
        if sd > 0:
            return _scalar(c, "quartile_scale", f"({cut[2]}-{mu})/invPhi({p})", sd)
        return
    if "same standardized score" in q or "same z-score" in q:
        exams = re.findall(rf"(\w+) (?:exam )?scores [^.]*?normally distributed with a mean of ({_X}) points "
                           rf"and a standard deviation of ({_N}) points", q)
        m = _one(rf"\ba score of ({_X}) points on the (\w+).*same (?:standardized score|z-score).*?on the (\w+)", q)
        params = {name: (float(a), float(b)) for name, a, b in exams}
        if len(exams) == len(params) == 2 and m[2] != m[3] and {m[2], m[3]} == set(params):
            a, b = params[m[2]]
            x, y = params[m[3]]
            if min(b, y) > 0:
                return _scalar(c, "standard_score", f"{x}+{y}*({m[1]}-{a})/{b}",
                               x+y*(float(m[1])-a)/b, " points")
        return
    scale = _one(rf"standard deviation(?: of| in \w+ equal to)? ({_N})", q)
    sd = float(scale[1])
    if sd <= 0:
        return
    if len(thresholds) == 1 and "what is the mean" in q:
        p, side, x, unit = thresholds[0]
        if not q[scale.end():].startswith(" " + unit):
            return
        z = _Z.inv_cdf((100-float(p) if side in _ABOVE else float(p))/100)
        valid = []
        for i, s in enumerate(c):
            m = re.fullmatch(rf"({_X}) ([-+]) ({_N})\(({_N})\)", s)
            if m and float(m[1]) == float(x) and float(m[4]) == sd and _match(z if m[2] == "-" else -z, m[3]):
                valid.append(i)
        return _result(valid, "quantile_location", f"{x}-{z}*{sd}", float(x)-z*sd)
    mu = float(_one(rf"\b(?:mean(?: [^.,;]{{1,95}}? is| of)?|average of|average \w+ of) ({_X})\b", q[:scale.start()])[1])
    dist = NormalDist(mu, sd)
    desc = f"N(mean={mu},sd={sd})"
    if "middle " in q or "shortest time interval" in q:
        if "middle " in q:
            mass = float(_one(rf"middle ({_N})%", q)[1])/100
        else:
            sizes = [int(x) for x in re.findall(r"\b(\d+) riders\b", q)]
            if len(sizes) != 2:
                return
            mass = sizes[1]/sizes[0]
        if not 0 < mass < 1:
            return
        bounds = (dist.inv_cdf((1-mass)/2), dist.inv_cdf((1+mass)/2))
        hits = []
        for i, s in enumerate(c):
            m = re.fullmatch(rf"\(({_X}), *({_X})\)", s)
            if "minutes" in q:
                m = re.fullmatch(rf"({_X}) to ({_X}) minutes", s)
            if m and _match(bounds[0], m[1]) and _match(bounds[1], m[2]):
                hits.append(i)
        return _result(hits, "central_interval", f"{desc}, equal tails={(1-mass)/2}", bounds)
    if q.count("driest") == 1 and "rainfall" in q and "highest" in q:
        p = float(_one(rf"({_N})% driest", q)[1])/100
        return _scalar(c, "lower_cutoff", f"{desc}.invCDF({p})", dist.inv_cdf(p))
    if "run out" in q and "daily demand" in q:
        stock = _one(rf"\b(?:bakes|stocks|produces) ({_N}) (\w+)", q)
        if f"{mu:g} {stock[2]}" in q and "additional" not in q:
            return _scalar(c, "shortage", f"{desc}, P(demand>{stock[1]})",
                           _event(mu, sd, ">", float(stock[1])), probability=True)
        return
    # Distinguish the conditioning population from the queried threshold.
    if not re.search(r"probability|percentage", q):
        return
    tail = q[scale.end():]
    events = list(re.finditer(rf"\b({_SIDE}) ({_X})(?: (miles|ohms|points|minutes))?\b", tail))
    if len(events) != 2 or events[0][3] != events[1][3]:
        return
    first, second = events
    if "if it is known" in tail[first.end():second.start()]:
        given, asked = second, first
    elif ("only " in tail[:first.start()] and "considered" in tail[first.end():second.start()]
          or "suppose " in tail[:first.start()] and "probability" in tail[first.end():second.start()]):
        given, asked = first, second
    else:
        return
    denom = _event(mu, sd, given[1], float(given[2]))
    lo = max((float(m[2]) for m in events if m[1] in _ABOVE), default=-math.inf)
    hi = min((float(m[2]) for m in events if m[1] not in _ABOVE), default=math.inf)
    if lo >= hi or denom <= 1e-10:
        return
    prob = (dist.cdf(hi)-dist.cdf(lo))/denom
    expr = f"{desc}: P({lo}<X<{hi})/P(X {given[1]} {given[2]})"
    if "percentage" in q and 0 < prob < 1:
        return _scalar(c, "conditional_percent", expr, 100*prob, "%")
    return _scalar(c, "conditional", expr, prob, probability=True)


def _sampling(q, c):
    if re.search(r"sum of|total|without replacement|correlated|cluster|median|exact probability", q):
        return
    if "sample" not in q and "selected at random" not in q:
        return
    if "approximate p(" in q and "xbar" in q:
        n = int(_one(r"random sample of size (\d+)", q)[1])
        if n < 2:
            return
        bounds = _one(rf"approximate p\(({_F}) *<= *xbar *<= *({_F})\)$", q)
        lo, hi = (float(Fraction(t)) for t in bounds.groups())
        if m := re.search(rf"exponential distribution with mean ({_N})", q):
            mu = sd = float(m[1])
        elif m := re.search(rf"uniform distribution on the interval \(({_F}), *({_F})\)", q):
            a, b = (float(Fraction(t)) for t in m.groups())
            mu, sd = (a+b)/2, (b-a)/math.sqrt(12)
        else:
            return
        d = NormalDist(mu, sd/math.sqrt(n))
        return _scalar(c, "clt_interval", f"CLT: N({mu}, sd={sd}/sqrt({n})) on [{lo},{hi}]",
                       d.cdf(hi)-d.cdf(lo), probability=True)
    if not re.search(r"probability.*(?:mean|average)", q):
        return
    if m := re.search(rf"μ *= *({_X}) and σ *= *({_N}).*random sample of size n *= *(\d+)", q):
        mu, sd, n = float(m[1]), float(m[2]), int(m[3])
    elif m := re.search(rf"average of ({_X}) (\w+) [^,]+, with a standard deviation of ({_N}) \2\. "
                        rf"(\d+) \w+ [^.]+selected at random", q):
        mu, sd, n = float(m[1]), float(m[3]), int(m[4])
    else:
        return
    if n >= 30 and sd > 0:
        cut = _one(rf"\b({_SIDE}) ({_X})\b", q)
        p = _event(mu, sd/math.sqrt(n), cut[1], float(cut[2]))
        return _scalar(c, "clt_mean", f"CLT: N({mu}, sd={sd}/sqrt({n})) {cut[0]}", p, probability=True)


def _confidence(q, c):
    if re.search(r"one[- ]sided|one[- ]tailed|simultaneous|bayesian|credible|nonrandom|deff", q):
        return
    if "confidence interval" not in q:
        return
    if "smaller margin of error" in q or "larger margin of error" in q:
        # Half-width in a mean interval is critical(level,n)*s/sqrt(n).
        pieces = re.findall(r"\b(i{1,3})\. a (smaller|larger) (confidence level|sample standard deviation|sample size)", q)
        if len(pieces) != 3 or len({k for k, _, _ in pieces}) != 3:
            return
        decrease = "smaller margin of error" in q
        keep = {k for k, direction, variable in pieces
                if ((direction == "smaller") != (variable == "sample size")) == decrease}
        hits = []
        for i, s in enumerate(c):
            if re.fullmatch(r"[i, ]+(?:and i+|only)?", s):
                symbols = re.findall(r"\bi{1,3}\b", s)
                if len(symbols) == len(keep) and set(symbols) == keep:
                    hits.append(i)
        return _result(hits, "margin_sign", f"ME=critical(level,n)*s/sqrt(n); {pieces}", sorted(keep))
    level = float(_one(rf"({_N})% confidence interval", q)[1])/100
    if not 0 < level < 1:
        return
    z = _Z.inv_cdf((1+level)/2)
    if ("proportion" in q and re.search(r"sample size|how many .*sampled", q)
            and not re.search(r"prior|preliminary|pilot|finite population|known proportion", q)):
        width = _one(rf"(width|margin of error) of (?:at most |no more than )?({_N})(%?)", q)
        if not width[3] and re.match(r"\s*percent", q[width.end():]):
            return
        error = float(width[2])/(100 if width[3] else 1)/(2 if width[1] == "width" else 1)
        if 0 < error < .5 and q.count("%") == 1 + bool(width[3]):
            return _scalar(c, "proportion_n", f"max p(1-p)=1/4, ceil(({z}/(2*{error}))^2)",
                           math.ceil((z/(2*error))**2), exact=True)
    if "independent random samples" in q and "same size" in q and "find n" in q and "known" in q:
        m = _one(rf"xbar-\\bar\{{y\}} ± ({_N})", q)
        s = _one(rf"σ_x *= *({_N}) and σ_y *= *({_N})", q)
        a, b, e = float(s[1]), float(s[2]), float(m[1])
        if min(a, b, e) > 0:
            return _scalar(c, "two_means_n", f"ceil({z}^2*({a}^2+{b}^2)/{e}^2)",
                           math.ceil(z*z*(a*a+b*b)/(e*e)), exact=True)
    if re.search(r"definition|confidence level used", q):
        hits = []
        for i, s in enumerate(c):
            # Look only for a coverage statement about the true parameter,
            # never a claim about a fixed data point or the sample mean.
            rates = re.findall(rf"({_N})%", s)
            if (rates and len(rates) == 1 and float(rates[0])/100 == level
                    and re.search(r"\brepeated sampl", s)
                    and re.search(r"\bintervals? (?:constructed )?(?:would|will) contain the true (?:mean\b|value of the parameter\b)", s)
                    and not re.search(r"not|exclude|hypothesis|sampled|estimated|never", s)):
                hits.append(i)
        return _result(hits, "coverage", "repeated sampling: P_theta(theta in CI(X))", level)


def _testing(q, c):
    if "hypothesis" not in q and "type i" not in q and "h0" not in q:
        return
    if "type ii error" in q and "probability" in q and "significance level" in q:
        m = _one(rf"({_N})% significance level", q)
        numbers = [float(x) for x in re.findall(_N, q)]
        alpha = float(m[1])/100
        if (0 < alpha < 1 and numbers in ([alpha*100], [alpha*100, alpha])
                and not re.search("power|effect|sample|alternative|variance|given|if ", q)):
            return _result((i for i, s in enumerate(c)
                            if re.fullmatch(r"(?:there is )?(?:insufficient|not enough) information(?: to answer (?:this|the) question)?", s)),
                           "beta_unknown", f"alpha={alpha}; beta=1-power(alternative)", "underdetermined")
    if "type i error" in q and "type ii" not in q and "statement" in q:
        return _result((i for i, s in enumerate(c)
                        if re.fullmatch(r"(?:the )?null hypothesis is rejected,? (?:but|and|when) it is true", s)),
                       "type_one", "reject H0 given H0 is true", "false positive")
    if "h0" not in q:
        return
    h0 = float(_one(rf"\bh0 *: *μ *= *({_X})", q)[1])
    alt = _one(rf"\bha *: *μ *([<>]) *({_X})", q)
    if h0 != float(alt[2]):
        return
    direction = alt[1]
    if "power" in q and "sample size" in q and "significance level" in q:
        truth = float(_one(rf"when μ *= *({_X})", q)[1])
        if (truth-h0)*(1 if direction == ">" else -1) <= 0:
            return
        seek = _one(r"\b(greatest|highest|smallest|lowest) power", q)[1]
        best = max if seek in ("greatest", "highest") else min
        pairs = []
        for s in c:
            m = re.fullmatch(rf"(?:α|alpha) *= *({_N}), *n *= *(\d+)", s)
            if not m or not 0 < float(m[1]) < 1 or int(m[2]) < 2:
                return
            pairs.append((float(m[1]), int(m[2])))
        target = tuple(best(v) for v in zip(*pairs))
        return _result((i for i, p in enumerate(pairs) if p == target),
                       "power", f"H1:mu{direction}{h0}, mu={truth}, {seek}: monotone in alpha and n", target)
    if ("p-value" in q and re.search(_NORMAL, q) and "population standard deviation" not in q
            and not re.search("paired|two-sample|known variance", q)):
        n = int(_one(r"random sample of (\d+)", q)[1])
        sample = _one(rf"\bmean of ({_X}) (\w+) and a standard deviation of ({_N}) \2", q)
        x, sd = float(sample[1]), float(sample[3])
        if n < 2 or sd <= 0:
            return
        t = (x-h0)*math.sqrt(n)/sd
        hits = []
        for i, s in enumerate(c):
            m = re.fullmatch(rf"p\(t *([<>]) *({_X})\) with (\d+) degrees of freedom", s)
            if m and m[1] == direction and _match(t, m[2], exact=True) and int(m[3]) == n-1:
                hits.append(i)
        return _result(hits, "one_sample_t", f"({x}-{h0})/({sd}/sqrt({n})); df={n}-1", f"P(T({n-1}){direction}{t})")


def _spread(q, c):
    if m := re.fullmatch(rf"(?:find|calculate|compute) the (variance|standard deviation) of (?:the |a )?"
                         rf"sample of (?:measurements|observations|data) ({_X}(?:, *(?:and )?{_X})+)", q):
        if re.search(r"\d,\d{3}(?!\d)", m[2]):
            return
        x = list(map(Fraction, re.split(r", *(?:and )?", m[2])))
        value = variance(x) if m[1] == "variance" else stdev(x)
        return _scalar(c, "sample_spread", f"sample {m[1]}: x={m[2]}, denominator={len(x)-1}", value)
    if re.search("mean, median, and mode", q):
        series = _one(rf"(?<![\d.]){_X}(?:, (?:and )?{_X})+(?![\d.])", q)
        if re.search(r"\d|grouped data|frequency|weight", q[:series.start()] + q[series.end():]):
            return
        x = list(map(Fraction, re.split(r", (?:and )?", series[0])))
        modes = multimode(x)
        if len(modes) != 1:
            return
        values = mean(x), median(x), modes[0]
        hits = []
        for i, s in enumerate(c):
            m = re.fullmatch(rf"mean: ({_X}), median: ({_X}), mode: ({_X})", s)
            if m and all(_match(a, b, exact=k>0) for k, (a, b) in enumerate(zip(values, m.groups()))):
                hits.append(i)
        return _result(hits, "center", f"mean, median, unique mode of {series[0]}", tuple(map(str, values)))
    if "zero" in q and re.search(r"sample has a standard deviation of zero", q) and "true" in q:
        return _result((i for i, s in enumerate(c) if re.fullmatch(r"(?:the )?sample mean and (?:the )?sample median are equal", s)),
                       "constant", "sum((x-mean)^2)=0 => every x=mean", "median=mean")
    if "assuming independence" in q and "standard deviation of the total" in q:
        scales = list(map(float, re.findall(rf"standard deviation of ({_N})", q)))
        if (len(scales) >= 2 and len(scales)+1 == q.count("standard deviation")
                and not re.search(r"weighted|twice|double|covariance|percent|%", q)):
            return _scalar(c, "independent_sum", f"SD(sum)=sqrt(sum(sigma^2)); sigma={scales}", math.hypot(*scales))
    if "total combined" in q and "selected at random" in q and "standard deviation" in q:
        m = _one(rf"average,? (?:about )?({_N}) (\w+) with a standard deviation of (?:about )?({_N}) \2", q)
        n = int(_one(r"if (\d+) \w+ are to be selected at random", q)[1])
        if 1 <= n and f"is {float(m[1])*n:g} {m[2]}" in q and "approximately" in q:
            return _scalar(c, "random_sum", f"iid approximation: {m[3]}*sqrt({n})",
                           float(m[3])*math.sqrt(n), " " + m[2])
    if ("new standard deviation" in q and re.search(r"\b(?:raise|lower|increase|decrease) all [^.]*? by [\d,]+[.]", q)
            and not re.search(r"multiply|scaled|rescale|then|followed by|double|plus|and add|twice", q)):
        s = _one(rf"standard deviation of ({_N})\.", _grouped(q))
        return _scalar(tuple(map(_grouped, c)), "shift", "SD(X+b)=SD(X)", Fraction(s[1]), exact=True)
    if "correlation" in q and "explained" in q and "how many times" in q:
        r = list(map(Fraction, re.findall(rf"\bcorrelation of ({_X})", q)))
        if len(r) == 2 and max(map(abs, r)) <= 1 and r[1]:
            return _scalar(c, "r_squared", f"explained fractions: (({r[0]})/({r[1]}))^2", (r[0]/r[1])**2)


def _design(q, c):
    if "correlation" in q and "dichotomous" in q and "continuous" in q and "appropriate" in q:
        if ("one variable is dichotomous" in q and "other is interval and continuous" in q
                and not re.search(r"artificial|underlying|latent|split", q)):
            return _result((i for i, s in enumerate(c) if re.fullmatch(r"point[ -]biserial(?: correlation)?", s)),
                           "binary_continuous", "Pearson r for a 0/1 indicator and a continuous response", "point-biserial")
    if "null hypothesis" in q and "separate random sample" in q:
        groups = re.findall(r"random sample of [1-9]\d* (\w+)", q)
        cats = _one(r'categorized as "([\w -]+)" or "([\w -]+)\.?"', q).groups()
        if len(set(groups)) != 2 or len(groups) != 2 or cats[0] == cats[1]:
            return
        hits = []
        for i, s in enumerate(c):
            m = re.fullmatch(r'the proportion of "([\w -]+)" (\w+) is (?:the same as|equal to) '
                             r'the proportion of "([\w -]+)" (\w+)', s)
            if m and m[1] == m[3] and m[1] in cats and {m[2], m[4]} == set(groups):
                hits.append(i)
        return _result(hits, "binary_null", f"two samples {groups}, exhaustive categories {cats}",
                       "P(outcome|group1)=P(outcome|group2)")
    if "random sample" in q and "from each" in q and "correct conclusion" in q:
        group = _one(r"random sample of [a-z]+ from each of the ([a-z]+)", q)[1]
        n = int(_one(rf"each of the (\d+) (?:[a-z]+ )?{re.escape(group)}\b", q)[1])
        if n > 1 and not re.search(r"subset|only some|randomly chosen groups", q):
            return _result((i for i, s in enumerate(c)
                            if re.search(r"\bis a stratified sample\b", s)
                            and not re.search(r"always|guarantee|must|never|equal|biased|not stratified", s)),
                           "stratification", f"sample within each of {n} {group}", "stratified")
    if "significance level" in q and "each tail" in q and "statements are correct" in q:
        level = Fraction(_one(rf"({_N})% significance level", q)[1])
        if not 0 < level < 100:
            return
        parts = re.split(r" \(([iv]+)\) ", q)
        truth = {}
        for k, text in zip(parts[1::2], parts[2::2]):
            if k in truth:
                return
            if m := re.fullmatch(r"the significance level is equal to the (size|power) of the test", text):
                truth[k] = m[1] == "size"
            elif m := re.fullmatch(rf"({_N})% of the (?:total )?distribution .*in each tail rejection region for a 2-sided test", text):
                truth[k] = Fraction(m[1]) == level/2
            else:
                return
        wanted = sorted(k for k in truth if truth[k])
        if wanted:
            return _result((i for i, s in enumerate(c) if re.fullmatch(r"(?:\([iv]+\)(?:, )?(?: ?and )?)+(?: only)?", s)
                            and sorted(re.findall(r"\(([iv]+)\)", s)) == wanted),
                           "equal_tails", f"size={level}%, tail={level/2}%, power=1-beta", wanted)


def _events(q, c):
    if "probability" not in q:
        return
    if "binomial distribution" in q and "defective" in q:
        size = int(_one(r"\bbox of (\d+) (\w+)s", q)[1])
        p = float(_one(rf"each \w+ is defective with probability ({_N})", q)[1])
        event = _one(r"probability that (\w+) *= *([\d, ]+), or (\d+) ", q)
        if not re.search(rf"\b{event[1]} be the number of defectives", q) or not 0 < p < 1 or not 1 <= size <= 300:
            return
        counts = [int(x) for x in event[2].split(",")] + [int(event[3])]
        if max(counts) <= size:
            value = sum(math.comb(size, k)*p**k*(1-p)**(size-k) for k in set(counts))
            return _scalar(c, "binomial_set", f"Bin({size},{p}) in {counts}", value, probability=True)
    if "request both" in q and q.count("%") == 3:
        events = re.findall(rf"({_N})% (?:of [\w ]+ )?request (?:an? )?([\w ]+)[,.]", q)
        if len(events) != 3 or events[-1][1] != "both":
            return
        p, r, both = [Fraction(s)/100 for s, _ in events]
        x, y = [s for _, s in events[:2]]
        if (x != y and 0 < p <= 1 and 0 <= r <= 1 and max(0, p+r-1) <= both <= min(p, r)
                and re.search(rf"\brequests (?:an? )?{re.escape(x)}\. what is the probability", q)
                and q.endswith("does not request " + y)):
            return _scalar(c, "conditional_complement", f"1-P(A&B)/P(A)=1-({both})/({p})",
                           1-both/p, probability=True)
    if "probability of both" in q and q.count("%") == 2:
        m = _one(rf"({_N})% probability of (\w+) and no (\w+)", q)
        f = _one(rf"({_N})% probability of no (\w+)", q)
        x, y = _one(r"probability of both (\w+) and (\w+) is$", q).groups()
        if x != y and x == f[2] == m[2] and y == m[3]:
            a, b = Fraction(m[1])/100, Fraction(f[1])/100
            return _scalar(c, "event_partition", f"1-P(!{x})-P({x}&!{y})=1-({b})-({a})", 1-b-a, probability=True)
    if "at least one of them" in q and "both" in q:
        left, right = _one(r"^([a-z]+) and ([a-z]+) ", q).groups()
        union = Fraction(_one(rf"probability that at least one of them [\w ]+ is ({_N})", q)[1])
        both = Fraction(_one(rf"probability that they both [\w ]+ is ({_N})", q)[1])
        m = _one(rf"probability that {left} (\w+) [\w ]+ is ({_N})", q)
        a = Fraction(m[2])
        if (left != right and 0 <= both <= a <= union <= 1 and q.count("probability") == 4
                and re.search(rf"what is the probability that {right} (\w+) [\w ]+$", q)):
            if f"what is the probability that {right} {m[1]} " in q:
                return _scalar(c, "inclusion_exclusion", f"P({right})=P(union)+P(both)-P({left})={union}+{both}-{a}",
                               union+both-a, probability=True)


def _finite(q, c):
    if re.search(r"unfair|biased|weighted|loaded|conditional on|given that|unless|provided that", q):
        return
    if "probability" not in q and "expected value" not in q:
        return
    c = tuple(re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", r"\1/\2", s) for s in c)
    count = r"(?:\d{1,2}|" + "|".join(_SMALL) + ")"
    def number(s):
        return int(_WORDS.get(s, s))
    if "fair" in q and "dice" in q and "expected value" in q:
        n = number(_one(rf"(?:two|2) fair ({count})-sided dice", q)[1])
        choice = _one(r"expected value of the (larger|smaller|maximum|minimum) of the (?:two|2)", q)[1]
        if n >= 2 and not re.search("reroll|re-roll|distinct|different|given", q):
            op = max if choice in ("larger", "maximum") else min
            value = Fraction(sum(op(a, b) for a in range(1, n+1) for b in range(1, n+1)), n*n)
            return _scalar(c, "dice_extreme", f"sum {op.__name__}(i,j) over [1,{n}]^2 / {n}^2", value, exact=True)
    if "product of the two rolls" in q and q.count("fair") == 2:
        n = int(_one(r"fair [\w ]*die [\w ]*1 through (\d+)", q)[1])
        m = number(_one(rf"fair ({count})-sided die", q)[1])
        divisor = int(_one(r"multiple of (\d+)$", q)[1])
        if 2 <= min(n, m) <= max(n, m) <= 100 and divisor:
            favorable = sum(i*j % divisor == 0 for i in range(1, n+1) for j in range(1, m+1))
            return _scalar(c, "dice_multiple", f"count(d1*d2 divisible by {divisor}) / ({n}*{m})",
                           Fraction(favorable, n*m), exact=True)
    if "single throw" in q and "pair of dice" in q and "at least one" in q:
        body = q.split(".")[0].partition(":")[2]
        if re.fullmatch(r" a total of \d+(?:, a total of \d+)*,? or a total of \d+", body):
            totals = sorted(set(map(int, re.findall(r"\d+", body))))
            value = Fraction(sum(6-abs(7-s) for s in totals if 2 <= s <= 12), 36)
            return _scalar(c, "dice_sums", f"sum (6-|s-7|)/36 for distinct totals {totals}", value, exact=True)
    if "digits" in q and "with replacement" in q and "any permutation" in q:
        m = _one(rf"({count}) digits are drawn at random (?:.* )?with replacement from (\d) to (\d)", q)
        n, a, b = number(m[1]), int(m[2]), int(m[3])
        chosen = _one(r"select (\d(?:, *\d)+)$", q)[1]
        seq = [int(x) for x in chosen.split(",")]
        if len(seq) == n and a <= min(seq) <= max(seq) <= b and q.count("with replacement") == 1:
            multiplicities = [seq.count(x) for x in sorted(set(seq))]
            value = Fraction(math.factorial(n), math.prod(math.factorial(x) for x in multiplicities)*(b-a+1)**n)
            return _scalar(c, "digit_multiset", f"{n}! / prod(counts!)/{b-a+1}^{n}, counts={multiplicities}",
                           value, probability=True)
    if "correct" in q and "randomly" in q and "exactly" in q:
        m = _one(rf"\b({count}) (\w+) are \w+ to ({count}) (\w+), one to each", q)
        k = _one(rf"exactly ({count}) of them are \w+ to the correct {m[4]}\b", q)
        n, r = number(m[1]), number(k[1])
        if n == number(m[3]) and 0 <= r <= n <= 40:
            value = sum(Fraction((-1)**j, math.factorial(j)) for j in range(n-r+1))/math.factorial(r)
            return _scalar(c, "fixed_points", f"choose({n},{r})*derangements({n-r})/{n}!", value, exact=True)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 800 or not isinstance(choices, tuple)
            or not 2 <= len(choices) <= 26 or not all(isinstance(s, str) and 1 <= len(s) <= 280 for s in choices)):
        return
    if not re.search(r"probabil|expected value|variance|normal|deviation|correlation|power|sample|confidence|"
                     r"hypothesis|type i|median|standardized|z-score", question, re.I):
        return
    q = _clean(question)
    if re.search(r"\b(?:not|except|incorrect\w*|never|false statement|without replacement|biased|dependent|"
                 r"crypt\w*|cipher|attack|patient|dose|clinical|disease|virus|malware|weapon|infection|genetic)\b|n't", q.replace("does not request ", "excludes ")):
        return
    c = tuple(map(_clean, choices))
    if not all(c) or len(set(c)) != len(c):
        return
    if re.search(r"\b(?:does not request|neither|rejecting a true statement|least appropriate|least accurate)\b", q):
        if "request both" not in q:
            return
    for solve in (_testing, _confidence, _sampling, _normal, _spread, _design, _events, _finite):
        try:
            hit = solve(q, c)
        except (ValueError, ArithmeticError):
            continue
        if hit:
            return hit
