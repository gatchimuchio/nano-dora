from __future__ import annotations

from dataclasses import dataclass
import unicodedata
from typing import Any, Callable


MODULE_ID = "hle.choice_consensus"
WINDOW_SIZE = 6
MIN_CANDIDATES = 8


@dataclass(frozen=True)
class CandidateFilter:
    candidate_indices: tuple[int, ...]
    observation: dict[str, Any]


def _selected_index(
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
    original_index = indices[local_index]
    if adopted.get("本文") != candidates[original_index]:
        return None, "CORE_LABEL_TEXT_MISMATCH"
    return original_index, "COMMIT"


def _stable_winner(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    indices: tuple[int, ...],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> tuple[int | None, str]:
    forward, forward_status = _selected_index(question, candidates, materials, indices, judge)
    if forward is None:
        return None, forward_status
    reverse, reverse_status = _selected_index(
        question, candidates, materials, tuple(reversed(indices)), judge
    )
    if reverse is None:
        return None, reverse_status
    if forward != reverse:
        return None, "CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER"
    return forward, "STABLE"


def _windows(canonical_indices: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
    count = len(canonical_indices)
    width = min(WINDOW_SIZE, count)
    step = width - 2
    groups = {
        tuple(canonical_indices[(start + offset) % count] for offset in range(width))
        for start in range(0, count, step)
    }
    return tuple(sorted(groups, key=lambda group: group[0]))


def filter_candidates(
    question: str,
    candidates: list[str],
    materials: list[dict[str, Any]],
    judge: Callable[[dict[str, Any]], dict[str, Any]],
) -> CandidateFilter:
    """Use order-stable core subdecisions to propose a smaller HLE choice set.

    The module reads only the benchmark input. It sends each proposed choice set
    back through the same core and always leaves the final choice to that core.
    Any unsupported, unstable, or incomplete pass preserves every input choice.
    """
    original = tuple(range(len(candidates)))
    if len(candidates) < MIN_CANDIDATES:
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "NO_CHANGE_BELOW_MINIMUM",
            "candidate_count": len(candidates),
            "finalist_candidate_indices": list(original),
        })

    normalized = [unicodedata.normalize("NFKC", item).casefold() for item in candidates]
    if len(set(normalized)) != len(normalized):
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_DUPLICATE_CANDIDATES",
            "candidate_count": len(candidates),
            "finalist_candidate_indices": list(original),
        })

    canonical = tuple(sorted(original, key=lambda index: (normalized[index], candidates[index])))
    groups = _windows(canonical)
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
                "window_size": min(WINDOW_SIZE, len(candidates)),
                "group_count": len(groups),
                "candidate_coverage_count": len(seen),
                "all_candidates_seen": seen == set(original),
                "group_checks": group_checks,
                "finalist_candidate_indices": list(original),
            })
        winners.append(winner)

    finalists = sorted(set(winners))
    if len(finalists) < 2:
        for group in groups:
            remaining = tuple(index for index in group if index not in finalists)
            if len(remaining) < 2:
                continue
            runner_up, status = _stable_winner(
                question, candidates, materials, remaining, judge
            )
            group_checks.append({"group": len(group_checks) + 1, "size": len(remaining),
                                 "status": "runner_up_" + status})
            if runner_up is not None and runner_up not in finalists:
                finalists.append(runner_up)
                finalists.sort()
                break

    if seen != set(original) or len(finalists) < 2 or len(finalists) >= len(candidates):
        return CandidateFilter(original, {
            "module": MODULE_ID,
            "status": "FAIL_OPEN_INSUFFICIENT_OR_INCOMPLETE_FINALISTS",
            "candidate_count": len(candidates),
            "window_size": min(WINDOW_SIZE, len(candidates)),
            "group_count": len(groups),
            "candidate_coverage_count": len(seen),
            "all_candidates_seen": seen == set(original),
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
            "window_size": min(WINDOW_SIZE, len(candidates)),
            "group_count": len(groups),
            "candidate_coverage_count": len(seen),
            "all_candidates_seen": len(seen) == len(candidates),
            "group_checks": group_checks,
            "group_winner_indices": sorted(set(winners)),
            "finalist_candidate_indices": list(original),
        })

    return CandidateFilter(tuple(finalists), {
        "module": MODULE_ID,
        "status": "PROPOSED_STABLE_FINALISTS",
        "candidate_count": len(candidates),
        "window_size": min(WINDOW_SIZE, len(candidates)),
        "group_count": len(groups),
        "candidate_coverage_count": len(seen),
        "all_candidates_seen": seen == set(original),
        "group_checks": group_checks,
        "group_winner_indices": sorted(set(winners)),
        "finalist_candidate_indices": list(finalists),
        "order_verified_winner_index": final_winner,
    })
