# SPDX-License-Identifier: Apache-2.0
"""Source-bound proposition inference shared by ordinary scientific requests.

No embedded domain facts: all witnesses come from this request's sources.
Only the existing typed relation grammars license a conclusion. There is no
similarity scoring, single-option query, or cross-request decision memory.
"""
from dataclasses import dataclass
import re
from .fact_graph import FactGraph, parse_facts, proposition
from .predicate_memory import PredicateGraph, PredicateProof, parse_auxiliary
from .semantic_memory import hypotheses, parse_text
from .reasoning_memory import unscoped
from .logic_memory import LogicMemory, parse_text as parse_logic, request as logic_request
from .qualitative_perturbation import (request as perturbation_request,
                                      parse_source as perturbation_source,
                                      prove as perturbation_proof)
from .definition_memory import (_term as definition_term, describe, parse_definitions,
                                request as definition_request)

# A benchmark mirror/answer page is not independent scientific evidence.
_EVAL_SOURCE = re.compile(r"\b(?:gpqa|benchmark (?:answers|solutions)|answer key|"
                          r"multiple.choice (?:questions|answers|quiz))\b", re.I)


@dataclass(frozen=True)
class SourceProof:
    index: int
    law: str
    conclusion: str
    trace: tuple[str, ...]
    direct: bool = False


def _normal(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def prove_reference_relations(question, choices, references):
    choices = tuple(choices)
    if len(choices) != len(set(choices)) or not references or len(references) > 256:
        return None
    q = _normal(question)
    records = {}
    for record in references:
        if not unscoped(record) or not 0 < record.信頼 <= 1 or len(record.内容) > 120000:
            continue
        if _EVAL_SOURCE.search(record.対象 + " " + record.由来 + " " + record.内容):
            continue
        if q and f" {q} " in f" {_normal(record.内容)} ":
            continue
        previous = records.get(record.識別子)
        if previous is not None and previous != record:
            return None
        records[record.識別子] = record
    if not records:
        return None
    # Preparse the question and options before extracting evidence, preventing
    # facts from deciding how a requested proposition should be interpreted.
    factual = tuple(proposition(question, choice) for choice in choices)
    predicates = hypotheses(question, choices)
    definition = definition_request(question, choices)
    perturbation = perturbation_request(question, choices)
    # Reuse the existing bounded ground-rule engine for conclusions about
    # independently retrieved premises. Premises embedded in the request
    # belong to the core-owned logic route, not this source-only adapter.
    logical = logic_request(question, choices)
    if logical and (logical[1] or logical[2] or len(set(logical[0])) != len(choices)):
        logical = None
    if not (all(factual) and len(set(factual)) == len(choices)) and not predicates and not logical and not definition and not perturbation:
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
    if definition:
        # The core-owned definition grammar accepts only complete descriptions
        # and preserves operator/endpoint roles. Do not infer from overlap or
        # an absent definition. Gather every rival and explicit refutation
        # before the common uniqueness/contradiction check.
        observations = tuple(w for key, r in sorted(records.items())
                             for w in parse_definitions(key, r.内容))
        results = []
        for choice in choices:
            if definition.mode == "name":
                term, description = definition_term(choice), definition.description
            else:
                term, description = definition.term, describe(choice)
            matches = tuple(w for w in observations if w.term == term and w.description == description)
            results.append(PredicateProof(tuple(w for w in matches if w.positive),
                                          tuple(w for w in matches if not w.positive)))
        outcomes.append(("source_explicit_definition_relation", results))
    if logical:
        rows = [parse_logic(key, r.内容) for key, r in sorted(records.items())]
        closure = LogicMemory(
            (fact for fs, _ in rows for fact in fs),
            (rule for _, rs in rows for rule in rs),
        ).close()
        # Activate this route only for an actual multi-witness derivation.
        # Once active, direct rivals and refutations must also participate
        # in the uniqueness and contradiction audit.
        if any(len(closure.get(p, ())) > 1 for p in logical[0]):
            outcomes.append(("source_explicit_ground_rule_closure", [
                PredicateProof(closure.get(p, ()), closure.get(p.complement(), ()))
                for p in logical[0]
            ]))
    if perturbation:
        results = perturbation_proof(perturbation, (
            w for key, r in sorted(records.items()) for w in perturbation_source(key, r.内容)))
        if results is not None:
            outcomes.append(("source_explicit_qualitative_perturbation", results))
    supported, refuted, direct_support = set(), set(), set()
    witnesses = {}
    for law, results in outcomes:
        for i, proof in enumerate(results):
            if proof.supported:
                supported.add(i)
                witnesses.setdefault(i, []).append((law, proof.supported))
                if law in {"source_explicit_relation_closure", "source_explicit_ground_rule_closure", "source_explicit_qualitative_perturbation"} and len(proof.supported) == 1:
                    direct_support.add(i)
                elif law == "source_explicit_definition_relation":
                    direct_support.add(i)
                elif law == "source_explicit_predicate_closure" and any(
                    getattr(w, "clause", None) == predicates[i] for w in proof.supported
                ):
                    direct_support.add(i)
            if proof.contradicted:
                refuted.add(i)
    if len(supported) != 1 or supported & refuted:
        return None
    index = next(iter(supported))
    law = witnesses[index][0][0]
    trace = tuple(dict.fromkeys(f"{w.source} ({records[w.source].由来}): {w.span}"
                                for _, proof in witnesses[index] for w in proof))
    return SourceProof(index, law, choices[index], trace, index in direct_support) if trace else None
