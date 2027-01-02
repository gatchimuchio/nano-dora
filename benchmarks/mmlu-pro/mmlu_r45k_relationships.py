# SPDX-License-Identifier: Apache-2.0
"""R45 typed knowledge proofs, combining R44 competitors with new facts.

R44 registered inference is not modified. This reader proves only a new
identity or an explicitly added category edge, never an unsupported
assertion. Complete matches and unique answers are required.
"""
from __future__ import annotations
from collections import defaultdict
from functools import lru_cache
import json
import re
from unicodedata import normalize

import mmlu_r44k_relationships as base
from mmlu_r45k_catalog import parse_new, PARENTS, periodic_elements

class Graph(base.Graph):
    def __init__(self):
        new = parse_new()
        super().__init__(records=(*base.catalog(), *new))
        self.new_ids = frozenset(r.ident for r in new)
        self.new_edges = frozenset((self.identity(c), self.identity(p)) for c,p in PARENTS.items())
        for c,p in self.new_edges:
            if c == p:
                raise ValueError("self parent")
            self.parents[c].add(p)
        if any(self._cyclic(n, frozenset()) for n in self.parents):
            raise ValueError("cyclic category graph")
        # A complete first feature must be present, hence this inverted
        # token index cannot remove a valid definition witness.
        self.atom_names = {}
        self.atom_numbers = {}
        self.atom_symbols = {}
        for ident, name, aliases, number, symbol in periodic_elements():
            for a in (ident, *aliases):
                self.atom_names[a] = (ident, number, symbol)
            self.atom_numbers[number] = ident
            self.atom_symbols[symbol] = ident
        self.first_token = defaultdict(set)
        for r in self.records:
            if r.ident in self.atom_names:
                continue  # atomic symbols must not pass through case folding
            for phrase in r.features[0]:
                self.first_token[base.tokens(phrase)[0]].add(r.ident)

    @lru_cache(maxsize=4096)
    def diagnose(self, description: str):
        candidates=set()
        for token in base.tokens(description):
            candidates.update(self.first_token.get(token, ()))
        results=[]
        for ident in sorted(candidates):
            if w := self.witness(self.by[ident], description):
                results.append((ident,w))
        return tuple(results)

    def pack(self, i, rule, ident, choices, **detail):
        if i is None:
            return None
        # Keep old proof ownership. Any extra category proof incorporates a
        # new edge; other proof methods must explicitly identify a new node.
        path=detail.get("path", ())
        new = ident in self.new_ids or any((a,b) in self.new_edges for a,b in zip(path,path[1:]))
        prefix = "r45_knowledge_" if new else "r44_knowledge_"
        return i, prefix+rule, self.trace(rule, ident, **detail), base.key(choices[i])

    def trace(self, rule, ident, **detail):
        r=self.by[ident]
        result={"subject": ident, "domain": r.domain, "source_reference":r.source_url,
                "audit_status":"reference-linked; per-row review not represented",
                "witness":detail, "rule":rule}
        route=detail.get("path", ())
        added=[(a,b) for a,b in zip(route, route[1:]) if (a,b) in self.new_edges]
        if added:
            result["r45_category_edges"]=added
            result["category_edge_audit"]="authored, unverified taxonomy links"
        return json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))

    def exact_atom(self, question, choices):
        # Normalize spacing and punctuation only. A chemical symbol's case
        # has meaning, unlike a prose concept's capitalization.
        q=re.sub(r"\s+"," ",normalize("NFKC",question)).strip(" ?.")
        if len(set(choices)) != len(choices):
            return None
        m = re.fullmatch(r"(?:what (?:is|was)|which of the following is) (?:the )?(atomic number|chemical symbol) (?:of|for) (.+)",q,re.I)
        if m:
            kind, name=m[1].casefold(),base.key(m[2])
            fact=self.atom_names.get(name)
            if not fact:
                return None
            ident,number,symbol=fact
            expected=str(number) if kind=="atomic number" else symbol
            hits=[i for i,x in enumerate(choices) if x.strip()==expected]
            if len(hits)!=1:
                return None
            i=hits[0]
            rule="atomic_number" if kind=="atomic number" else "atomic_symbol"
            return i,"r45_knowledge_"+rule,self.trace(rule,ident,relation=kind,value=expected),expected
        # Preserve the exact captured symbol, while matching prose case-insensitively.
        m=re.fullmatch(r"(?:which (?:of the following )?element (?:has|is characterized by)|what is the element with) (?:the )?(atomic number|chemical symbol)(?: of)? (\w+)",q,re.I)
        if m:
            kind,value=m[1].casefold(),m[2]
            if kind=="atomic number":
                if not re.fullmatch(r"[1-9][0-9]{0,2}",value):
                    return None
                ident=self.atom_numbers.get(int(value))
                rule="atomic_number_inverse"
            else:
                ident=self.atom_symbols.get(value)
                rule="atomic_symbol_inverse"
            if ident is None:
                return None
            if len({base.key(c) for c in choices}) != len(choices):
                return None
            i=self.choose_subject(ident,choices)
            if i is None:
                return None
            return i,"r45_knowledge_"+rule,self.trace(rule,ident,relation=kind,value=value),base.key(choices[i])
        return None

@lru_cache(maxsize=1)
def graph():
    return Graph()

def _raw(question, choices):
    if (not isinstance(question,str) or not 1 <= len(question) <= base.MAX_TEXT
            or not isinstance(choices,(list,tuple)) or not 2 <= len(choices) <= base.MAX_CHOICES
            or not all(isinstance(x,str) and 1 <= len(x) <= base.MAX_TEXT for x in choices)):
        return None
    g=graph()
    q=base.norm(question).strip(" ?!.:")
    if not q:
        return None
    polarity_q=re.sub(r"\bfalse (?:positives?|negatives?)\b","",q)
    if not base.POLARITY.search(polarity_q):
        if atom := g.exact_atom(question,choices):
            return atom
    if len({base.key(x) for x in choices}) != len(choices):
        return None
    # An explicit negation/contrast inside an entire recorded subject or
    # witness is safe, but not a negative/conditional question direction.
    # These whole-clause parsers admit only literal graph identities/values
    # or complete feature witnesses, never a complement of a fact.
    solvers = (base._conjoined,base._forward,base._reverse,base._definition)
    if not base.POLARITY.search(polarity_q):
        solvers = (*solvers,base._category,base._statement)
    results=[p for solve in solvers if (p:=solve(g,q,choices))]
    if not results or len({p[0] for p in results}) != 1:
        return None
    return next((p for p in results if p[1].startswith("r45_knowledge_")),None)

def infer(question, choices, *, numeric_only=False):
    """Registry-compatible four-tuple; both choice orders must agree."""
    if numeric_only:
        return None
    try:
        a=_raw(question,choices)
        if a is None:
            return None
        b=_raw(question,tuple(reversed(choices)))
        return a if b==(len(choices)-1-a[0],*a[1:]) else None
    except (ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
        return None
