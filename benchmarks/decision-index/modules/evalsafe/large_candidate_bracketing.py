from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


MODULE_ID = "evalsafe.large_candidate_bracketing"
MAX_CORE_CANDIDATES = 26
MAX_SUPPORTED_CANDIDATES = 35


@dataclass(frozen=True)
class CandidateFilter:
    candidate_indices: tuple[int, ...]
    observation: dict[str, Any]


def _window_starts(candidate_count: int) -> tuple[int, ...]:
    last = candidate_count - MAX_CORE_CANDIDATES
    return tuple(sorted({0, last // 2, last}))


def _selected_original_index(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    try:
        output = judge({
            "問い": question,
            "候補": [candidates[index] for index in indices],
            "資料": materials,
        })
    except Exception as exc:
        return None, f"CORE_CALL_FAILED_{type(exc).__name__}"
    if not isinstance(output, dict) or output.get("状態") != "COMMIT":
        return None, "CORE_DID_NOT_COMMIT"
    adopted = output.get("採用")
    label = adopted.get("ラベル") if isinstance(adopted, dict) else None
    if not isinstance(label, str) or len(label) != 1 or not ("A" <= label <= "Z"):
        return None, "CORE_RETURNED_INVALID_LABEL"
    local_index = ord(label) - ord("A")
    if local_index >= len(indices):
        return None, "CORE_LABEL_OUTSIDE_BATCH"
    expected_text = candidates[indices[local_index]]
    if adopted.get("本文") != expected_text:
        return None, "CORE_LABEL_TEXT_MISMATCH"
    return indices[local_index], "COMMIT"


def _stable_winner(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    forward, forward_status = _selected_original_index(question, candidates, materials, indices, judge)
    if forward is None:
        return None, forward_status
    reverse, reverse_status = _selected_original_index(question, candidates, materials, tuple(reversed(indices)), judge)
    if reverse is None:
        return None, reverse_status
    if forward != reverse:
        return None, "CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER"
    return forward, "STABLE"


def propose_candidates(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> CandidateFilter:
    """Propose stable finalists while sending every oversized choice to the core.

    The module never sees scoring targets. It keeps the original candidate text and
    returns only original indices for the runner's final core decision.
    """
    original = tuple(range(len(candidates)))
    if len(candidates) <= MAX_CORE_CANDIDATES:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "NO_CHANGE_WITHIN_CORE_LIMIT",
            "candidate_count": len(candidates),
            "finalist_candidate_indices": list(original),
        })
    if len(candidates) > MAX_SUPPORTED_CANDIDATES:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_UNSUPPORTED_CANDIDATE_COUNT",
            "candidate_count": len(candidates),
            "supported_maximum": MAX_SUPPORTED_CANDIDATES,
            "finalist_candidate_indices": list(original),
        })

    groups = tuple(
        tuple(range(start, start + MAX_CORE_CANDIDATES))
        for start in _window_starts(len(candidates))
    )
    seen = {index for group in groups for index in group}
    winners: list[int] = []
    group_checks: list[dict[str, Any]] = []
    for group_number, group in enumerate(groups, 1):
        winner, status = _stable_winner(question, candidates, materials, group, judge)
        group_checks.append({"group": group_number, "size": len(group), "status": status})
        if winner is None:
            return CandidateFilter(original, {
                "module": MODULE_ID,
                "status": "FAIL_OPEN_" + status,
                "candidate_count": len(candidates),
                "candidate_coverage_count": len(seen),
                "group_checks": group_checks,
                "finalist_candidate_indices": list(original),
            })
        winners.append(winner)

    finalists = sorted(set(winners))
    if len(finalists) < 2:
        for group_number, group in enumerate(groups, 1):
            remaining = tuple(index for index in group if index not in finalists)
            if len(remaining) < 2:
                continue
            runner_up, status = _stable_winner(question, candidates, materials, remaining, judge)
            group_checks.append({"group": group_number, "size": len(remaining), "status": "runner_up_" + status})
            if runner_up is not None and runner_up not in finalists:
                finalists.append(runner_up)
                finalists.sort()
                break

    if len(finalists) < 2:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_INSUFFICIENT_DISTINCT_FINALISTS",
            "candidate_count": len(candidates),
            "candidate_coverage_count": len(seen),
            "group_checks": group_checks,
            "group_winner_indices": sorted(set(winners)),
            "finalist_candidate_indices": list(original),
        })

    final_winner, final_status = _stable_winner(
        question, candidates, materials, tuple(finalists), judge
    )
    if final_winner is None:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_FINAL_" + final_status,
            "candidate_count": len(candidates),
            "candidate_coverage_count": len(seen),
            "group_checks": group_checks,
            "group_winner_indices": sorted(set(winners)),
            "finalist_candidate_indices": list(original),
        })

    return CandidateFilter(tuple(finalists), {
        "module": MODULE_ID,
        "status": "PROPOSED_STABLE_FINALISTS",
        "candidate_count": len(candidates),
        "window_size": MAX_CORE_CANDIDATES,
        "group_count": len(groups),
        "candidate_coverage_count": len(seen),
        "all_candidates_seen": len(seen) == len(candidates),
        "group_checks": group_checks,
        "group_winner_indices": sorted(set(winners)),
        "finalist_candidate_indices": list(finalists),
        "order_verified_winner_index": final_winner,
    })
