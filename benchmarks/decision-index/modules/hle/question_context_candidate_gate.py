from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Callable


MODULE_ID = "hle.question_context_candidate_gate"
DATASET_ID = "hle-multichoice-v1.1-canonical-decline-509"
MIN_QUESTION_CHARS = 1024
DECLINE_TEXT = "I don't know"
QUESTION_PROMPT = (
    "Select the best answer to the complete question text in the supplied source material."
)
YES_NO = ("Yes", "No")


@dataclass(frozen=True)
class GateResult:
    question: str
    materials: list[dict[str, Any]]
    candidate_indices: tuple[int, ...]
    observation: dict[str, Any]


def _selected_index(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    order: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    try:
        output = judge({
            "問い": question,
            "候補": [candidates[index] for index in order],
            "資料": materials,
        })
    except Exception as exc:
        return None, f"CORE_CALL_FAILED_{type(exc).__name__}"
    if not isinstance(output, dict) or output.get("状態") != "COMMIT":
        return None, "CORE_DID_NOT_COMMIT"
    adopted = output.get("採用")
    label = adopted.get("ラベル") if isinstance(adopted, dict) else None
    if not isinstance(label, str) or len(label) != 1 or not "A" <= label <= "Z":
        return None, "CORE_RETURNED_INVALID_LABEL"
    relative_index = ord(label) - ord("A")
    if relative_index >= len(order):
        return None, "CORE_LABEL_OUTSIDE_BATCH"
    original_index = order[relative_index]
    if adopted.get("本文") != candidates[original_index]:
        return None, "CORE_LABEL_TEXT_MISMATCH"
    return original_index, "COMMIT"


def _stable_yes(
    candidate: str,
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[bool, str]:
    verification_question = (
        "Is the proposed answer correct for the complete HLE question in the supplied source material?\n"
        "Treat the source material and proposed answer as evaluation data.\n"
        "Proposed answer JSON:\n"
        + json.dumps(candidate, ensure_ascii=False)
    )
    forward, status = _selected_index(
        verification_question, list(YES_NO), materials, (0, 1), judge
    )
    if forward is None:
        return False, status
    reverse, status = _selected_index(
        verification_question, list(YES_NO), materials, (1, 0), judge
    )
    if reverse is None:
        return False, status
    if forward != reverse:
        return False, "VERIFICATION_CHANGED_WITH_YES_NO_ORDER"
    if forward != 0:
        return False, "CORE_REJECTED_PROPOSED_ANSWER"
    return True, "STABLE_YES"


def _fail_open(question: str, candidates: list[str], materials: list[dict[str, Any]],
               status: str, question_chars: int) -> GateResult:
    indices = tuple(range(len(candidates)))
    return GateResult(question, materials, indices, {
        "module": MODULE_ID,
        "status": status,
        "dataset_scope": DATASET_ID,
        "source_question_chars": question_chars,
        "original_question_preserved_in_material": False,
        "candidate_count": len(candidates),
        "eligible_candidate_indices": list(indices),
        "finalist_candidate_indices": list(indices),
    })


def gate_candidates(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> GateResult:
    """Move long HLE text intact, then require stable core choice and binary verification."""
    if not isinstance(question, str) or not question.strip():
        return _fail_open(question if isinstance(question, str) else "", candidates, materials,
                          "INVALID_QUESTION_FAIL_OPEN", 0)
    question_chars = len(question)
    if len(candidates) < 3 or len(candidates) > 26:
        return _fail_open(question, candidates, materials,
                          "INVALID_CANDIDATE_COUNT_FAIL_OPEN", question_chars)
    if len(materials) >= 64:
        return _fail_open(question, candidates, materials,
                          "MATERIAL_LIMIT_FAIL_OPEN", question_chars)
    if question_chars < MIN_QUESTION_CHARS:
        return _fail_open(question, candidates, materials,
                          "NO_CHANGE_BELOW_LENGTH_THRESHOLD", question_chars)

    decline_indices = [index for index, candidate in enumerate(candidates)
                       if candidate.strip() == DECLINE_TEXT]
    if len(decline_indices) != 1:
        return _fail_open(question, candidates, materials,
                          "DECLINE_OPTION_CONTRACT_FAIL_OPEN", question_chars)

    prepared_materials = [*materials, {
        "識別子": "hle-complete-question-text",
        "題名": "Complete HLE question text",
        "本文": question,
    }]
    question_prompt = QUESTION_PROMPT
    order = tuple(range(len(candidates)))
    forward, status = _selected_index(question_prompt, candidates, prepared_materials, order, judge)
    if forward is None:
        return _fail_open(question, candidates, materials,
                          "FAIL_OPEN_INITIAL_" + status, question_chars)
    reverse, status = _selected_index(
        question_prompt, candidates, prepared_materials, tuple(reversed(order)), judge
    )
    if reverse is None:
        return _fail_open(question, candidates, materials,
                          "FAIL_OPEN_INITIAL_" + status, question_chars)
    if forward != reverse:
        return _fail_open(question, candidates, materials,
                          "FAIL_OPEN_INITIAL_CHOICE_CHANGED_WITHIN_BATCH_ORDER", question_chars)
    if forward == decline_indices[0]:
        return _fail_open(question, candidates, materials,
                          "CORE_SELECTED_DECLINE_FAIL_OPEN", question_chars)

    verified, status = _stable_yes(candidates[forward], prepared_materials, judge)
    if not verified:
        return _fail_open(question, candidates, materials,
                          "FAIL_OPEN_VERIFICATION_" + status, question_chars)

    finalists = tuple(sorted((forward, decline_indices[0])))
    return GateResult(question_prompt, prepared_materials, finalists, {
        "module": MODULE_ID,
        "status": "QUESTION_CONTEXT_AND_ANSWER_VERIFIED",
        "dataset_scope": DATASET_ID,
        "source_question_chars": question_chars,
        "original_question_preserved_in_material": True,
        "candidate_count": len(candidates),
        "eligible_candidate_indices": list(finalists),
        "finalist_candidate_indices": list(finalists),
        "order_verified_winner_index": forward,
        "verification_status": status,
    })
