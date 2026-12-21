# SPDX-License-Identifier: Apache-2.0
"""Source-bound proposition inference shared by ordinary scientific requests.

No embedded domain facts: all witnesses come from this request's sources.
Only the existing typed relation grammars license a conclusion. There is no
similarity scoring, single-option query, or cross-request decision memory.
"""
from dataclasses import dataclass
import re
from .fact_graph import FactGraph, parse_facts, proposition
from .predicate_memory import PredicateGraph, parse_auxiliary
from .semantic_memory import hypotheses, parse_text
from .reasoning_memory import unscoped
from .definition_memory import request as definition_request, parse_definitions, describe, _term
from minidora.参照 import 参照記録

# A benchmark mirror/answer page is not independent scientific evidence.
_EVAL_SOURCE = re.compile(r"\b(?:gpqa|benchmark (?:answers|solutions)|answer key|"
                          r"multiple.choice (?:questions|answers|quiz))\b", re.I)


@dataclass(frozen=True)
class SourceProof:
    index: int
    law: str
    conclusion: str
    trace: tuple[str, ...]


def _normal(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def independent_records(question, references):
    """Reject evaluation-derived or duplicated/conflicting observations.
    Never rely on a source that repeats the entire posed question.
    """
    if len(references) > 256:
        return ()
    q = _normal(question)
    records = {}
    for record in references:
        if not 0 < record.信頼 <= 1 or len(record.内容) > 120000:
            continue
        if _EVAL_SOURCE.search(record.対象 + " " + record.由来 + " " + record.内容):
            continue
        if q and f" {q} " in f" {_normal(record.内容)} ":
            continue
        old = records.get(record.識別子)
        if old is not None and old != record:
            return ()
        records[record.識別子] = record
    return tuple(records.values())


def _explicit_premises(question):
    # Do not discard a scenario or a qualifier. Each preceding complete
    # sentence must have a supported, explicit proposition grammar.
    chunks = re.split(r"(?<=[.!?])\s+|\n+", question.strip())
    if len(chunks) < 2 or len(chunks) > 12 or not chunks[-1].endswith("?"):
        return question, ()
    facts = []
    for i, clause in enumerate(chunks[:-1]):
        if not clause.endswith(".") or len(clause)>350:
            return question, ()
        name=f"input:premise:{i}"
        if not (tuple(parse_facts(name, clause)) or parse_text(name, clause)
                or any(parse_auxiliary(name, clause))
                or parse_definitions(name, clause)):
            return question, ()
        facts.append(参照記録(name, "Explicit request premise", clause,
                              "current request", "nanoDora input premise"))
    return chunks[-1], tuple(facts)


@dataclass(frozen=True)
class DefinitionEvidence:
    supported: tuple
    contradicted: tuple


def prove_reference_relations(question, choices, references):
    choices = tuple(choices)
    if len(choices) != len(set(choices)) or len(references) > 256:
        return None
    records = {r.識別子:r for r in independent_records(question, references) if unscoped(r)}
    target, premises = _explicit_premises(question)
    for r in premises:
        if r.識別子 in records:
            return None
        records[r.識別子]=r
    if not records:
        return None
    # Preparse the question and options before extracting evidence, preventing
    # facts from deciding how a requested proposition should be interpreted.
    factual = tuple(proposition(target, choice) for choice in choices)
    predicates = hypotheses(target, choices)
    definition = definition_request(target, choices)
    if not (all(factual) and len(set(factual)) == len(choices)) and not predicates and definition is None:
        return None
    facts = tuple(f for key, r in sorted(records.items()) for f in parse_facts(key, r.内容))
    outcomes = []
    if all(factual) and len(set(factual)) == len(choices):
        graph = FactGraph(facts)
        outcomes.append(("source_explicit_relation_closure", [graph.prove(p) for p in factual]))
    if predicates:
        auxiliary = [parse_auxiliary(key, r.内容) for key, r in sorted(records.items())]
        clauses = [w for key, r in sorted(records.items()) for w in parse_text(key, r.内容)]
        clauses += [w for nominal, _ in auxiliary for w in nominal]
        graph = PredicateGraph(clauses, [rule for _, rules in auxiliary for rule in rules], facts)
        outcomes.append(("source_explicit_predicate_closure", [graph.prove(p) for p in predicates]))
    if definition is not None:
        facts_def=tuple(d for key,r in sorted(records.items()) for d in parse_definitions(key,r.内容))
        results=[]
        for choice in choices:
            key=(_term(choice),definition.description) if definition.mode=="name" else (definition.term,describe(choice))
            ds=tuple(d for d in facts_def if (d.term,d.description)==key)
            results.append(DefinitionEvidence(tuple(d for d in ds if d.positive),tuple(d for d in ds if not d.positive)))
        outcomes.append(("source_explicit_definition_closure",results))
    supported, refuted = set(), set()
    witnesses = {}
    for law, results in outcomes:
        for i, proof in enumerate(results):
            if proof.supported:
                supported.add(i)
                witnesses.setdefault(i, []).append((law, proof.supported))
            if proof.contradicted:
                refuted.add(i)
    if len(supported) != 1 or supported & refuted:
        return None
    index = next(iter(supported))
    law = witnesses[index][0][0]
    trace = tuple(dict.fromkeys(f"{w.source} ({records[w.source].由来}): {w.span}"
                                for _, proof in witnesses[index] for w in proof))
    return SourceProof(index, law, choices[index], trace) if trace else None
