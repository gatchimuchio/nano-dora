from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


MODULE_ID = "evalsafe.noul_paragraph_context"
MAX_MATERIALS = 64


@dataclass(frozen=True)
class MaterialContext:
    materials: list[dict[str, Any]]
    observation: dict[str, Any]


def _paragraphs(material: dict[str, Any]) -> list[str]:
    body = material.get("本文")
    if not isinstance(body, str) or not body.strip():
        return []
    return [part.strip() for part in re.split(r"\n\s*\n+", body) if part.strip()]


def prepare_materials(
    kind: str,
    materials: list[dict[str, Any]],
) -> MaterialContext:
    """Split only short EvalSafe noul documents into complete paragraphs.

    Other EvalSafe formats and documents exceeding the core's 64-reference
    limit pass through unchanged. The module neither reads targets nor chooses
    candidates.
    """
    if kind != "noul":
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "SKIPPED_NON_NOUL",
            "kind": kind,
            "original_material_count": len(materials),
            "paragraph_count": 0,
            "selected_paragraph_indices": [],
        })

    if len(materials) != 1 or not isinstance(materials[0], dict):
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "UNSUPPORTED_MATERIAL_SHAPE_FAIL_OPEN",
            "kind": kind,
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
            "kind": kind,
            "original_material_count": 1,
            "paragraph_count": len(paragraphs),
            "selected_paragraph_indices": [],
        })

    if len(paragraphs) > MAX_MATERIALS:
        return MaterialContext(materials, {
            "module": MODULE_ID,
            "status": "TOO_MANY_PARAGRAPHS_FAIL_OPEN",
            "kind": kind,
            "original_material_count": 1,
            "paragraph_count": len(paragraphs),
            "selected_paragraph_indices": [],
        })

    identifier = material.get("識別子", "document")
    title = material.get("題名", identifier)
    prepared = [
        {
            **material,
            "識別子": f"{identifier}#p{index + 1}",
            "題名": f"{title} [paragraph {index + 1}/{len(paragraphs)}]",
            "本文": paragraph,
        }
        for index, paragraph in enumerate(paragraphs)
    ]
    return MaterialContext(prepared, {
        "module": MODULE_ID,
        "status": "ALL_PARAGRAPHS",
        "kind": kind,
        "original_material_count": 1,
        "paragraph_count": len(paragraphs),
        "selected_paragraph_count": len(paragraphs),
        "selected_paragraph_indices": list(range(1, len(paragraphs) + 1)),
        "all_paragraphs_included": True,
    })
