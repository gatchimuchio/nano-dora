# SPDX-License-Identifier: Apache-2.0
"""Optional source-only semantic retrieval index.

The index points to original records, including negative and conflicting
observations. It stores no requests, candidates, answers or proof results.
An exact key is only a retrieval aid and never an entailment.
"""
from collections import defaultdict
import re
import unicodedata


def key(text):
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",text).casefold()))


def definition_keys(d):
    yield d.term+" definition"
    desc=d.description
    if desc.relation=="change":
        a,b=(("gaseous state" if x=="gas" else x+" state" if x in {"liquid","solid"} else x) for x in desc.fields)
        yield f"change from {a} to {b}"
    elif desc.relation=="transfer":
        yield f"transfer {desc.fields[0]} from {desc.fields[1]} to {desc.fields[2]}"
    elif desc.relation in {"difference","sum","ratio","product","subtraction"}:
        yield f"{desc.relation} {desc.fields[0]} {desc.fields[1]} definition"
    elif desc.relation=="definition":
        yield " ".join(desc.fields)+" definition"


class 構造参照索引:
    def __init__(self,records):
        from .definition_memory import parse_definitions
        from .semantic_memory import parse_text
        from .predicate_memory import parse_auxiliary
        from .fact_graph import parse_facts
        from .reasoning_memory import unscoped
        postings=defaultdict(set)
        for i,r in enumerate(records):
            if not unscoped(r):
                continue
            keys=set()
            for d in parse_definitions(r.識別子,r.内容):
                keys.update(definition_keys(d))
            nominal,rules=parse_auxiliary(r.識別子,r.内容)
            for w in (*parse_text(r.識別子,r.内容),*nominal):
                p=w.clause
                verb=p.predicate.removeprefix("nominal:")
                keys.update((f"{p.subject} {verb}",f"{verb} {p.object}"))
                # Inverse copular identification is a search expansion only.
                if p.predicate=="be":
                    keys.update((f"{p.object} be",f"be {p.subject}"))
            for rule in rules:
                keys.add(f"{rule.predicate} {rule.object}")
            for f in parse_facts(r.識別子,r.内容):
                label={"member":"classification","subclass":"classification","inside":"location","greater than":"comparison","name":"name"}.get(f.relation)
                if label:
                    keys.update((f"{f.subject} {label}",f"{f.object} {label}"))
            for q in set(map(key,keys)):
                if q:
                    postings[q].add(i)
        self._postings={q:tuple(sorted(rows)) for q,rows in postings.items()}

    def positions(self,query,limit):
        # Refuse to prefer an arbitrarily truncated exact-match bucket.
        # The ordinary lexical route remains available for broad queries.
        rows=self._postings.get(key(query),())
        return rows if 0<len(rows)<=limit else ()
