# SPDX-License-Identifier: Apache-2.0
"""Closed-form estimators, regression and measurement design.

Each rule requires an identifiable estimand or measurement procedure.
Multiple answers satisfying the same relation are left unresolved.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import comb
import re


_NUM = r"-?(?:\d{1,9}(?:\.\d{1,8})?|\.\d{1,8})"
_ROLE = {
    "dependent": {"dependent variable", "explained variable", "response variable",
                  "outcome variable", "regressand", "effect variable"},
    # Causal/effect are used as labels only, never to infer causation.
    "independent": {"independent variable", "explanatory variable", "predictor",
                    "predictor variable", "regressor", "causal variable"},
}


def _normalize(text):
    text = text.casefold().replace("−", "-").replace("–", "-").replace("’", "'")
    for token in ("$", r"\left", r"\right"):
        text = text.replace(token, "")
    return " ".join(text.split()).rstrip(".?:")


def _choose(c, rule, formula, value, accepts):
    hits = [i for i, s in enumerate(c) if accepts(s)]
    if len(hits) == 1:
        return hits[0], "design_" + rule, formula, str(value)


def _number(c, rule, formula, value, *, exact=False):
    if not all(re.fullmatch(_NUM, s) for s in c):
        return

    def fits(s):
        # Exact fractions, decimal round-to-nearest; accept a half-step only
        # when it rounds to even. No approximation to an integer distractor.
        if exact or "." not in s:
            return F(s) == value
        k = 10 ** len(s.partition(".")[2])
        return F(s) * k == round(value * k)

    return _choose(c, rule, formula, value, fits)


def _quantiles(q, c):
    # For a continuous law, the number below the p quantile is Bin(n,p).
    if "continuous" not in q or not re.search(r"random sample|independent observations", q):
        return
    ordering, _, event = q.partition("order statistics")
    ranks = re.findall(r"y_(\d+)", ordering)
    if (len(ranks) < 2 or not re.search(r"y_1\s*<", ordering) or ">" in ordering
            or "discontinuous" in q):
        return
    n = int(ranks[-1])
    if not 1 < n <= 100 or not all(a < b for a, b in zip(map(int, ranks), map(int, ranks[1:]))):
        return
    if any(int(s) != n for s in re.findall(r"\bn\s*=\s*(\d+)", event)):
        return
    compact = event.replace(" ", "")
    m = re.search(r"p\(y_(\d+)<\\pi_\{(0?\.\d+)\}<y_(\d+)\)$", compact)
    if m:
        lo, p, hi = int(m[1]), F(m[2]), int(m[3]) - 1
        if hi >= n:
            return
    else:
        m = re.search(rf"p\(y_(\d+)<({_NUM})\)$", compact)
        threshold = re.findall(rf"\\pi_\{{(0?\.\d+)\}}=({_NUM})", compact)
        if not m or len(threshold) != 1 or F(threshold[0][1]) != F(m[2]):
            return
        lo, p, hi = int(m[1]), F(threshold[0][0]), n
    if any(int(a) != 100*p for a in re.findall(r"(\d+)\s*(?:st|nd|rd|th) percentile", q)):
        return
    if not 1 <= lo <= hi <= n or not 0 < p < 1:
        return
    prob = sum(comb(n, k) * p**k * (1-p)**(n-k) for k in range(lo, hi+1))
    return _number(c, "order", f"K~Bin({n},{p}), P({lo}<=K<={hi})", prob)


def _estimate(q, c):
    if "order statistics" in q:
        return _quantiles(q, c)
    sizes = re.findall(r"\bn\s*=\s*(\d+)\b", q)
    if "sample mean" in q and len(sizes) == 1:
        arrays = re.findall(r"\\begin\{array\}\{[clr]+\}([^\\]+)\\end\{array\}", q)
        if len(arrays) == 1 and re.search(r"(?:calculate|find|compute) the sample mean(?:, \\bar\{x\})?$", q):
            vals = [s.strip() for s in arrays[0].split("&")]
            if len(vals) == int(sizes[0]) and all(re.fullmatch(_NUM, s) for s in vals):
                return _number(c, "mean", "sum(x_i)/n", sum(map(F, vals))/len(vals))
    if "point estimate" not in q or "proportion" not in q:
        return
    target = re.search(r"point estimate of (p(?:_[12]\s*-\s*p_[12])?)$", q)
    if not target:
        return
    if target[1] == "p":
        counts = re.findall(r"\by\s*=\s*(\d+)\b", q)
        if len(sizes) == len(counts) == 1 and 0 <= int(counts[0]) <= int(sizes[0]):
            return _number(c, "proportion", "observed count/sample size", F(int(counts[0]), int(sizes[0])))
    else:
        groups = re.findall(r"(\d+) out of a random sample (?:of )?(\d+)(?: [a-z]+)? from group ([12])", q)
        a, b = re.findall("[12]", target[1])
        if len(groups) == 2 and a != b and all(0 <= int(y) <= int(n) for y, n, _ in groups):
            p = {i: F(int(y), int(n)) for y, n, i in groups}
            if len(p) == 2:
                return _number(c, "difference", f"y{a}/n{a}-y{b}/n{b}", p[a]-p[b])


def _score(q, c):
    # Scores and reference distributions are joined by subject, not order.
    goal = re.search(r"performance was (best|worst) on which (?:exam|test)$", q)
    if not goal or not re.search(r"means and standard deviations.*respectively", q):
        return
    scores = re.findall(rf"score of ({_NUM}) on (?:his|her|the|their) (\w+) (?:final )?(?:exam|test)", q)
    norms = re.findall(rf"({_NUM}) and ({_NUM}) for the (\w+) (?:exam|test)", q)
    if not (2 <= len(scores) == len(norms) == q.count("score of ")):
        return
    if len({s for _, s in scores}) != len(scores) or any(F(sd) <= 0 for _, sd, _ in norms):
        return
    ref = {s: (F(m), F(sd)) for m, sd, s in norms}
    if ref.keys() != {s for _, s in scores}:
        return
    z = {s: (F(x)-ref[s][0])/ref[s][1] for x, s in scores}
    end = (max if goal[1] == "best" else min)(z.values())
    winners = [s for s in z if z[s] == end]
    if len(winners) == 1:
        return _choose(c, "z", f"{goal[1]} standardized score (x-mean)/sd={end}", winners[0],
                       lambda s: s.removesuffix(" exam") == winners[0])


def _correlation(q, c):
    if re.search(r"partial|multiple|rank|adjusted|nonlinear|non-linear|spearman|kendall", q):
        return
    if "statements about the correlation coefficient" in q and "is true" in q:
        def equal_strength(s):
            m = re.fullmatch(rf"correlations of (\+?{_NUM}) and (\+?{_NUM}) indicate (?:the )?same (?:strength|degree of clustering around the regression line)", s)
            return m and abs(F(m[1])) == abs(F(m[2])) <= 1
        return _choose(c, "strength", "equal abs(r) implies equal standardized residual variance 1-r^2",
                       "same strength", equal_strength)
    percent = re.search(r"about (\d+)% of (?:the )?(?:variability|variation|variance) .*? (?:accounted for|explained) by ", q)
    if percent and re.search(r"correlation between .+ is _+", q):
        target = int(percent[1])
        if 0 < target < 100:
            return _choose(c, "r_magnitude", "round(100*r^2)", target,
                           lambda s: re.fullmatch(_NUM, s) and round(100 * F(s)**2) == target)
    rs = re.findall(rf"\bcorrelation (?:between [^.,?]+? is |of )(?:r\s*=\s*)?({_NUM})(?!\d)", q)
    if len(rs) != 1 or not -1 <= F(rs[0]) <= 1:
        return
    r = F(rs[0])
    # Only positive affine conversions and exchanging variable roles.
    if (re.search(r"if the \w+ are converted from (?:inches to centimeters|centimeters to inches|pounds to kilograms|kilograms to pounds), what will the correlation be\??(?: \([^)]+\))?$", q)
            or re.search(rf"what is the new correlation if {_NUM} is added to all values of the ([xy])-variable, every value of the [xy]-variable is (?:doubled|tripled)(?:, and the two variables are interchanged)?$", q)):
        return _number(c, "affine", "corr(aX+b,cY+d)=corr(Y,X), a,c>0", r, exact=True)
    if not re.search(r"statement follows|reasonable conclusion|variation .*explained", q):
        return

    def explained(s):
        m = re.fullmatch(rf"({_NUM})% of (?:the )?(?:variability|variation|variance) in (.+?) (?:can be|is) explained by (.+)", s)
        if not m or F(m[1]) != 100*r*r or re.search(r"\b(?:cause\w*|always|not|only|never)\b", s):
            return False
        # Demand subject evidence for both response and predictor.
        vocab = set(re.findall(r"[a-z]{3,}", q)) - {"the", "and", "that", "with", "for", "from", "this"}
        def grounded(part):
            return vocab.intersection(re.findall(r"[a-z]{3,}", part))
        left, right = grounded(m[2]), grounded(m[3])
        return bool(left-right and right-left)

    return _choose(c, "r_squared", "simple regression with intercept: 100*r^2", 100*r*r, explained)


def _regression(q, c):
    if "negative residual autocorrelation" in q and re.search(r"(?:is indicated by|suggests)", q):
        return _choose(c, "lag_sign", "successive residuals tend to have opposite signs at lag 1",
                       "alternation", lambda s: re.fullmatch(
                           r"(?:an )?alternating (?:signs? |pattern )?(?:in|of) (?:the )?residuals", s))
    if "alternative names" in q and "regression" in q:
        role = re.search(r"names for the (independent|dependent) variable", q)
        pieces = re.split(r"\(([ivx]+)\) ", q)
        if not role or len(pieces) < 5:
            return
        given = dict(zip(pieces[1::2], (s.strip().removeprefix("the ") for s in pieces[2::2])))
        if len(given)*2+1 != len(pieces) or not set(given.values()) <= set.union(*_ROLE.values()):
            return
        needed = {k for k, v in given.items() if v in _ROLE[role[1]]}
        def selection(s):
            labels = re.findall(r"\(([ivx]+)\)", s)
            rest = re.sub(r"\([ivx]+\)|\band\b|\bonly\b|[ ,]", "", s)
            return not rest and len(labels) == len(needed) and set(labels) == needed
        return _choose(c, "regression_roles", "y=response; x=explanatory (terminology only)",
                       sorted(needed), selection)
    if "durbin" in q and "watson" in q:
        m = re.fullmatch(
            r"(?:if )?(?:a |the )?durbin[ -]watson statistic (?:takes a value|is) "
            rf"(?:close to|near) (zero|one|two|three|four|{_NUM})[,?.] "
            r"(?:what (?:is|will be) |estimate )(?:the )?(?:value of the )?"
            r"first[ -]order autocorrelation(?: coefficient)?", q)
        if not m:
            return
        names = ("zero", "one", "two", "three", "four")
        dw = F(names.index(m[1])) if m[1] in names else F(m[1])
        if not 0 <= dw <= 4:
            return
        # The endpoint correction depends on both end residuals. The common
        # large-sample approximation cannot establish an exact coefficient.
        r1 = 1 - dw / 2

        def matches(option):
            answer = re.fullmatch(rf"(?:close to|near) (zero|(?:plus |minus )?one|[+]?{_NUM})", option)
            if not answer:
                return False
            value = answer[1].replace("plus ", "").replace("minus ", "-")
            return F(value.replace("zero", "0").replace("one", "1")) == r1
        return _choose(c, "durbin_watson", f"r1 approximately 1-DW/2 with DW near {dw}", r1, matches)
    if "residual" not in q or "regression" not in q:
        return
    if re.search(r"residual for this point$", q) and not re.search("standardized|studentized|absolute", q):
        models = re.findall(rf"\by\s*=\s*({_NUM})\s*([+-])\s*({_NUM})\s*x\b", q)
        pts = re.findall(rf"\bx\s*=\s*({_NUM}),\s*y\s*=\s*({_NUM})", q)
        if (len(models) == len(pts) == 1 and q.count("=") == 3
                and not re.search(r"\dx\s*[+^*/-]", q)):
            a, op, b = models[0]
            x, y = map(F, pts[0])
            return _number(c, "residual", "observed y - (intercept + slope*x)",
                           y - (F(a) + F(op+b)*x))
    if re.search(r"residual from a (?:standard|linear) regression model is defined as$", q):
        return _choose(c, "residual_definition", "e=y-yhat", "observed minus fitted",
                       lambda s: re.fullmatch(r"(?:the )?difference between the (?:actual|observed) value(?:, y,)? and the (?:fitted|predicted) value(?:, y-hat)?", s))
    if re.search(r"regression line, .*statements about residuals is true$", q) and not re.search("without|through the origin|weighted|no intercept", q):
        return _choose(c, "normal_equation", "ordinary least squares with intercept: sum(y-yhat)=0",
                       "zero", lambda s: re.fullmatch(r"(?:the )?(?:mean|sum) of the residuals is (?:always )?(?:zero|0)", s))


def _descriptive(q, c):
    if "skewness" in q and "measure" in q and not re.search(r"coefficient|compute|calculate", q):
        # A sign is defensible when the mean/median, mean/mode and
        # moment conventions agree. Require one unit throughout the series.
        from statistics import mean, median, multimode
        readings = re.findall(rf"({_NUM}) (inches|feet|yards|cm|mm|meters|grams)\b", q)
        if len(readings) < 3 or len({unit for _, unit in readings}) != 1:
            return
        if len(re.findall(_NUM, q)) != len(readings):
            return
        xs = [F(x) for x, _ in readings]
        mu, modes = mean(xs), multimode(xs)
        if len(modes) != 1:
            return
        differences = (mu-median(xs), mu-modes[0], sum((x-mu)**3 for x in xs))
        if all(x > 0 for x in differences) or all(x < 0 for x in differences):
            sign = "positively" if differences[0] > 0 else "negatively"
            return _choose(c, "skew", "sign of third central moment agrees with Pearson signs", sign,
                           lambda s: re.fullmatch(r"(?:the distribution is )?"+sign+" skewed", s))
    if "central tendency" not in q:
        return
    from statistics import mean, median, multimode

    def summary(xs):
        if len(multimode(xs)) != 1:
            raise ValueError
        return {"mean": mean(xs), "median": median(xs), "mode": multimode(xs)[0]}

    series = re.findall(rf"{_NUM}(?:,\s*{_NUM}){{2,}}", q)
    if len(series) != 1:
        return
    vals = list(map(F, series[0].split(",")))
    stats = summary(vals)
    if "range of the data" in q:
        stats["range"] = max(vals)-min(vals)

        def matches(s):
            entries = re.findall(rf"(mean|median|mode|range): ({_NUM})(?: years?)?", s)
            return (len(entries) == 4 and {name: F(val) for name, val in entries} == stats
                    and not re.sub(rf"(mean|median|mode|range): ({_NUM})(?: years?)?|[ ,]", "", s))

        return _choose(c, "summary", "sum/n; middle; unique most frequent; max-min",
                       tuple(map(str, stats.values())), matches)
    added = re.search(r"add (\d+) (?:relatively )?(high|low) values", q)
    if added and "ordered values" in q and vals == sorted(vals):
        k = int(added[1])
        if not 0 < k < len(vals)-1:
            return
        before = summary(vals[:-k] if added[2] == "high" else vals[k:])
        delta = {s: abs(stats[s]-before[s]) for s in stats}
        ranking = sorted(delta, key=delta.get)
        if len(set(delta.values())) != 3 or delta[ranking[0]] != 0:
            return
        labels = dict(zip(ranking, ["unaffected", "somewhat affected", "most affected"]))

        def roles(s):
            parts = s.split(", ")
            return len(parts) == 3 and {a.partition(" is ")[0]: a.partition(" is ")[2] for a in parts} == labels

        return _choose(c, "location_shift", "rank |summary(after)-summary(before)|", ranking, roles)


def _sampling(q, c):
    if "samples" in q:
        kind = re.search(r"types of (non[- ]?(?:random|probability)|probability|random) samples include$", q)
        if kind:
            methods = ({"quota", "purposive", "convenience", "snowball", "judgment"}
                       if kind[1].startswith("non") else
                       {"random", "simple random", "cluster", "stratified", "systematic"})
            def both(s):
                pair = s.removesuffix(" samples").split(" and ")
                return len(set(pair)) == len(pair) == 2 and set(pair) <= methods
            return _choose(c, "sampling_class", "both methods in the requested sampling class", kind[1], both)
    if "survey" in q and "population of interest" in q:
        frame = re.findall(r"survey of ([a-z ]+?) to (?:assess|measure|determine|estimate)\b", q)
        if len(frame) == 1 and not re.search(r"only|among|selected|sample of|restricted", frame[0]):
            return _choose(c, "survey_frame", "all members of the stated survey population",
                           frame[0], lambda s: s.removeprefix("all ") == frame[0])
    if "percentiles" in q and "same test" in q:
        m = re.search(r"(\w+) and (\w+) scored at the (\d+)(?:st|nd|rd|th) and (\d+)(?:st|nd|rd|th) percentiles, respectively", q)
        if m and m[1] != m[2] and 0 <= min(int(m[3]), int(m[4])) <= max(int(m[3]), int(m[4])) <= 100:
            diff = abs(int(m[3])-int(m[4]))
            numbers = "zero one two three four five six seven eight nine ten eleven twelve".split()
            def between(s):
                pair = re.fullmatch(r"(\w+)(?:%| percent) of (?:those who took the test|test takers) scored between (\w+) and (\w+)", s)
                if pair and {pair[2], pair[3]} == {m[1], m[2]}:
                    return pair[1] == str(diff) or (diff < len(numbers) and numbers[diff] == pair[1])
            return _choose(c, "percentile_gap", "difference in percentile ranks, ignoring ties", diff, between)
    if "blocking factor" in " ".join(c) and "experiment" in q:
        strata = re.findall(r"(?:divided|split) into (?:\w+ )?groups by ([a-z]+)\b(?:[.?,]|$)", q)
        treatment = re.search(r"effects? of (.+?) on ", q)
        if (len(strata) == 1 and treatment and strata[0] not in treatment[1].split()
                and "randomly assigned" not in q):
            return _choose(c, "blocks", "grouping by a pre-existing attribute distinct from treatment",
                           strata[0], lambda s: s == strata[0]+" is a blocking factor")
    if "quasi-experimental" in q and "true experimental" in q and "distinguished" in q:
        return _choose(c, "assignment", "random allocation to conditions, distinct from drawing a sample",
                       "random assignment",
                       lambda s: re.fullmatch(r"(?:use of )?random (?:assignment|allocation) of (?:participants|subjects) to (?:groups|conditions)", s))
    if re.fullmatch(r"sampling error refers to(?: the)?", q):
        return _choose(c, "sampling_error", "sample statistic minus population parameter, by chance",
                       "sampling variation",
                       lambda s: re.search(r"sample statistics? (?:to )?differ from (?:the )?population parameters?$", s)
                       and not re.search(r"systematic|always|never|not ", s))


def _measurement(q, c):
    # Decompose a definition into the measurement action and its reference.
    def relation(name, formula, reference, pattern):
        return _choose(c, name, formula, reference,
                       lambda s: not re.search(r"\b(?:not|never|unrelated|only|without|unreliable|invalid)\b", s)
                       and re.search(pattern, s))
    definition = re.search(r"what is|refers to|definition of|meant by", q)
    if definition:
        if re.fullmatch(r"(?:what is|define) construct validity", q):
            return relation("construct", "test score represents latent trait", "theoretical construct",
                            r"\b(?:test|instrument) measures (?:a |an |the )?(?:theoretical construct|underlying trait|latent trait)\b")
        if re.search(r"(?:^what is |, )validity(?: refers to .+|$)", q):
            return relation("validity", "measured attribute matches intended attribute", "measurement target",
                            r"\bmeasures what (?:it (?:purports|aims|is intended)|the (?:examiner|researcher) wants it) to measure\b")
        if "internal consistency" in q and "reliability" in q and "test-retest" not in q:
            return relation("item_covariance", "association between items of one instrument", "within-test",
                            r"\bcorrelations? (?:among|between) (?:individual )?(?:test )?items\b")
        if re.search(r"(?:^what is |[;,] )reliability(?: refers to|$)", q):
            return relation("consistency", "repeatable measurement under comparable conditions", "consistency",
                            r"\b(?:measure|test|instrument) (?:is consistent\b|(?:gives|produces|yields) consistent (?:results|scores))")
        if "hypothesis testing" in q and re.search(r"(?:what is|define) (?:meant by (?:the term )?)?['\"]*hypothesis testing['\"]*$", q):
            return relation("hypothesis", "sample evidence evaluates population claim", "population via sample",
                            r"\b(?:testing|evaluating) a (?:claim|hypothesis|assertion)\b.*about a population.*based on .*sample\b")
    if re.search(r"same (test|scale|instrument) to the same (students|subjects|people|participants)", q) and (
            re.search(r"\blater\b", q) and re.search(r"correlat\w+ (?:the )?two sets of (?:results|scores)", q)):
        return relation("retest", "correlate repeated scores, same instrument and people", "temporal stability",
                        r"^(?:(?:measuring|checking|estimating) (?:the test's )?)?(?:(?:test-retest )?reliability|stability)$")
    if "statistical regression" in q and "threat" in q and "internal validity" in q and q.endswith("when"):
        return relation("regression_to_mean", "selection on extreme baseline score precedes retest",
                        "extreme pretest selection", r"\bselected\b.*(?:because of|based on) .*extreme\w* .*scores?.*(?:pretest|baseline)")
    if re.search(r"inferences about .*population from .*sample of that population", q):
        return relation("generalization", "extrapolation from sample to population", "generalizability",
                        r"^(?:external validity|population validity|generalizability)$")
    if "correction for attenuation" in q and q.endswith("impact of increasing"):
        return relation("attenuation", "r_observed=r_true*sqrt(reliability_x*reliability_y)",
                        "reliability affects observed validity coefficient",
                        r"\breliability on (?:its|the test's) (?:criterion )?validity$")
    if "trend analysis" in q and "analysis of variance" in q and q.endswith("used when"):
        return relation("trend", "ordered quantitative factor levels define polynomial contrasts",
                        "quantitative factor", r"\bindependent variable is (?:quantitative|ordered|ordinal)$")


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 900 or not isinstance(choices, tuple)
            or not 2 <= len(choices) <= 26 or not all(isinstance(s, str) and 1 <= len(s) <= 280 for s in choices)):
        return
    if not re.search(r"correlation|regression|skewness|durbin|validity|reliability|hypothesis testing|percentiles?|sample|"
                     r"sampling|survey|experiment|standard deviations|central tendency|trend analysis|attenuation|same test", question, re.I):
        return
    q, c = _normalize(question), tuple(map(_normalize, choices))
    if not all(c) or len(set(c)) != len(c) or re.search(
            r"\b(?:not|except|incorrect\w*|never|false|least likely|least appropriate|crypt\w*|cipher|attack|patient|"
            r"dose|clinical|disease|virus|malware|weapon|infection|genetic\w*|bacteria\w*|medical)\b|n't", q):
        return
    for solve in (_estimate, _score, _correlation, _regression, _descriptive, _sampling, _measurement):
        try:
            hit = solve(q, c)
        except (ArithmeticError, ValueError):
            continue
        if hit:
            return hit
