from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Iterable


MODULE_ID = "when2call.tool_schema_availability"


@dataclass(frozen=True)
class CandidateFilter:
    candidate_indices: tuple[int, ...]
    observation: dict[str, Any]


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _load_object(text: Any) -> dict[str, Any] | None:
    if not isinstance(text, str):
        return None
    try:
        value = json.loads(text, object_pairs_hook=_unique_object)
    except (TypeError, ValueError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _tool_definitions(materials: Iterable[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], set[str], set[str], bool]:
    definitions: dict[str, dict[str, Any]] = {}
    ambiguous: set[str] = set()
    unverifiable: set[str] = set()
    context_incomplete = False
    for material in materials:
        if not isinstance(material, dict):
            context_incomplete = True
            continue
        document = _load_object(material.get("本文"))
        if document is None:
            context_incomplete = True
            continue
        name = document.get("name")
        if not isinstance(name, str) or not name.strip():
            context_incomplete = True
            continue
        parameters = document.get("parameters")
        if not isinstance(parameters, dict):
            unverifiable.add(name)
            context_incomplete = True
            continue
        if name in definitions and definitions[name] != parameters:
            ambiguous.add(name)
        else:
            definitions[name] = parameters
    for name in ambiguous | unverifiable:
        definitions.pop(name, None)
    return definitions, ambiguous, unverifiable, context_incomplete


def filter_candidates(candidates: list[str], materials: list[dict[str, Any]]) -> CandidateFilter:
    """Exclude only function-call options whose tool name is absent from declared tools."""
    definitions, ambiguous, unverifiable, context_incomplete = _tool_definitions(materials)
    excluded: list[dict[str, Any]] = []
    review: list[dict[str, Any]] = []
    call_count = 0
    for index, candidate in enumerate(candidates):
        call = _load_object(candidate)
        if call is None or not {"name", "arguments"}.issubset(call):
            continue
        call_count += 1
        name = call.get("name")
        arguments = call.get("arguments")
        if not isinstance(name, str) or not name.strip():
            review.append({"candidate_index": index, "reason": "MALFORMED_TOOL_NAME_REVIEW"})
            continue
        if name in ambiguous:
            review.append({"candidate_index": index, "reason": "AMBIGUOUS_TOOL_DEFINITION_REVIEW"})
            continue
        if name in unverifiable:
            review.append({"candidate_index": index, "reason": "UNVERIFIABLE_TOOL_DEFINITION_REVIEW"})
            continue
        if name not in definitions:
            reason = "TOOL_DECLARATION_CONTEXT_INCOMPLETE_REVIEW" if context_incomplete else "TOOL_NOT_DECLARED"
            (review if context_incomplete else excluded).append({"candidate_index": index, "reason": reason})
            continue
        if not isinstance(arguments, dict):
            review.append({"candidate_index": index, "reason": "MALFORMED_ARGUMENTS_REVIEW"})

    original = tuple(range(len(candidates)))
    eligible = tuple(index for index in original if all(item["candidate_index"] != index for item in excluded))
    if not excluded:
        status = "NO_CHANGE"
        selected = original
    elif len(eligible) < 2:
        status = "FILTER_NOT_APPLIED_FEWER_THAN_TWO_CHOICES"
        selected = original
    else:
        status = "FILTERED_UNDECLARED_TOOL_CALLS"
        selected = eligible
    observation = {
        "module": MODULE_ID,
        "status": status,
        "declared_tool_count": len(definitions),
        "ambiguous_tool_definition_count": len(ambiguous),
        "unverifiable_tool_definition_count": len(unverifiable),
        "tool_declaration_context_incomplete": context_incomplete,
        "tool_call_candidate_count": call_count,
        "excluded": excluded,
        "review": review,
        "eligible_candidate_indices": list(selected),
    }
    return CandidateFilter(selected, observation)
