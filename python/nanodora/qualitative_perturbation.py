# SPDX-License-Identifier: Apache-2.0
"""Source-bound qualitative perturbation algebra for scientific mechanisms.

A node is a change of a named quantity/process, not a keyword or an answer.
Only explicit sufficient input->response assertions create edges. Positive
edges compose on matching intermediate events (including direction); neither
correlation nor necessity licenses a causal step. Opposite responses, explicit
denials, scope ambiguity and incomplete search stop the new proof route.
No domain facts or cross-request memory are embedded here.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
import re
import unicodedata

from .predicate_memory import PredicateProof

# Surface forms of the same qualitative change, NOT domain synonyms.
_WORDS = {
    "increase": ("increase", "increases", "increasing", "increased", "rise", "rises", "rising", "rose"),
    "decrease": ("decrease", "decreases", "decreasing", "decreased", "fall", "falls", "falling", "fell",
                 "reduction", "reduce", "reduces", "reducing", "reduced"),
    "unchanged": ("unchanged", "constant", "the same"),
}
_DIRECTIONS = {s: k for k, forms in _WORDS.items() for s in forms}
_FINITE = {"increases": "increase", "increase": "increase", "rises": "increase", "rise": "increase",
           "decreases": "decrease", "decrease": "decrease", "falls": "decrease", "fall": "decrease",
           "is unchanged": "unchanged", "are unchanged": "unchanged",
           "remains unchanged": "unchanged", "remain unchanged": "unchanged",
           "remains constant": "unchanged", "remain constant": "unchanged",
           "does not change": "unchanged", "do not change": "unchanged",
           "stays the same": "unchanged"}
_ACTION = {"increasing": "increase", "increased": "increase", "decreasing": "decrease",
           "decreased": "decrease", "reducing": "decrease", "reduced": "decrease"}
_NOMINAL = {"increase": "increase", "rise": "increase", "decrease": "decrease",
            "reduction": "decrease", "fall": "decrease", "no change": "unchanged"}
_EFFECT = {"increases": "increase", "increase": "increase", "raises": "increase",
           "raise": "increase", "decreases": "decrease", "decrease": "decrease",
           "reduces": "decrease", "reduce": "decrease", "lowers": "decrease",
           "lower": "decrease"}
_BLOCK = re.compile(r"\b(?:if|when|unless|whether|although|despite|however|except|"
    r"only|sometimes|often|usually|rarely|generally|typically|may|might|could|would|"
    r"should|must|can|possibly|probably|approximately|not|never|no|and|or|"
    r"before|after|during|formerly|previously|reported|hypothesized|suggested|"
    r"relative to|compared with|in contrast|depending on|as opposed to|"
    r"it|they|he|she|this|that|these|those|its|their|which|who|what)\b", re.I)
_NP = re.compile(r"[\w][\w'’ /%().-]{0,139}", re.UNICODE)
_QUOTE = re.compile(r'["“”«»]')


def _alt(values):
    return "|".join(re.escape(v) for v in sorted(values, key=lambda s: (-len(s), s)))


def _entity(raw):
    raw = unicodedata.normalize("NFKC", raw).strip().rstrip(".?")
    raw = re.sub(r"^(?:the|a|an)\s+", "", raw, flags=re.I)
    if (not _NP.fullmatch(raw) or _BLOCK.search(raw) or raw.count("(") != raw.count(")")
            or re.search(r"\b(?:is|are|does|do|was|were|be|has|have|had|"
                         r"increase[sd]?|decrease[sd]?|increasing|decreasing|"
                         r"reduce[sd]?|reducing|rise[sd]?|fall[sd]?|"
                         r"causes?|caused|causing|leads?|led|results?|resulting|"
                         r"raises?|lowers?|remains?|stays?)\b", raw, re.I)
            or re.search(r"^(?:of|in|on|with|to|from|by|for|at|as)\b",raw,re.I)
            or re.search(r"\b(?:of|in|on|with|to|from|by|for|at|as|a|an|the)$", raw, re.I)):
        return None
    # Preserve symbol and acronym identity; don't collapse different variables.
    return " ".join(w if re.fullmatch(r"[A-Z][A-Z0-9-]*", w) else w.casefold()
                    for w in raw.split())


@dataclass(frozen=True, order=True)
class Change:
    quantity: str
    direction: str


@dataclass(frozen=True, order=True)
class Influence:
    antecedent: Change
    response: Change
    positive: bool
    source: str
    span: str


@dataclass(frozen=True)
class Request:
    initial: Change
    outcomes: tuple[Change, ...]


def _change(quantity, direction):
    q = _entity(quantity)
    return Change(q, direction) if q and direction in _WORDS else None


def _event(raw, *, target=None):
    s = " ".join(raw.strip().rstrip(".?").split())
    if m := re.fullmatch(rf"(.+?) ({_alt(_FINITE)})", s, re.I):
        return _change(m[1], _FINITE[m[2].casefold()])
    if m := re.fullmatch(rf"(?:an? |the )?({_alt(_NOMINAL)}) (?:in|of) (.+)", s, re.I):
        return _change(m[2], _NOMINAL[m[1].casefold()])
    if m := re.fullmatch(rf"({_alt(_ACTION)}) (.+)", s, re.I):
        return _change(m[2], _ACTION[m[1].casefold()])
    if target:
        v = s.casefold()
        d = _FINITE.get(v, _DIRECTIONS.get(v, _NOMINAL.get(v)))
        if d:
            return Change(target, d)
        if v in {"no change", "remains the same", "does not change"}:
            return Change(target, "unchanged")
    return None


def request(question, choices):
    """Bind one initial event and all alternative responses before reading sources."""
    q = " ".join(question.strip().rstrip("?").split())
    if not q or len(q)>600 or _QUOTE.search(q) or re.search(r"[!?;]", q):
        return None
    trigger = target = None
    if m := re.fullmatch(r"(?:if|when) (.+?), (?:then )?what happens(?: to (.+))?", q, re.I):
        trigger, target = m.groups()
    elif m := re.fullmatch(r"what happens(?: to (.+?))? (?:if|when) (.+)", q, re.I):
        target, trigger = m.groups()
    elif m := re.fullmatch(r"what (?:is|would be) the (?:effect|consequence|result) of (.+?)(?: on (.+))?", q, re.I):
        trigger, target = m.groups()
    elif m := re.fullmatch(r"(?:if|when) (.+?), (?:then )?which of the following (?:occurs|happens|results)", q, re.I):
        trigger = m[1]
    if not trigger or not (initial := _event(trigger)):
        return None
    name = _entity(target) if target else None
    if target and not name:
        return None
    parsed = tuple(_event(c, target=name) for c in choices)
    if (len(parsed)<2 or not all(parsed) or len(set(parsed))!=len(parsed)
            or any(v.quantity == initial.quantity for v in parsed)
            or name and any(v.quantity != name for v in parsed)):
        return None
    return Request(initial, parsed)


def _assertions(raw):
    """Parse entire declarative sentences; don't extract orphaned subclauses."""
    raw = " ".join(raw.strip().rstrip(".").split())
    if not raw or len(raw)>600 or _QUOTE.search(raw) or any(c in raw for c in ";:!?"):
        return ()
    pairs = set()

    def add(a, b, positive=True):
        if a and b and a.quantity != b.quantity:
            pairs.add((a, b, positive))

    # A conditional clause followed by one full qualitative response.
    # "when" describes a scoped response, not an independent base fact.
    if m := re.fullmatch(r"(?:if|when) (.+?), (?:then )?(.+)", raw, re.I):
        a, b = m.groups()
        add(_event(a), _event(b))
        if n := re.fullmatch(r"(.+?) (?:does|do) not (increase|rise|decrease|fall)", b, re.I):
            add(_event(a), _change(n[1], _DIRECTIONS[n[2].casefold()]), False)
        return tuple(sorted(pairs))
    # The reverse surface order retains the same direction.
    if m := re.fullmatch(r"(.+?) (?:if|when) (.+)", raw, re.I):
        add(_event(m[2]), _event(m[1]))
        return tuple(sorted(pairs))
    # Complete nominalized input and output events, connected by a
    # sufficient causal predicate. "is associated with" is not such a predicate.
    if m := re.fullmatch(r"(.+?) (causes|cause|leads to|lead to|results in|result in|"
                         r"does not cause|do not cause|does not lead to|does not result in) (.+)", raw, re.I):
        add(_event(m[1]), _event(m[3]), "not " not in m[2].casefold())
    if m := re.fullmatch(r"(.+?) (?:is|are) (not )?caused by (.+)", raw, re.I):
        add(_event(m[3]), _event(m[1]), not m[2])
    if m := re.fullmatch(r"(.+?) (?:results? from) (.+)", raw, re.I):
        add(_event(m[2]), _event(m[1]))
    # "increasing X decreases Y": bind subject event rather than
    # interpreting X alone as the cause.
    # A nominalization may itself contain "increase"/"decrease". Try
    # every verb boundary; retain only one fully bound interpretation.
    for m in re.finditer(rf"\s+({_alt(_EFFECT)})\s+", raw, re.I):
        add(_event(raw[:m.start()]), _change(raw[m.end():], _EFFECT[m[1].casefold()]))
    if m := re.fullmatch(r"(.+?) (?:does|do) not (increase|raise|decrease|reduce|lower) (.+)", raw, re.I):
        add(_event(m[1]), _change(m[3], _EFFECT[m[2].casefold()]), False)
    # No cut-off or ambiguous multi-predicate sentence.
    return tuple(pairs) if len(pairs)==1 else ()


