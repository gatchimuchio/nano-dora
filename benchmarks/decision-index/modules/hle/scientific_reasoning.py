from __future__ import annotations

from dataclasses import dataclass
from typing import Any


MODULE_ID = "hle.scientific_reasoning"
DATASET_ID = "hle-multichoice-v1.1-canonical-decline-509"


@dataclass(frozen=True)
class ScientificActivation:
    enabled: bool
    observation: dict[str, Any]


def activate(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
) -> ScientificActivation:
    """Select the existing general scientific core for HLE-scoped inputs.

    No benchmark-specific answer rule or GPQA module is imported here. The
    ScientificCore still verifies any proposal through the existing judgment
    loop, and unsupported input shapes leave the ordinary core path unchanged.
    """
    if (not isinstance(question, str) or not question.strip()
            or not isinstance(candidates, list) or not 2 <= len(candidates) <= 26
            or any(not isinstance(text, str) or not text.strip() for text in candidates)
            or not isinstance(materials, list) or len(materials) > 64):
        return ScientificActivation(False, {
            "module": MODULE_ID,
            "status": "INVALID_INPUT_SHAPE_FAIL_OPEN",
            "dataset_scope": DATASET_ID,
        })
    return ScientificActivation(True, {
        "module": MODULE_ID,
        "status": "GENERAL_SCIENTIFIC_CORE_ENABLED",
        "dataset_scope": DATASET_ID,
        "candidate_count": len(candidates),
        "material_count": len(materials),
        "gpqa_specific_module_imported": False,
    })
