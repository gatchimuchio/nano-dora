from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from modules.hle.arithmetic_evidence import (
    DECLINE_TEXT,
    MODULE_ID,
    _candidate_value,
    _question_expression,
)


DEFAULT_INPUT = (
    Path.home()
    / "nano-dora-runs"
    / "decision-index-v2.1-core"
    / "inputs"
    / "hle-multichoice-v1.1-canonical-decline-509.jsonl"
)
MODULE_SOURCE = Path(__file__).resolve().parents[1] / "modules" / "hle" / "arithmetic_evidence.py"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audit(input_path: Path) -> dict:
    input_path = input_path.expanduser().resolve()
    rows = [
        json.loads(line)
        for line in input_path.read_text(encoding="utf-8").split("\n")
        if line.strip()
    ]
    counts = Counter()
    for row in rows:
        counts["rows"] += 1
        parsed = _question_expression(row.get("question"))
        if parsed is None:
            counts["no_unambiguous_cued_expression"] += 1
            continue
        _, exact_value = parsed
        candidates = row.get("candidates")
        if not isinstance(candidates, list):
            counts["invalid_candidate_list"] += 1
            continue
        decline_indices = [i for i, candidate in enumerate(candidates)
                           if isinstance(candidate, str) and candidate.strip() == DECLINE_TEXT]
        if len(decline_indices) > 1:
            counts["duplicate_decline_option"] += 1
            continue
        answer_indices = [i for i in range(len(candidates)) if i not in decline_indices]
        values = [_candidate_value(candidates[i]) if isinstance(candidates[i], str) else None
                  for i in answer_indices]
        if any(value is None for value in values):
            counts["non_numeric_answer_options"] += 1
            continue
        matches = [index for index, value in zip(answer_indices, values)
                   if value == exact_value]
        if len(matches) != 1:
            counts["no_unique_exact_option_match"] += 1
            continue
        if len(answer_indices) < 2:
            counts["no_alternative_finalist"] += 1
            continue
        counts["eligible_rows"] += 1

    return {
        "dataset": "hle-multichoice-v1.1-canonical-decline-509",
        "module": MODULE_ID,
        "input_sha256": sha256(input_path),
        "module_sha256": sha256(MODULE_SOURCE),
        "counts": dict(sorted(counts.items())),
        "targets_read": False,
        "inference_run": False,
        "status": "NOT_RUN_NO_ELIGIBLE_ROWS" if counts["eligible_rows"] == 0 else "PILOT_CANDIDATES_AVAILABLE",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    args = parser.parse_args()
    print(json.dumps(audit(args.input), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
