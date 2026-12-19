# SPDX-License-Identifier: Apache-2.0
"""Exact witnesses for finite set regions and scalar discrete probabilities.

Only complete, explicitly bound statements are supported. An unrecognised
condition must not be dropped. Answer text and identifiers never enter here.
"""

from fractions import Fraction
from itertools import combinations
from math import comb, gcd, lcm
import re


_FLAGS = re.IGNORECASE | re.ASCII
_ASK = r"(?:what is|find|calculate|compute|determine) (?:the )?"
_NAME = r"(?-i:[A-Z])"
_SET = re.compile(
    r"Let (" + _NAME + r"(?:(?:, |,? and )" + _NAME + r"){1,3}) be "
    r"(finite sets|subsets of (?:a (?:finite )?set |the (?:finite )?universe )?(?-i:U))"
    r"(?: with | such that |\. Suppose (?:that )?)([^.]+)\. (.+?)[?.]?", _FLAGS,
)
_COUNT = re.compile(r"\|([A-Z](?:\s*∩\s*[A-Z])*)\|\s*=\s*(0|[1-9][0-9]{0,11})")
_CARD = re.compile(_ASK + r"(.+)", _FLAGS)
_HOW_MANY = re.compile(
    r"How many elements(?: of (?-i:U))? (?:are in|belong to) "
    r"(exactly|at least|at most) ([0-4]) of (?:these|the) sets", _FLAGS,
)
_DRAW = re.compile(
    r"An element is (?:drawn|selected|chosen) uniformly at random from (?-i:U)\. " + _ASK +
    r"probability that it (?:is in|belongs to) (.+?)"
    r"(?:,? given (?:that )?it (?:is in|belongs to) (.+))?", _FLAGS,
)


