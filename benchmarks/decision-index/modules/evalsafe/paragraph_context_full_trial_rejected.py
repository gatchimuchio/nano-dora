from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any


MODULE_ID = "evalsafe.paragraph_context"
MAX_MATERIALS = 64
_TOKEN = re.compile(r"[\w]+", re.UNICODE)
_STOPWORDS = frozenset(
    "a an and are as at be been being by for from had has have he her hers him his "
    "i if in into is it its of on or our ours she that the their theirs them they "
    "this to was we were what when where which who will with would you your yours".split()
)


@dataclass(frozen=True)
class MaterialContext:
    materials: list[dict[str, Any]]
    observation: dict[str, Any]


def _terms(text: str) -> list[str]:
    return [
        token.casefold()
        for token in _TOKEN.findall(text)
        if len(token) > 1 and token.casefold() not in _STOPWORDS
    ]


def _paragraphs(material: dict[str, Any]) -> list[str]:
    body = material.get("本文")
    if not isinstance(body, str) or not body.strip():
        return []
    return [part.strip() for part in re.split(r"\n\s*\n+", body) if part.strip()]


def _rank_paragraphs(
    question: str,
    candidates: list[str],
    paragraphs: list[str],
    limit: int,
) -> list[int]:
    documents = [Counter(_terms(paragraph)) for paragraph in paragraphs]
    lengths = [sum(counts.values()) for counts in documents]
    average_length = sum(lengths) / max(1, len(lengths))
    document_frequency: Counter[str] = Counter()
    for document in documents:
        document_frequency.update(document.keys())

    query = Counter(_terms(question))
    option_terms = {term for candidate in candidates for term in _terms(candidate)}
    for term in option_terms:
        query[term] = max(query[term], 0.25)

    total = len(paragraphs)
    scored: list[tuple[float, int]] = []
    for index, document in enumerate(documents):
        score = 0.0
        for term, weight in query.items():
            frequency = document.get(term, 0)
            if frequency == 0:
                continue
            inverse_frequency = math.log(
                1
                + (total - document_frequency[term] + 0.5)
                / (document_frequency[term] + 0.5)
            )
            length_factor = 0.25 + 0.75 * lengths[index] / max(average_length, 1)
            score += (
                weight
                * inverse_frequency
                * (frequency * 2.2)
                / (frequency + 1.2 * length_factor)
            )
        scored.append((score, index))

    if not scored or max(score for score, _ in scored) <= 0:
        return []
    highest = sorted(scored, reverse=True)[:limit]
    return [index for _, index in sorted(highest, key=lambda row: row[1])]


def prepare_materials(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
) -> MaterialContext:
    """Expose EvalSafe document paragraphs as separate evidence references.

    The full document is split only at blank-line paragraph boundaries. For
    documents exceeding the core's 64-reference limit, lexical BM25 retrieval
    selects at most 64 paragraphs. If the expected single-document shape or
    retrieval evidence is absent, the original materials pass through unchanged.
    This function does not inspect targets or choose a candidate.
    """
    if len(materials) != 1 or not isinstance(materials[0], dict):
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "UNSUPPORTED_MATERIAL_SHAPE_FAIL_OPEN",
            "original_material_count": len(materials),
            "paragraph_count": 0,
            "selected_paragraph_indices": [],
        })

    material = materials[0]
    paragraphs = _paragraphs(material)
    if len(paragraphs) < 2:
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "UNCHANGED_INSUFFICIENT_PARAGRAPHS",
            "original_material_count": 1,
            "paragraph_count": len(paragraphs),
            "selected_paragraph_indices": [],
        })

    if len(paragraphs) <= MAX_MATERIALS:
        selected = list(range(len(paragraphs)))
        status = "ALL_PARAGRAPHS"
    else:
        selected = _rank_paragraphs(question, candidates, paragraphs, MAX_MATERIALS)
        if not selected:
            return MaterialContext(materials, {
                "module": MODULE_ID,
                "status": "NO_RETRIEVAL_MATCH_FAIL_OPEN",
                "original_material_count": 1,
                "paragraph_count": len(paragraphs),
                "selected_paragraph_indices": [],
            })
        status = "BM25_TOP64"

    identifier = material["識別子"]
    title = material.get("題名", identifier)
    source = material.get("出典", "利用者提供")
    prepared = [
        {
            "識別子": f"{identifier}#p{index + 1}",
            "題名": f"{title} [paragraph {index + 1}/{len(paragraphs)}]",
            "本文": paragraphs[index],
            "出典": source,
        }
        for index in selected
    ]
    if len(prepared) > MAX_MATERIALS:
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "MATERIAL_LIMIT_FAIL_OPEN",
            "original_material_count": 1,
            "paragraph_count": len(paragraphs),
            "selected_paragraph_indices": [],
        })

    return MaterialContext(prepared, {
        "module": MODULE_ID,
        "status": status,
        "original_material_count": 1,
        "paragraph_count": len(paragraphs),
        "selected_paragraph_count": len(selected),
        "selected_paragraph_indices": [index + 1 for index in selected],
        "all_paragraphs_included": len(selected) == len(paragraphs),
    })
