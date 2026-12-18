"""Bounded finite counting for MMLU-Pro.

Parse the complete question into a counting model. Unlabelled blocks,
internally ordered blocks, ordered families and cycles are distinct models. A fair coin
and standard dice use independent, uniform outcomes. Return a trace and
one exact match only. No rounding, metadata, or default choice.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import comb, factorial, isqrt, prod
import re

_N = r"([1-9]|[12][0-9]|3[0-2])"
_CAN = r"(?:in )?how many (?:different )?ways can "
_TO = r"how many (?:different )?ways are there to "
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_WORD = re.compile(r"\b(?:" + "|".join(_WORDS) + r")\b")
_FLIP_SPACE = re.compile(r"\bin(" + "|".join(_WORDS) + r") (?=flips |tosses )")
_PROB = r"(?:what is|find|calculate) the probability "
_COLORS = {"red", "blue", "green", "white", "black", "yellow", "orange", "purple"}


def _option(text: str) -> Fraction | None:
    if not isinstance(text, str) or not 1 <= len(text) <= 96:
        return None
    raw = text.strip()
    if raw.startswith("$") and raw.endswith("$"):
        raw = raw[1:-1].strip()
    if m := re.fullmatch(r"\\(?:d|t)?frac\{([0-9]+)\}\{([0-9]+)\}|([0-9]+) */ *([0-9]+)", raw):
        a, b = (m[1], m[2]) if m[1] else (m[3], m[4])
        return Fraction(int(a), int(b)) if int(b) else None
    if m := re.fullmatch(r"([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+|[0-9]*\.[0-9]+)( *%| percent)?", raw):
        return Fraction(m[1].replace(",", "")) / (100 if m[2] else 1)
    return None


def _partition(n: int, k: int, minimum: int = 1) -> int:
    """Count unlabelled nonempty blocks of a labelled set.

    Adding the last element either enlarges an existing block or completes
    one of exactly the minimum size, with its other members chosen freely.
    """
    dp = [[0] * (k + 1) for _ in range(n + 1)]
    dp[0][0] = 1
    for size in range(minimum, n + 1):
        for blocks in range(1, min(k, size // minimum) + 1):
            dp[size][blocks] = (blocks * dp[size - 1][blocks]
                                + comb(size - 1, minimum - 1) * dp[size - minimum][blocks - 1])
    return dp[n][k]


def _cycles(n: int, k: int) -> int:
    # Unsigned Stirling number of the first kind. The new member occupies
    # a singleton cycle or one of the n-1 gaps in existing cycles.
    row = [1] + [0] * k
    for size in range(1, n + 1):
        for blocks in range(k, 0, -1):
            row[blocks] = row[blocks - 1] + (size - 1) * row[blocks]
        row[0] = 0
    return row[k]


def _groups(q):
    seats = re.fullmatch(_CAN + _N + r" people be seated at " + _N
                         + r" identical round tables?\? each table must have at least 1 person seated\.?", q)
    cycles = re.fullmatch(_TO + r"partition a set of " + _N + r" elements into "
                          + _N + r" non-?empty cycles\??", q)
    if m := seats or cycles:
        n, k = map(int, m.groups())
        return "cycles", f"unsigned_stirling1({n},{k}); rotations identified", _cycles(n, k)

    # Scope of order follows the noun it modifies. A sequence of k
    # sets is a surjection. A set of k sequences is counted by Lah numbers.
    family = re.fullmatch(_TO + r"(?:partition|divide) a set of " + _N +
                          r" elements into an ordered (?:family|sequence|list) of " +
                          _N + r" non-?empty (?:unordered )?subsets\??", q)
    if family:
        n, k = map(int, family.groups())
        return "ordered_family", f"ordered family: {k}!*S({n},{k})", factorial(k) * _partition(n, k, 1)

    blocks = re.fullmatch(_TO + r"(?:partition|divide) a set of " + _N + r" elements into "
                          + _N + r" non-?empty (ordered |unordered )?(?:subsets|groups)\??", q)
    people = re.fullmatch(_CAN + r"a group of " + _N + r" people be divided into "
                          + _N + r" non-?empty (ordered |unordered )?subsets\??", q)
    restricted = re.fullmatch(_CAN + r"a set of " + _N + r" distinct letters be partitioned into "
                              + _N + r" non-?empty groups if each group must contain at least "
                              + _N + r" letters?\??", q)
    if m := blocks or people or restricted:
        n, k = int(m[1]), int(m[2])
        low = int(m[3]) if restricted else 1
        if m[3] == "ordered ":
            if k > n or "ordered groups" in q:
                return None
            # Choose an ordering and cut it into k nonempty lists. Each
            # family is represented k! times by permuting entire lists.
            ways = factorial(n) * comb(n - 1, k - 1) // factorial(k)
            return ("ordered_subsets", f"order within each subset, unordered family: "
                    f"{n}!*C({n-1},{k-1})/{k}!", ways)
        return ("partitions", f"partitions({n},{k},min={low}); unordered blocks",
                _partition(n, k, low))

    placement = re.fullmatch(_CAN + _N + r" (distinct|distinguishable) balls be placed into "
                             + _N + r" (identical|distinct) boxes if each box must have at least "
                             + _N + r" balls?\??", q)
    if placement:
        n, k, minimum = int(placement[1]), int(placement[3]), int(placement[5])
        factor = 1 if placement[4] == "identical" else factorial(k)
        return ("occupancy", f"partitions({n},{k},min={minimum})*{factor}",
                _partition(n, k, minimum) * factor)
    if m := re.fullmatch(_TO + r"distribute " + _N + r" identical balls into " + _N
                         + r" distinct boxes if (?:the boxes are distinguishable and )?"
                           r"no box can be left empty\??", q):
        n, k = map(int, m.groups())
        return "positive_compositions", f"C({n-1},{k-1})", comb(n - 1, k - 1)


def _arrangements(q):
    if m := re.fullmatch(_CAN + r"we form a " + _N + r"-digit number using the digits "
                         + r"([0-9](?:, *[0-9]){0,31})\??", q):
        n = int(m[1])
        digits = re.findall("[0-9]", m[2])
        if len(digits) != n:
            return None
        counts = Counter(digits)
        divisor = prod(factorial(v) for v in counts.values())
        # A leading zero shortens the numeral. Subtract just these arrangements.
        total = factorial(n) // divisor
        bad = total * counts['0'] // n if n > 1 else 0
        return "digits", f"{n}!/{divisor}-leading_zero({bad})", total - bad
    p = re.fullmatch(_TO + r"arrange " + _N + r" pairs of parentheses such that they are balanced\??", q)
    t = re.fullmatch(_CAN + r"a convex polygon with " + _N + r" sides be divided into triangles "
                     r"by connecting its vertices,? with no intersecting lines\??", q)
    if p or t:
        n = int(p[1]) if p else int(t[1]) - 2
        if n >= 1:
            return "catalan", f"C({2*n},{n})/{n+1}", comb(2 * n, n) // (n + 1)
    if m := re.fullmatch(_TO + r"arrange " + _N
                         + r" people in a line such that no 1 is standing in their correct position\??", q):
        n = int(m[1])
        return ("derangements", f"sum((-1)^i*{n}!/i!,i=0..{n})",
                sum((-1)**i * (factorial(n) // factorial(i)) for i in range(n + 1)))
    if m := re.fullmatch(_TO + r"colou?r the (faces|vertices) of a cube with " + _N
                         + r" colou?rs,? up to rotation\??", q):
        # Burnside's lemma; cycle counts of the 24 proper rotations.
        weights = {6: 1, 4: 3, 3: 12, 2: 8} if m[1] == "faces" else {8: 1, 4: 17, 2: 6}
        k = int(m[2])
        return ("cube_rotations", f"Burnside({m[1]},palette={k},cycles={weights})",
                sum(size * k**cycles for cycles, size in weights.items()) // 24)


def _selection(q):
    if m := re.fullmatch(_CAN + _N + r" students? be selected from a (?:group|class) of "
                         + _N + r"(?: students)?(?: to form a study group)?\??", q):
        k, n = int(m[1]), int(m[2])
        return "subset", f"C({n},{k})", comb(n, k)
    if m := re.fullmatch(_CAN + r"a committee of " + _N + r" (?:men|man) and " + _N
                         + r" (?:women|woman) be selected from a group of " + _N
                         + r" men and " + _N + r" women\??", q):
        a, b, n, w = map(int, m.groups())
        return "committee", f"C({n},{a})*C({w},{b})", comb(n, a) * comb(w, b)
    if m := re.fullmatch(r"a (?:bag|box|urn) (?:has|contains) " + _N + r" ([a-z]+) and "
                         + _N + r" ([a-z]+) (marble|ball)s\. a \5 is selected and not replaced,? "
                           r"then a second is selected\. " + _PROB + r"that both are the same colou?r\??", q):
        if len({m[2], m[4]} & _COLORS) != 2:
            return None
        a, b = int(m[1]), int(m[3])
        return ("same_color", f"(C({a},2)+C({b},2))/C({a+b},2); uniform without replacement",
                Fraction(comb(a, 2) + comb(b, 2), comb(a + b, 2)))
    # Distinct balls require binomial multiplicities. For identical balls,
    # each feasible vector of colour counts contributes exactly once.
    population = re.fullmatch(
        r"a (?:bag|box|urn) contains " + _N + r" ([a-z]+), " + _N + r" ([a-z]+),? and "
        + _N + r" ([a-z]+) balls\. balls are (distinct even with the same colou?r|"
        r"identical (?:besides of|except for) their colou?rs)\. " + _CAN
        + r"we choose " + _N + r" balls,? if at least " + _N + r" are ([a-z]+)\??", q)
    if population:
        names = population[2], population[4], population[6]
        if len(set(names) & _COLORS) != 3 or population[10] not in names:
            return None
        amounts = {population[i+1]: int(population[i]) for i in (1, 3, 5)}
        required = amounts.pop(population[10])
        b, c = amounts.values()
        distinct = population[7].startswith("distinct")
        k, low = int(population[8]), int(population[9])
        count = 0
        for first in range(low, min(required, k) + 1):
            for second in range(min(b, k-first) + 1):
                third = k-first-second
                if third <= c:
                    count += comb(required, first)*comb(b, second)*comb(c, third) if distinct else 1
        return ("color_quota", f"counts=({required},{b},{c}); first>={low}; "
                f"sum={k}; distinct={distinct}", count)


def _trials(q):
    flip = re.fullmatch(_PROB + r"of (?:getting )?(?:exactly )?" + _N + r" (?:heads?|tails?) in "
                        + _N + r" (?:flips|tosses) of a (?:balanced|fair) coin\??", q)
    if flip:
        k, n = int(flip[1]), int(flip[2])
        return "binomial_coin", f"C({n},{k})/2^{n}; iid fair", Fraction(comb(n, k), 2**n)
    pair = re.fullmatch(r"(?:in an experiment involving the toss of 2 dice, |"
                        r"(?:if )?2 (?:fair |standard )?dice are rolled[,.] )" + _PROB
                        + r"that the sum is ([1-9]|1[0-2])(?: or ([1-9]|1[0-2]))?\??", q)
    if pair:
        events = sorted({int(x) for x in pair.groups() if x})
        hits = sum(i + j in events for i in range(1, 7) for j in range(1, 7))
        return "dice_sum", f"iid uniform d6; sum in {events}; {hits}/36", Fraction(hits, 36)
    parity = re.fullmatch(r"(?:[a-z]+ rolls?|i roll) " + _N + r" fair " + _N
                          + r"-sided dice,? and each of the dice has faces numbered from 1 to "
                          + _N + r"\. " + _PROB + r"that exactly " + _N
                          + r" of the dice show an (even|odd) number\??", q)
    if parity:
        n, sides, maximum, k = map(int, parity.groups()[:4])
        if sides < 2 or maximum != sides or k > n:
            return None
        hit = sides // 2 if parity[5] == "even" else (sides + 1) // 2
        outcomes = comb(n, k) * hit**k * (sides-hit)**(n-k)
        return ("dice_parity", f"iid uniform {n}d{sides}; {k} {parity[5]}; {outcomes}/{sides**n}",
                Fraction(outcomes, sides**n))
    product = re.fullmatch(r"if i roll " + _N + r" standard " + _N
                           + r"-sided dice and multiply the number on the face of each die, "
                           + _PROB + r"that the result is a (composite|prime) number\??", q)
    split = re.fullmatch(_N + r" (?:fair |standard )?" + _N
                         + r"-sided dice are rolled\. " + _PROB + r"that " + _N
                         + r" of the dice show prime numbers and the rest show composite numbers\??", q)
    if m := product or split:
        n, sides = int(m[1]), int(m[2])
        if sides < 2:
            return None
        primes = sum(all(x % i for i in range(2, isqrt(x) + 1)) for x in range(2, sides + 1))
        total = sides**n
        trace = f"iid uniform {n}d{sides} labelled 1..{sides}; primes={primes}"
        if product:
            # Product 1 is neither prime nor composite. A prime product
            # requires one prime factor, with all remaining faces equal to 1.
            hit = n * primes if m[3] == "prime" else total - 1 - n * primes
            return "dice_product", f"{trace}; {m[3]} products={hit}/{total}", Fraction(hit, total)
        k = int(m[3])
        if k <= n:
            composite = sides - 1 - primes
            hits = comb(n, k) * primes**k * composite**(n-k)
            return "dice_split", f"{trace}; {k} prime, {n-k} composite; {hits}/{total}", Fraction(hits, total)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or len(question) > 512
            or not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26):
        return None
    q = " ".join(question.lower().split())
    if "ways" not in q and "probability" not in q:
        return None
    q = _FLIP_SPACE.sub(r"in \1 ", q)
    q = _WORD.sub(lambda m: str(_WORDS.index(m[0])), q)
    answers = [a for solve in (_groups, _arrangements, _selection, _trials) if (a := solve(q))]
    if len(answers) != 1:
        return None
    rule, expression, value = answers[0]
    options = [_option(choice) for choice in choices]
    if None in options or options.count(value) != 1:
        return None
    return options.index(value), "count_" + rule, expression, str(value)
