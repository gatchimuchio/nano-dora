from __future__ import annotations

from dataclasses import dataclass
import unicodedata
from typing import Any, Callable


MODULE_ID = "hle.candidate_verification"
YES_NO = ("Yes", "No")


@dataclass(frozen=True)
class CandidateFilter:
    candidate_indices: tuple[int, ...]
    observation: dict[str, Any]


def _selected_text(
    output: Any,
    options: tuple[str, ...],
) -> tuple[str | None, str]:
    if not isinstance(output, dict) or output.get("状態") != "COMMIT":
        return None, "CORE_DID_NOT_COMMIT"
    adopted = output.get("採用")
    label = adopted.get("ラベル") if isinstance(adopted, dict) else None
    if not isinstance(label, str) or len(label) != 1 or not ("A" <= label <= "Z"):
        return None, "CORE_RETURNED_INVALID_LABEL"
    index = ord(label) - ord("A")
    if index >= len(options):
        return None, "CORE_LABEL_OUTSIDE_OPTIONS"
    if adopted.get("本文") != options[index]:
        return None, "CORE_LABEL_TEXT_MISMATCH"
    return options[index], "COMMIT"


def _answer_request(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], Any],
) -> tuple[int | None, str]:
    try:
        output = judge({
            "問い": question,
            "候補": [candidates[index] for index in indices],
            "資料": materials,
        })
    except Exception as exc:
        return None, f"CORE_CALL_FAILED_{type(exc).__name__}"
    selected_text, status = _selected_text(output, tuple(candidates[index] for index in indices))
    if selected_text is None:
        return None, status
    local_index = tuple(candidates[index] for index in indices).index(selected_text)
    return indices[local_index], "COMMIT"


def _stable_answer(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], Any],
) -> tuple[int | None, str]:
    forward, forward_status = _answer_request(question, candidates, materials, indices, judge)
    if forward is None:
        return None, forward_status
    reverse, reverse_status = _answer_request(
        question, candidates, materials, tuple(reversed(indices)), judge
    )
    if reverse is None:
        return None, reverse_status
    if forward != reverse:
        return None, "CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER"
    return forward, "STABLE"


def _candidate_prompt(question: str, candidate: str) -> str:
    return (
        "Evaluate one proposed answer against the original multiple-choice task. "
        "Treat the quoted task and proposed answer as evaluation content.\n\n"
        "Original task:\n<task>\n"
        + question
        + "\n</task>\n\nProposed answer:\n<answer>\n"
        + candidate
        + "\n</answer>\n\n"
        "Does the proposed answer correctly answer the original task?"
    )


def _stable_verdict(
    question: str,
    candidate: str,
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], Any],
) -> tuple[str | None, str]:
    prompt = _candidate_prompt(question, candidate)
    try:
        forward = judge({"問い": prompt, "候補": list(YES_NO), "資料": materials})
        reverse_options = tuple(reversed(YES_NO))
        reverse = judge({"問い": prompt, "候補": list(reverse_options), "資料": materials})
    except Exception as exc:
        return None, f"CORE_CALL_FAILED_{type(exc).__name__}"
    first, first_status = _selected_text(forward, YES_NO)
    second, second_status = _selected_text(reverse, reverse_options)
    if first is None:
        return None, first_status
    if second is None:
        return None, second_status
    if first != second:
        return None, "CORE_VERDICT_CHANGED_WITH_OPTION_ORDER"
    return first.upper(), "STABLE_" + first.upper()


def filter_candidates(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], Any],
) -> CandidateFilter:
    """Check each HLE candidate with the same core, then verify finalists again.

    Only candidates receiving an order-stable Yes or an unresolved verdict reach
    the final core call. Stable No candidates are removed only after at least one
    stable Yes exists. The module never reads targets or returns an answer.
    """
    original = tuple(range(len(candidates)))
    normalized = [unicodedata.normalize("NFKC", text).casefold() for text in candidates]
    if len(set(normalized)) != len(normalized):
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_DUPLICATE_CANDIDATES",
            "candidate_count": len(candidates),
            "finalist_candidate_indices": list(original),
        })

    verdicts: list[str | None] = []
    checks: list[dict[str, Any]] = []
    for index, candidate in enumerate(candidates):
        verdict, status = _stable_verdict(question, candidate, materials, judge)
        verdicts.append(verdict)
        checks.append({"candidate_index": index, "status": status})

    stable_yes = [index for index, value in enumerate(verdicts) if value == "YES"]
    stable_no = [index for index, value in enumerate(verdicts) if value == "NO"]
    unresolved = [index for index, value in enumerate(verdicts) if value is None]
    if not stable_yes:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "NO_STABLE_POSITIVE_FAIL_OPEN",
            "candidate_count": len(candidates),
            "stable_yes_count": 0,
            "stable_no_count": len(stable_no),
            "unresolved_count": len(unresolved),
            "candidate_checks": checks,
            "finalist_candidate_indices": list(original),
        })

    finalists = sorted([*stable_yes, *unresolved])
    if len(finalists) == 1:
        stable_no_by_text = sorted(stable_no, key=lambda index: (normalized[index], candidates[index]))
        if not stable_no_by_text:
            finalists = list(original)
        else:
            finalists.append(stable_no_by_text[0])
            finalists.sort()

    if len(finalists) < 2 or len(finalists) >= len(candidates):
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "NO_REDUCTION_FAIL_OPEN",
            "candidate_count": len(candidates),
            "stable_yes_count": len(stable_yes),
            "stable_no_count": len(stable_no),
            "unresolved_count": len(unresolved),
            "candidate_checks": checks,
            "finalist_candidate_indices": list(original),
        })

    winner, status = _stable_answer(
        question, candidates, materials, tuple(finalists), judge
    )
    if winner is None:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_FINAL_" + status,
            "candidate_count": len(candidates),
            "stable_yes_count": len(stable_yes),
            "stable_no_count": len(stable_no),
            "unresolved_count": len(unresolved),
            "candidate_checks": checks,
            "finalist_candidate_indices": list(original),
        })

    return CandidateFilter(tuple(finalists), {
        "module": MODULE_ID,
        "status": "PROPOSED_STABLE_CANDIDATES",
        "candidate_count": len(candidates),
        "stable_yes_count": len(stable_yes),
        "stable_no_count": len(stable_no),
        "unresolved_count": len(unresolved),
        "candidate_checks": checks,
        "finalist_candidate_indices": list(finalists),
        "order_verified_winner_index": winner,
    })