def _notation(text):
    # Accept ordinary Unicode and a small balanced subset of math notation.
    if text.startswith("$") and text.endswith("$"):
        text = text[1:-1].strip()
    mapping = {r"\cup": "∪", r"\cap": "∩", r"\setminus": "∖",
               r"\triangle": "△", r"\emptyset": "∅", r"\mid": "|",
               r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\ne": "≠"}
    return re.sub(r"\\[A-Za-z]+", lambda m: mapping.get(m[0], m[0]), text)


def _expression(text, names, universe):
    """Require grouping for mixed operators and repeated set differences."""
    text = text.replace("^{c}", "^c")
    tokens = re.findall(r"\^c|[A-Z()∪∩∖△∅]| +", text)
    if "".join(tokens) != text or len(tokens) > 96:
        raise ValueError("unsupported set expression")
    tokens = [t for t in tokens if not t.isspace()]
    i = 0

    def atom():
        nonlocal i
        t = tokens[i]
        i += 1
        if t == "(":
            tree = expression()
            if tokens[i] != ")":
                raise ValueError("missing closing parenthesis")
            i += 1
        elif t in names or t == "∅" or (universe and t == "U"):
            tree = t
        else:
            raise ValueError("undeclared set")
        if i < len(tokens) and tokens[i] == "^c":
            if not universe:
                raise ValueError("no universe for complement")
            tree = ("^c", tree)
            i += 1
        return tree

    def expression():
        nonlocal i
        result, previous = atom(), None
        while i < len(tokens) and tokens[i] != ")":
            op = tokens[i]
            if op not in ("∩", "∪", "∖", "△") or (previous and (op != previous or op == "∖")):
                raise ValueError("ambiguous set operator")
            i += 1
            result = (op, result, atom())
            previous = op
        return result

    result = expression()
    if i != len(tokens):
        raise ValueError("trailing expression")
    return result


def _select(node, regions):
    if isinstance(node, str):
        return {r for r in regions if node == "U" or node in r}
    op, first, *second = node
    a = _select(first, regions)
    if op == "^c":
        return set(regions) - a
    b = _select(second[0], regions)
    return {"∩": set.intersection, "∪": set.union, "∖": set.difference, "△": set.symmetric_difference}[op](a, b)


def _contains(node, region):
    if isinstance(node, str):
        return node == "U" or node in region
    a = _contains(node[1], region)
    if node[0] == "^c":
        return not a
    b = _contains(node[2], region)
    if node[0] == "∩":
        return a and b
    if node[0] == "∪":
        return a or b
    return (a and not b) if node[0] == "∖" else a != b


def _sets(match, audit):
    names = re.split(r",? and |, ", match[1], flags=_FLAGS)
    universe = match[2].lower() != "finite sets"
    if len(set(names)) != len(names) or "U" in names:
        raise ValueError("ambiguous set names")
    sizes = {}
    for clause in re.split(r",? and |, |; ", match[3], flags=_FLAGS):
        row = _COUNT.fullmatch(_notation(clause))
        if not row:
            raise ValueError("unsupported size statement")
        labels = re.split(r"\s*∩\s*", row[1])
        key = frozenset(labels)
        if len(key) != len(labels):
            raise ValueError("repeated set")
        if universe and labels == ["U"]:
            key = frozenset()
        if key in sizes:
            raise ValueError("duplicate size")
        sizes[key] = int(row[2])
    keys = [frozenset(c) for n in range(len(names), -1 if universe else 0, -1)
            for c in combinations(sorted(names), n)]
    if set(sizes) != set(keys):
        raise ValueError("all intersections, and the declared universe, must be counted")
    regions = {}
    for key in keys:
        if audit:
            # Inclusion-exclusion of every named set outside this intersection.
            size = sum((-1)**(len(t) - len(key)) * sizes[t] for t in keys if key <= t)
        else:
            # Remove all strict supersets already allocated, largest first.
            size = sizes[key] - sum(n for t, n in regions.items() if t > key)
        if size < 0:
            raise ValueError("inconsistent cardinalities")
        regions[key] = size
    if any(sum(n for t, n in regions.items() if t >= k) != sizes[k] for k in keys):
        raise ValueError("region reconstruction failed")

    def evaluate(expr):
        tree = _expression(expr, names, universe)
        return {k for k in keys if _contains(tree, k)} if audit else _select(tree, keys)

    query = match[4]
    denominator = None
    if request := _CARD.fullmatch(query):
        subject = _notation(request[1])
        card = re.fullmatch(r"\|([^|]+)\||cardinality of ([^|]+)", subject, _FLAGS)
        if not card:
            raise ValueError("cardinality required")
        expr = _notation(card[1] or card[2])
        selected = evaluate(expr)
    elif (request := _DRAW.fullmatch(query)) and universe:
        event, condition = _notation(request[1]), _notation(request[2] or "U")
        conditioned = evaluate(condition)
        denominator = sum(regions[k] for k in conditioned)
        if not denominator:
            raise ValueError("empty conditioning set")
        selected = evaluate(event) & conditioned
        expr = f"P({event} | {condition})"
    elif (request := _HOW_MANY.fullmatch(query)) and universe:
        relation, number = request[1].lower(), int(request[2])
        accepted = {"exactly": {number}, "at least": set(range(number, len(names) + 1)),
                    "at most": set(range(number + 1))}[relation]
        selected = {k for k in keys if len(k) in accepted}
        expr = f"{relation} {number}"
    else:
        raise ValueError("unsupported set query")
    result = sum(regions[k] for k in selected)
    facts = [f"request={expr}"]
    for key in keys:
        title = "".join(sorted(key)) or "outside"
        facts.append(f"{title}:intersection={sizes[key]},exclusive={regions[key]},included={key in selected}")
    if denominator is not None:
        facts.append(f"favorable={result},eligible={denominator}")
        return "hle.uniform_region_probability", Fraction(result, denominator), tuple(facts)
    return "hle.finite_regions", result, tuple(facts)


# Finite, explicitly normalised mass functions. Never infer a residual probability.
_SCALAR = r"-?(?:0|[1-9][0-9]{0,8})(?:/[1-9][0-9]{0,8}|\.[0-9]{1,9})?"
_MASS = re.compile(
    r"Let (" + _NAME + r") (?:be a (?:discrete )?random variable (?:with|such that) "
    r"(.+?)|take (?:the )?values (.+?) with (respective )?probabilities (.+?)(,? respectively)?)"
    r"\. " + _ASK + r"(.+?)[?.]?", _FLAGS,
)
_POINT = re.compile(r"(?:P|Pr)\(\s*([A-Z])\s*=\s*(" + _SCALAR + r")\s*\)\s*=\s*(" + _SCALAR + r")")
_TEST = re.compile(r"([A-Z])\s*(<=|>=|!=|≤|≥|≠|<|>|=)\s*(" + _SCALAR + r")")


def _split(text):
    terms = re.split(r",? and |, |; ", text, flags=_FLAGS)
    if not 1 <= len(terms) <= 16:
        raise ValueError("unsupported distribution size")
    return terms


def _distribution(match):
    symbol = match[1]
    pairs = []
    if match[2]:
        for term in _split(match[2]):
            point = _POINT.fullmatch(_notation(term))
            if not point or point[1] != symbol:
                raise ValueError("misbound probability")
            pairs.append((Fraction(point[2]), Fraction(point[3])))
    else:
        values, weights = _split(match[3]), _split(match[5])
        if len(values) != len(weights) or not all(re.fullmatch(_SCALAR, t) for t in values + weights):
            raise ValueError("invalid or unmatched value and weight")
        pairs = [(Fraction(v), Fraction(w)) for v, w in zip(values, weights)]
        if not (match[4] or match[6]) and len({w for _, w in pairs}) != 1:
            raise ValueError("unequal weights require explicit correspondence")
    if len(set(v for v, _ in pairs)) != len(pairs) or any(w < 0 for _, w in pairs):
        raise ValueError("duplicate point or negative mass")
    if sum(w for _, w in pairs) != 1:
        raise ValueError("probabilities do not sum to one")
    return pairs


def _satisfies(condition, value, symbol):
    if condition is None:
        return True
    test = _TEST.fullmatch(condition.strip())
    if not test or test[1] != symbol:
        raise ValueError("unsupported condition or variable")
    limit = Fraction(test[3])
    return {"=": value == limit, "!=": value != limit, "≠": value != limit,
            ">=": value >= limit, "≥": value >= limit, "<=": value <= limit,
            "≤": value <= limit, "<": value < limit, ">": value > limit}[test[2]]


def _statistic(match, audit):
    symbol = match[1]
    pairs = _distribution(match)
    query = _notation(match[7])
    variance = re.fullmatch(r"(?i:variance of) ([A-Z])|Var\(\s*([A-Z])\s*(?:\|([^|]+))?\)", query)
    mean = re.fullmatch(r"(?i:expected value|expectation|mean) of ([A-Z])", query)
    expectation = re.fullmatch(r"E\[\s*([A-Z])(?:\^([1-8]))?\s*(?:\|([^|]+))?\]", query)
    event = re.fullmatch(r"(?:P|Pr)\(([^|]+)(?:\|([^|]+))?\)", query)
    condition = None
    power = 1
    if variance and (variance[1] or variance[2]) == symbol:
        prop = "variance"
        condition = variance[3]
    elif mean and mean[1] == symbol:
        prop = "moment"
    elif expectation and expectation[1] == symbol:
        prop = "moment"
        power, condition = int(expectation[2] or "1"), expectation[3]
    elif event:
        prop = "probability"
        condition = event[2]
    else:
        raise ValueError("unsupported statistic")
    active = [(v, w) for v, w in pairs if _satisfies(condition, v, symbol)]
    mass = sum(w for _, w in active)
    if not mass:
        raise ValueError("conditioning event has zero probability")

    def observation(v):
        if event:
            return int(_satisfies(event[1], v, symbol))
        return v ** power

    if audit:
        # Replace the probability measure by integer multiplicities. The
        # second central moment equals half the mean squared pair distance.
        denominator = lcm(*(w.denominator for _, w in pairs))
        counts = [(x, w.numerator * (denominator // w.denominator)) for x, w in active]
        n = sum(c for _, c in counts)
        if Fraction(n, denominator) != mass:
            raise ValueError("conditional count mismatch")
        if variance:
            result = sum((x-y)**2 * c * d for x, c in counts for y, d in counts) / (2*n*n)
        else:
            result = Fraction(sum(c * observation(x) for x, c in counts), n)
    elif variance:
        mean_x = sum(v * w for v, w in active) / mass
        result = sum((v - mean_x)**2 * w for v, w in active) / mass
    else:
        result = sum(w * observation(v) for v, w in active) / mass
    facts = (f"variable={symbol}", f"query={query}", f"conditioning_mass={mass}",
             *(f"value={v},mass={w}" for v, w in sorted(pairs)))
    return "hle.finite_" + prop, result, facts


_N = r"([1-9][0-9]{0,2})"
_COLOR = r"(red|blue|green|yellow|black|white|purple|orange)"
_NECKLACE = re.compile(
    r"(?:How many|Find the number of) distinct (?:necklaces|circular arrangements) "
    r"(?:of " + _N + r" beads (?:are there )?if each bead can be any of " + _N +
    r" colou?rs|(?:can be (?:made|formed) )?(?:from|using) " + _N + " " + _COLOR +
    r" beads? and " + _N + " " + _COLOR + r" beads?)(?:,? (?:if|where|when|and) )"
    r"(rotations (?:are considered (?:the same|equivalent)|are equivalent) but reflections are (?:distinct|not)"
    r"|(?:both )?rotations and reflections (?:are considered (?:the same|equivalent)|are equivalent))[?.]?", _FLAGS)


def _fixed_subsets(cycles, wanted):
    # A fixed binary placement either includes every bead on a cycle or none.
    ways = [1] + [0] * wanted
    for length in cycles:
        for i in range(wanted, length - 1, -1):
            ways[i] += ways[i-length]
    return ways[wanted]


def _necklaces(match, audit):
    """Orbit counts under the explicitly stated cyclic or dihedral action."""
    if match[1]:
        n, colors, wanted = int(match[1]), int(match[2]), None
        inventory = f"independent colors per position={colors}"
    else:
        wanted, other = int(match[3]), int(match[5])
        n, colors = wanted + other, 2
        first, second = match[4].lower(), match[6].lower()
        if first == second:
            raise ValueError("distinguishable colors required")
        inventory = f"{first}={wanted},{second}={other}"
    if not 3 <= n <= 64 or colors > 128:
        raise ValueError("unsupported ring or palette size")
    reflect = "rotations and reflections" in match[7].lower()
    rotation_sum = reflection_sum = 0
    if audit:
        # Explicitly construct each permutation and decompose it into
        # cycles, independently of the divisor and axis-count formulae.
        for sign in ((1, -1) if reflect else (1,)):
            for shift in range(n):
                visits = set()
                cycles = []
                for bead in range(n):
                    if bead in visits:
                        continue
                    pos, length = bead, 0
                    while pos not in visits:
                        visits.add(pos)
                        pos = (sign * pos + shift) % n
                        length += 1
                    cycles.append(length)
                fixed = colors**len(cycles) if wanted is None else _fixed_subsets(cycles, wanted)
                if sign == 1:
                    rotation_sum += fixed
                else:
                    reflection_sum += fixed
    else:
        for shift in range(n):
            count = gcd(n, shift)
            length = n // count
            if wanted is None:
                rotation_sum += colors**count
            elif wanted % length == 0:
                rotation_sum += comb(count, wanted // length)
        if reflect:
            # Odd rings have a single fixed bead per axis. In even rings
            # the axis passes through either two beads or two gaps.
            axes = [(1, n)] if n % 2 else [(0, n//2), (2, n//2)]
            for singletons, multiplicity in axes:
                pairs = (n - singletons)//2
                if wanted is None:
                    reflection_sum += multiplicity * colors**(singletons + pairs)
                else:
                    fixed = sum(comb(singletons, r) * comb(pairs, (wanted-r)//2)
                                for r in range(min(singletons, wanted)+1) if (wanted-r) % 2 == 0)
                    reflection_sum += multiplicity * fixed
    order = 2*n if reflect else n
    value, remainder = divmod(rotation_sum + reflection_sum, order)
    if remainder:
        raise ValueError("nonintegral orbit count")
    return "hle.color_orbits", value, (
        f"beads={n}", inventory, f"group_order={order}",
        f"sum_fixed_rotations={rotation_sum}", f"sum_fixed_reflections={reflection_sum}")



# Count walks in an explicitly specified directed graph. Multiplicity is
# carried by repeated visits, never inferred edges or undirected symmetry.
_WALKS = re.compile(
    r"Let G be a directed graph with vertices (.+?) and edges (.+?)\. "
    r"(?:How many|Find the number of) walks of length ([0-9]{1,3}) "
    r"(?:are there )?from (?-i:([A-Z])) to (?-i:([A-Z]))[?.]?", _FLAGS)

def _walks(m, audit):
    vertices = re.split(r",? and |, ", m[1])
    if (not 1 <= len(vertices) <= 12 or len(set(vertices)) != len(vertices)
            or any(not re.fullmatch("[A-Z]", x) for x in vertices)):
        raise ValueError("invalid vertex set")
    edge_text = re.split(r",? and |, (?=\()", m[2])
    edges = []
    for text in edge_text:
        pair = re.fullmatch(r"\(([A-Z]), *([A-Z])\)", text)
        if not pair or not set(pair.groups()) <= set(vertices):
            raise ValueError("invalid edge")
        edges.append(pair.groups())
    if len(set(edges)) != len(edges):
        raise ValueError("ambiguous parallel edges")
    length, source, target = int(m[3]), m[4], m[5]
    if length > 128 or source not in vertices or target not in vertices:
        raise ValueError("request outside bounds")
    if audit:
        # Matrix powering is independent from the successive walk count.
        n = len(vertices)
        a = [[int((v,w) in edges) for w in vertices] for v in vertices]
        x = [[int(i==j) for j in range(n)] for i in range(n)]
        def mul(b,c):
            return [[sum(u*v for u,v in zip(row,col)) for col in zip(*c)] for row in b]
        k = length
        while k:
            if k&1:
                x=mul(x,a)
            k >>= 1
            if k:
                a=mul(a,a)
        result=x[vertices.index(source)][vertices.index(target)]
    else:
        counts={v:int(v==source) for v in vertices}
        for _ in range(length):
            nxt=dict.fromkeys(vertices,0)
            for a,b in edges:
                nxt[b]+=counts[a]
            counts=nxt
        result=counts[target]
    return "hle.directed_walks", result, (
        f"vertices={','.join(vertices)}", f"edges={tuple(sorted(edges))}",
        f"length={length}", f"from={source}", f"to={target}")


# Solve a linear congruence over exactly one complete residue system.
_CONGRUENCE = re.compile(
    r"(?:How many|Find the number of) (?:distinct )?solutions "
    r"(?:in integers |in x )?(?:modulo|mod) ([1-9][0-9]{0,6}) (?:are there )?to "
    r"(-?[0-9]{1,7})\s*x\s*(?:≡|=)\s*(-?[0-9]{1,7})(?: *\(mod(?:ulo)? ([1-9][0-9]{0,6})\))?[?.]?",
    _FLAGS)

def _congruence(m, audit):
    mod,a,b=map(int,m.group(1,2,3))
    if mod>20000 or m[4] and int(m[4])!=mod:
        raise ValueError("inconsistent or oversized modulus")
    divisor=gcd(a,mod)
    if audit:
        result=sum((a*x-b)%mod==0 for x in range(mod))
    else:
        result=divisor if b%divisor==0 else 0
    return "hle.linear_congruence_count",result,(
        f"a={a}",f"b={b}",f"modulus={mod}",f"gcd={divisor}",
        "one complete residue system")


# Count linear extensions of a finite partial order.
_POSET = re.compile(
    r"Let P be a partially ordered set on (.+?) with (?:strict )?relations (.+?)\. "
    r"(?:How many|Find the number of) linear extensions (?:does P have|of P are there|of P)[?.]?",
    _FLAGS)

def _poset(m,audit):
    names=re.split(r",? and |, ",m[1].strip("{}"))
    if not 1<=len(names)<=15 or len(set(names))!=len(names) or any(not re.fullmatch("[a-zA-Z]",n) for n in names):
        raise ValueError("unsupported set")
    edges=[]
    for s in re.split(r",? and |, ",m[2]):
        relation=re.fullmatch(r"([a-zA-Z])\s*<\s*([a-zA-Z])",s)
        if not relation or not set(relation.groups())<=set(names) or relation[1]==relation[2]:
            raise ValueError("invalid relation")
        edges.append(relation.groups())
    if len(edges)!=len(set(edges)):
        raise ValueError("duplicate relations")
    n=len(names)
    index={v:i for i,v in enumerate(names)}
    prereq=[0]*n
    for a,b in edges:
        prereq[index[b]]|=1<<index[a]
    # Transitive closure also detects cycles before counting.
    if audit:
        for k in range(n):
            for i in range(n):
                if prereq[i]&(1<<k):
                    prereq[i]|=prereq[k]
    else:
        for _ in range(n):
            for a,b in edges:
                prereq[index[b]]|=prereq[index[a]]
    if any(v&(1<<i) for i,v in enumerate(prereq)):
        raise ValueError("cycle is not a partial order")
    whole=(1<<n)-1
    if audit:
        # Remove maximal elements from the remaining set; independent of
        # the forward recurrence that adds minimal eligible elements.
        succ=[sum(1<<j for j,p in enumerate(prereq) if p&(1<<i)) for i in range(n)]
        ways=[0]*(whole+1);ways[0]=1
        for subset in range(1,whole+1):
            ways[subset]=sum(ways[subset^(1<<i)] for i in range(n)
                             if subset&(1<<i) and not succ[i]&subset)
        value=ways[whole]
    else:
        ways=[0]*(whole+1);ways[0]=1
        for subset in range(whole+1):
            for i,p in enumerate(prereq):
                b=1<<i
                if not subset&b and p&subset==p:
                    ways[subset|b]+=ways[subset]
        value=ways[whole]
    return "hle.linear_extensions",value,(
        f"elements={','.join(names)}",f"relations={tuple(sorted(edges))}",
        "complete finite partial order; topological linearizations")


def derive(question, audit=False):
    """Return the rule, exact value and replayable evidence, or defer."""
    if match := _POSET.fullmatch(question):
        return _poset(match, audit)
    if match := _WALKS.fullmatch(question):
        return _walks(match, audit)
    if match := _CONGRUENCE.fullmatch(question):
        return _congruence(match, audit)
    if match := _SET.fullmatch(question):
        return _sets(match, audit)
    if match := _MASS.fullmatch(question):
        return _statistic(match, audit)
    if match := _NECKLACE.fullmatch(question):
        return _necklaces(match, audit)
    return None