def parse_source(source, text):
    if (not isinstance(text,str) or len(text)>120000 or _QUOTE.search(text)
            or re.search(r"\b(?:fictional|hypothetical|suppose|imagine|example scenario)\b",text,re.I)):
        return ()
    return tuple(sorted(set(Influence(a,b,p,source,span.strip())
        for span in re.split(r"(?<=[.!?])\s+|[\r\n]+",text.strip())
        for a,b,p in _assertions(span))))


def prove(req, witnesses, *, depth=6, limit=512):
    """Return independent per-outcome evidence or None on an ambiguous closure.

    Join only when the complete intermediate Change matches. Never invert an
    edge, infer an opposite response from a denial, or infer an unobserved
    result from absence. All observed alternative paths participate.
    """
    outgoing = defaultdict(list)
    for w in sorted(set(witnesses)):
        outgoing[w.antecedent].append(w)
    paths = {req.initial: ()}
    denials = {}
    queue = deque([req.initial])
    reached = defaultdict(set)
    while queue:
        a = queue.popleft()
        prefix = paths[a]
        for w in outgoing[a]:
            b = w.response
            path = prefix+(w,)
            if not w.positive:
                denials.setdefault(b,path)
                continue
            if b in paths:
                continue
            if len(path)>depth or len(paths)>=limit:
                return None
            reached[b.quantity].add(b.direction)
            if len(reached[b.quantity]) != 1:
                return None
            paths[b] = path
            queue.append(b)
    if any(v in paths for v in denials):
        return None
    if reached.get(req.initial.quantity, {req.initial.direction}) != {req.initial.direction}:
        return None
    # A different observed direction contradicts the requested direction in
    # this same condition; unchanged is distinct from an explicit denial.
    results=[]
    for v in req.outcomes:
        yes=paths.get(v,())
        no=denials.get(v,())
        for direction in sorted(reached.get(v.quantity,())):
            if direction!=v.direction:
                no=no or paths[Change(v.quantity,direction)]
        results.append(PredicateProof(yes,no))
    return results
