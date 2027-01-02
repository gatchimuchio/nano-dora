# SPDX-License-Identifier: Apache-2.0
"""Source-addressed, conservative R44 interdisciplinary knowledge reader.

The graph contains independently authored definitions and typed positive
relations only. Strict bounded grammar; no topic similarity, phrase-frequency
ranking, facts invented from alternatives, knowledge of a test population,
negative inference from missing facts or external activity. Only category
edges can be transitively followed. All other relations preserve direction.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import json
import re
from unicodedata import normalize
from urllib.parse import urlparse

from mmlu_r44k_catalog import ROWS, SOURCES, PARENT_ROWS

MAX_CHOICES = 40
MAX_TEXT = 1800
# Validation and matching are separated so that the original declarations and
# actual source destinations can be audited without answering any questions.
ROLES = frozenset({
    "function", "characteristic", "effect", "cause", "target", "location",
    "component", "product", "input", "unit", "opposite",
})
ROLE_NAMES = {
    "function": "function", "role": "function", "purpose": "function",
    "main function": "function", "primary function": "function",
    "main role": "function", "main purpose": "function",
    "characteristic": "characteristic", "defining characteristic": "characteristic",
    "defining feature": "characteristic", "property": "characteristic",
    "effect": "effect", "result": "effect", "consequence": "effect",
    "main effect": "effect", "cause": "cause", "main cause": "cause",
    "target": "target", "location": "location", "site": "location",
    "component": "component", "constituent": "component",
    "product": "product", "input": "input", "unit": "unit",
    "unit of measure": "unit", "measurement unit": "unit", "opposite": "opposite",
    "category": "category", "classification": "category", "type": "category",
}
ROLE = "|".join(map(re.escape, sorted(ROLE_NAMES, key=len, reverse=True)))
# Distinct directional slots, even when ordinary language uses similar words.
FORWARD_VERBS = {
    "do": "function", "accomplish": "function", "produce": "product",
    "generate": "product", "require": "input", "target": "target",
    "cause": "effect", "result in": "effect", "contain": "component",
    "consist of": "component",
}
REVERSE_VERBS = {
    "produces": "product", "generates": "product", "targets": "target",
    "requires": "input", "causes": "effect", "results in": "effect",
    "contains": "component", "consists of": "component",
    "is located in": "location", "is found in": "location",
    "is measured in": "unit", "is characterized by": "characteristic",
    "has the function of": "function", "has the effect of": "effect",
}
RV = "|".join(map(re.escape, sorted(REVERSE_VERBS, key=len, reverse=True)))
FV = "|".join(map(re.escape, sorted(FORWARD_VERBS, key=len, reverse=True)))
ASK = r"(?:what|which(?: one)?(?: of (?:the following|these))?)"
KIND = r"(?:concept|term|mechanism|principle|process|property|practice|method|phenomenon|structure|quantity|theory|position|rule|doctrine|measure|device|technique|effect|algorithm|pattern|system|framework|relationship|entity|classification|statement)"
POLARITY = re.compile(r"\b(?:except|incorrect|false|least likely|not true|not correct|is not|are not|does not|do not|which is wrong|which are wrong|unless|hypothetically|possibly|suppose|assuming|might|could|rather than|instead of)\b")
# For definitions, negation is permitted only inside an entire explicitly
# declared feature. Unconsumed text may be harmless connecting syntax only.
FILLERS = frozenset("a an the is are was were and that this these it occurs which described by involves involving when in where known as called phenomenon process principle method concept term property characterized defined such of for to refers represents identified following description".split())
TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
_WS = re.compile(r"\s+")
_ARTICLE = re.compile(r"^(?:a|an|the)\s+")

@dataclass(frozen=True)
class Concept:
    ident: str
    name: str
    aliases: tuple[str, ...]
    category: str
    features: tuple[tuple[str, ...], ...]
    facts: tuple[tuple[str, str], ...]
    domain: str
    source_name: str
    source_url: str


def norm(s: str) -> str:
    s = normalize("NFKC", s).casefold().replace("’", "'")
    s = re.sub(r"[-‐‑‒–—]", " ", s)
    return _WS.sub(" ", s).strip()


def key(s: str) -> str:
    return _ARTICLE.sub("", norm(s).strip(" .,:;?!"))


def tokens(s: str) -> tuple[str, ...]:
    return tuple(TOKEN.findall(norm(s)))


def _parse_rows() -> tuple[Concept, ...]:
    if set(ROWS) != set(SOURCES) or len(ROWS) != 14:
        raise ValueError("source coverage does not span all 14 domains")
    out = []
    names = {}
    for domain, raw in ROWS.items():
        ref_name, ref_url = SOURCES[domain]
        p = urlparse(ref_url)
        if not ref_name or p.scheme != "https" or not p.netloc or p.username:
            raise ValueError("missing or malformed source: " + domain)
        for line in raw.strip().splitlines():
            fields = line.strip().split("^")
            if len(fields) != 5:
                raise ValueError("invalid concept declaration: " + line)
            n, al, cat, fs, rs = fields
            ident = key(n)
            aliases = tuple(key(a) for a in al.split("|") if a)
            category = key(cat)
            features = tuple(tuple(norm(a) for a in g.split("|") if a)
                             for g in fs.split(";") if g)
            facts = tuple((key(r), key(v)) for r, v in
                          (pair.split("=", 1) for pair in rs.split(";") if pair))
            if (not ident or not category or ident == category or len(features) < 2
                    or any(not g or not all(len(tokens(x)) >= 3 for x in g) for g in features)
                    or len(set(features)) != len(features)
                    or not facts or any(r not in ROLES or not v for r, v in facts)
                    or len({r for r, _ in facts}) != len(facts)):
                raise ValueError("invalid identity, feature or typed fact: " + n)
            for a in (ident, *aliases):
                if names.get(a, ident) != ident:
                    raise ValueError("ambiguous alias: " + a)
                names[a] = ident
            out.append(Concept(ident, n, aliases, category, features, facts,
                               domain, ref_name, ref_url))
    if len({c.ident for c in out}) != len(out):
        raise ValueError("duplicate concept")
    return tuple(out)


@lru_cache(maxsize=1)
def catalog() -> tuple[Concept, ...]:
    return _parse_rows()


class Graph:
    """Only positive, typed, source-preserving records enter proof construction."""
    def __init__(self, records=None):
        self.records = tuple(records if records is not None else catalog())
        self.by = {r.ident: r for r in self.records}
        self.aliases = defaultdict(set)
        self.parents = defaultdict(set)
        self.facts = defaultdict(list)
        self.inverse = defaultdict(set)
        for r in self.records:
            for a in (r.ident, *r.aliases):
                self.aliases[a].add(r.ident)
            self.parents[r.ident].add(r.category)
            for role, value in r.facts:
                self.facts[r.ident, role].append(value)
        if len(self.by) != len(self.records):
            raise ValueError("duplicate concept")
        if any(len(v) != 1 for v in self.aliases.values()):
            raise ValueError("ambiguous alias")
        for child, parent in PARENT_ROWS.items():
            c = self.identity(child)
            p = self.identity(parent)
            if c == p:
                raise ValueError("self parent")
            self.parents[c].add(p)
        for node in self.parents:
            if self._cyclic(node, frozenset()):
                raise ValueError("cyclic category graph")
        # Index only typed directional relations and canonical literal values.
        # A conflicted direct record is never allowed to create a reverse proof.
        for (subject, role), vs in self.facts.items():
            unique = {self.identity(v) for v in vs}
            if len(unique) == 1:
                self.inverse[role, next(iter(unique))].add(subject)

    def identity(self, s: str) -> str:
        t = key(s)
        names = self.aliases.get(t, ())
        return next(iter(names)) if len(names) == 1 else t

    def known(self, s: str) -> str | None:
        t = self.identity(s)
        return t if t in self.by else None

    def _cyclic(self, n: str, visited: frozenset[str]) -> bool:
        if n in visited:
            return True
        return any(self._cyclic(p, visited | {n}) for p in self.parents.get(n, ()))

    def path(self, subject: str, target: str) -> tuple[str, ...]:
        n = self.known(subject)
        t = self.identity(target)
        if not n or n == t:
            return ()
        queue = [(n,)]
        seen = {n}
        while queue:
            route = queue.pop(0)
            for parent in sorted(self.parents.get(route[-1], ())):
                if parent == t:
                    return (*route, parent)
                if parent not in seen:
                    seen.add(parent)
                    queue.append((*route, parent))
        return ()

    def value(self, subject: str, role: str) -> tuple[str, str] | None:
        n = self.known(subject)
        if not n:
            return None
        # Direct category requests cannot silently choose an ancestor.
        raw = tuple(self.parents.get(n, ())) if role == "category" else self.facts.get((n, role), ())
        unique = {self.identity(v) for v in raw}
        if len(unique) != 1:
            return None
        return n, next(iter(unique))

    def sources(self, role: str, target: str) -> set[str]:
        if role == "category":
            return {r.ident for r in self.records if self.path(r.ident, target)}
        return self.inverse.get((role, self.identity(target)), set())

    def choose_literal(self, value: str, choices) -> int | None:
        hits = [i for i, c in enumerate(choices) if self.identity(c) == self.identity(value)]
        return hits[0] if len(hits) == 1 else None

    def choose_subject(self, n: str, choices) -> int | None:
        return self.choose_literal(n, choices)

    def trace(self, rule, ident, **detail):
        r = self.by[ident]
        return json.dumps(
            {"subject": ident, "domain": r.domain, "source_reference": r.source_url,
             "audit_status": "reference-linked; per-row review not represented",
             "witness": detail, "rule": rule},
            ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )

    def pack(self, i, rule, ident, choices, **detail):
        if i is None:
            return None
        return i, "r44_knowledge_" + rule, self.trace(rule, ident, **detail), key(choices[i])

    @staticmethod
    def witness(record: Concept, description: str) -> tuple[str, ...]:
        """Require complete, disjoint ordered phrase windows and no stray fact.
        Disallow assembling a conclusion from unknown/negated/other subjects.
        """
        text = tokens(description)
        if not text or len(text) > 220:
            return ()
        alternatives = []
        for group in record.features:
            matches = []
            for phrase in group:
                pattern = tokens(phrase)
                k = len(pattern)
                matches.extend((i, i+k, phrase) for i in range(len(text)-k+1)
                               if text[i:i+k] == pattern)
            if not matches or len(matches) > 48:
                return ()
            alternatives.append(tuple(matches))
        budget = [4096]
        def visit(i, used, proof):
            budget[0] -= 1
            if budget[0] <= 0:
                return ()
            if i == len(alternatives):
                if any(w not in FILLERS for j, w in enumerate(text) if j not in used):
                    return ()
                return proof
            for start, end, phrase in alternatives[i]:
                positions = frozenset(range(start, end))
                if not positions & used:
                    if result := visit(i+1, used | positions, (*proof, phrase)):
                        return result
            return ()
        return visit(0, frozenset(), ())

    def diagnose(self, description: str):
        out = []
        for c in self.records:
            if w := self.witness(c, description):
                out.append((c.ident, w))
        return out


@lru_cache(maxsize=1)
def graph() -> Graph:
    return Graph()


def _forward(g, q, choices):
    forms = (
        rf"{ASK}(?: {KIND})? (?:is|are|was|were) (?:the )?({ROLE}) (?:of|for) (.+)",
        rf"{ASK} (?:best |most accurately )?(?:describes|states|identifies) (?:the )?({ROLE}) of (.+)",
        rf"(?:the )?({ROLE}) of (.+?) (?:is|are|was|were)(?: (?:what|which of the following|_+))?",
    )
    for form in forms:
        if m := re.fullmatch(form, q):
            role = ROLE_NAMES[m[1]]
            if pair := g.value(m[2], role):
                n, v = pair
                return g.pack(g.choose_literal(v, choices), "forward", n, choices,
                              relation=role, value=v)
            return None
    if m := re.fullmatch(rf"what (?:does|do|did) (.+?) ({FV})", q):
        subject, role = m[1], FORWARD_VERBS[m[2]]
    elif m := re.fullmatch(r"where (?:is|are) (.+?) (?:located|found)", q):
        subject, role = m[1], "location"
    elif m := re.fullmatch(r"what (?:is|are) (.+?) used for", q):
        subject, role = m[1], "function"
    else:
        return None
    if pair := g.value(subject, role):
        n, v = pair
        return g.pack(g.choose_literal(v, choices), "forward", n, choices,
                      relation=role, value=v)
    return None


def _reverse(g, q, choices):
    if m := re.fullmatch(rf"{ASK}(?: {KIND})? ({RV}) (.+)", q):
        role, target = REVERSE_VERBS[m[1]], m[2]
    elif m := re.fullmatch(rf"{ASK}(?: {KIND})? (?:has|have) (?:the )?({ROLE}) (?:of|equal to) (.+)", q):
        role, target = ROLE_NAMES[m[1]], m[2]
    else:
        return None
    ns = g.sources(role, target)
    if len(ns) != 1:
        return None
    n = next(iter(ns))
    return g.pack(g.choose_subject(n, choices), "inverse", n, choices,
                  relation=role, value=g.identity(target))


def _category(g, q, choices):
    m = re.fullmatch(rf"{ASK}(?: {KIND})? (?:is|are) (?:an? |the )?(?:example|type|kind|subtype|category|member) of (.+)", q)
    if not m:
        return None
    values = [(i, path) for i, c in enumerate(choices) if (path := g.path(c, m[1]))]
    if len(values) != 1:
        return None
    i, path = values[0]
    return g.pack(i, "category_path", path[0], choices, path=path)


def _conjoined(g, q, choices):
    # Explicit two-role conjunction; no arbitrary conjunction over differently
    # scoped subjects. Both paths must terminate at the same identity.
    m = re.fullmatch(rf"{ASK}(?: {KIND})? (?:has|have) (?:the )?({ROLE}) of (.+?) and (?:the )?({ROLE}) of (.+)", q)
    if not m:
        return None
    a, b = ROLE_NAMES[m[1]], ROLE_NAMES[m[3]]
    if a == b:
        return None
    left, right = g.sources(a, m[2]), g.sources(b, m[4])
    both = left & right
    if len(both) != 1:
        return None
    n = next(iter(both))
    return g.pack(g.choose_subject(n, choices), "conjunction", n, choices,
                  relations=((a, g.identity(m[2])), (b, g.identity(m[4]))))


def _definition(g, q, choices):
    # Definition -> description. Every positive description must be complete
    # and unique, including competition with identities absent from choices.
    m = re.fullmatch(rf"{ASK}(?: {KIND})? (?:best |most accurately )?(?:describes|defines|characterizes|explains) (.+)", q)
    if not m:
        m = re.fullmatch(r"(?:what is|what are) (.+)", q)
    if m and (n := g.known(m[1])):
        matches = []
        for i, c in enumerate(choices):
            hits = g.diagnose(c)
            if len(hits) == 1 and hits[0][0] == n:
                matches.append((i, hits[0][1]))
        if len(matches) == 1:
            i, w = matches[0]
            return g.pack(i, "definition", n, choices, features=w)
        return None
    forms = (
        rf"{ASK}(?: {KIND})? (?:best |most accurately )?(?:describes|defines|characterizes|matches|represents|explains|refers to) (.+)",
        rf"{ASK}(?: {KIND})? (?:is|are) (?:defined as|characterized by|described as|illustrated by|exemplified by) (.+)",
        rf"what (?:is|are) (?:the )?{KIND} (?:for|in which|whereby) (.+)",
        rf"(.+?)[.;:]\s*{ASK}(?: {KIND})? (?:is being illustrated|is illustrated|is described|is this)",
        r"(.+?) (?:is|are) (?:called|known as|referred to as)(?: what| which of the following| _+)?",
    )
    for form in forms:
        if m := re.fullmatch(form, q):
            hits = g.diagnose(m[1])
            if len(hits) == 1:
                n, w = hits[0]
                return g.pack(g.choose_subject(n, choices), "identify", n, choices,
                              features=w)
    return None


def _statement(g, q, choices):
    # Entire candidate must parse as one explicitly positive relationship.
    # Unknown candidate facts, including absent negative facts, stay unknown.
    m = re.fullmatch(rf"{ASK} (?:statement|description) about (.+?) (?:is|are) (?:correct|true|accurate)", q)
    if not m or not (n := g.known(m[1])):
        return None
    verified = []
    for i, raw in enumerate(choices):
        c = norm(raw).rstrip(".?!")
        if m := re.fullmatch(rf"(?:the )?({ROLE}) of (.+?) (?:is|are) (.+)", c):
            role, subject, value = ROLE_NAMES[m[1]], m[2], m[3]
        elif m := re.fullmatch(rf"(.+?) ({RV}) (.+)", c):
            subject, role, value = m[1], REVERSE_VERBS[m[2]], m[3]
        else:
            continue
        if g.known(subject) != n:
            continue
        if role == "category":
            holds = g.path(n, value)
        else:
            holds = g.value(n, role) == (n, g.identity(value))
        if holds:
            verified.append((i, role, g.identity(value)))
    if len(verified) == 1:
        i, role, value = verified[0]
        return g.pack(i, "statement", n, choices, relation=role, value=value)
    return None


def _raw(question, choices):
    if (not isinstance(question, str) or not 1 <= len(question) <= MAX_TEXT
            or not isinstance(choices, (list, tuple)) or not 2 <= len(choices) <= MAX_CHOICES
            or not all(isinstance(x, str) and 1 <= len(x) <= MAX_TEXT for x in choices)):
        return None
    q = norm(question).strip(" ?!.:")
    if not q or len({key(x) for x in choices}) != len(choices):
        return None
    g = graph()
    # No negative/conditional question direction. Definition descriptions may
    # contain explicitly declared negation (e.g. absence of a property) and
    # are considered only by the exhaustive feature parser below.
    polarity_q = re.sub(r"\bfalse (?:positives?|negatives?)\b", "", q)
    if POLARITY.search(polarity_q):
        if re.match(rf"{ASK}(?: {KIND})? (?:best )?(?:describes|defines|characterizes|represents|refers to) ", q):
            return _definition(g, q, choices)
        return None
    results = []
    for solve in (_conjoined, _forward, _reverse, _category, _definition, _statement):
        if proof := solve(g, q, choices):
            results.append(proof)
    if not results or len({p[0] for p in results}) != 1:
        return None
    return results[0]


def infer(question, choices, *, numeric_only=False):
    """R43 registry adapter. Reversal equivalence is checked locally too."""
    if numeric_only:
        return None
    try:
        a = _raw(question, choices)
        if a is None:
            return None
        b = _raw(question, tuple(reversed(choices)))
        if b != (len(choices)-1-a[0], *a[1:]):
            return None
        return a
    except (ValueError, TypeError, IndexError, KeyError, RecursionError, re.error):
        return None
