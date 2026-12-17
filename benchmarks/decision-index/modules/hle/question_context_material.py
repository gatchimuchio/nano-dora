from __future__ import annotations

from dataclasses import dataclass
from typing import Any


MODULE_ID = "hle.question_context_material"
DATASET_ID = "hle-multichoice-v1.1-canonical-decline-509"
MIN_QUESTION_CHARS = 1024
QUESTION_PROMPT = (
    "Select the best answer to the complete question text in the supplied source material."
)


@dataclass(frozen=True)
class ContextPreparation:
    question: Any
    materials: Any
    observation: dict[str, Any]


def prepare(question: Any, materials: Any) -> ContextPreparation:
    """Preserve unusually long HLE question text through the material input path."""
    base = {
        "module": MODULE_ID,
        "scope": DATASET_ID,
        "source_question_chars": len(question) if isinstance(question, str) else None,
        "original_question_preserved_in_material": False,
    }
    if not isinstance(question, str) or not question.strip():
        return ContextPreparation(question, materials, {
            **base,
            "status": "INVALID_QUESTION_FAIL_OPEN",
        })
    if not isinstance(materials, list):
        return ContextPreparation(question, materials, {
            **base,
            "status": "INVALID_MATERIALS_FAIL_OPEN",
        })
    if len(materials) >= 64:
        return ContextPreparation(question, list(materials), {
            **base,
            "status": "MATERIAL_LIMIT_FAIL_OPEN",
        })
    if len(question) < MIN_QUESTION_CHARS:
        return ContextPreparation(question, list(materials), {
            **base,
            "status": "NO_CHANGE_BELOW_LENGTH_THRESHOLD",
        })

    source_material = {
        "識別子": "hle-complete-question-text",
        "題名": "Complete HLE question text",
        "本文": question,
    }
    prepared_materials = [*materials, source_material]
    return ContextPreparation(QUESTION_PROMPT, prepared_materials, {
        **base,
        "status": "QUESTION_PRESERVED_AS_SOURCE_MATERIAL",
        "original_question_preserved_in_material": True,
        "added_material_count": 1,
    })
