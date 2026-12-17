"""Prepare a private, structured HLE input set for the nano-dora core.

The public Artificial Analysis methodology does not disclose its per-question
decline-wording assignment. This converter therefore uses the documented
"I don't know" wording as one consistent approximation and records that
limitation in its private manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path


DATASET_ID = "hle-multichoice-v1.1-canonical-decline-509"
DECLINE_TEXT = "I don't know"
OPTION_MARKER = re.compile(r"^\s*(?:\(([A-Z])\)|([A-Z])[.)])\s*(.*?)\s*$")
MIN_OPTIONS = 5
MAX_OPTIONS_BEFORE_DECLINE = 25


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _markers(lines: list[str]) -> list[tuple[int, str, str]]:
    markers = []
    for line_number, line in enumerate(lines):
        match = OPTION_MARKER.fullmatch(line)
        if match:
            label = match.group(1) or match.group(2)
            markers.append((line_number, label, match.group(3)))
    return markers


def parse_options(question: str) -> tuple[str, list[str], list[str]]:
    """Split the final longest consecutive A.. option block from a question."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be non-empty text")

    lines = question.split("\n")
    markers = _markers(lines)
    runs: list[list[tuple[int, str, str]]] = []
    for start, marker in enumerate(markers):
        if marker[1] != "A":
            continue
        run = [marker]
        expected = ord("B")
        for next_marker in markers[start + 1:]:
            label = next_marker[1]
            if label == chr(expected):
                run.append(next_marker)
                expected += 1
                continue
            if label == "A" or ord(label) > expected:
                break
        if len(run) >= MIN_OPTIONS:
            runs.append(run)

    if not runs:
        raise ValueError("No complete A-to-E-or-longer option block found")
    longest = max(len(run) for run in runs)
    chosen = max((run for run in runs if len(run) == longest), key=lambda run: run[0][0])
    if len(chosen) > MAX_OPTIONS_BEFORE_DECLINE:
        raise ValueError("Option block leaves no letter for the decline option")

    chosen_indices = {marker[0] for marker in chosen}
    trailing_markers = [marker[0] for marker in markers if marker[0] > chosen[-1][0]
                        and marker[0] not in chosen_indices]
    block_end = trailing_markers[0] if trailing_markers else len(lines)

    candidates: list[str] = []
    for index, marker in enumerate(chosen):
        end = chosen[index + 1][0] if index + 1 < len(chosen) else block_end
        content = "\n".join([marker[2], *lines[marker[0] + 1:end]]).strip()
        if not content:
            raise ValueError(f"Option {marker[1]} has no text")
        candidates.append(content)

    body = "\n".join([*lines[:chosen[0][0]], *lines[block_end:]]).strip()
    if not body:
        raise ValueError("Question body is empty after removing the option block")
    labels = [marker[1] for marker in chosen]
    return body, candidates, labels


def _jsonl_bytes(rows: list[dict]) -> bytes:
    return "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for row in rows
    ).encode("utf-8")


def _write_private(path: Path, content: bytes) -> str:
    expected = hashlib.sha256(content).hexdigest()
    if path.exists():
        if sha256(path) != expected:
            raise SystemExit(f"Refusing to overwrite different private data: {path.name}")
    else:
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(content)
        temporary.chmod(0o600)
        os.replace(temporary, path)
    path.chmod(0o600)
    return expected


def prepare(input_path: Path, target_path: Path, root: Path) -> dict:
    inputs = [json.loads(line) for line in input_path.read_text(encoding="utf-8").split("\n") if line]
    targets = [json.loads(line) for line in target_path.read_text(encoding="utf-8").split("\n") if line]
    if len(inputs) != 509 or len(targets) != 509:
        raise SystemExit("Expected the pinned 509-row HLE source subset")
    if [row.get("request_id") for row in inputs] != [row.get("request_id") for row in targets]:
        raise SystemExit("HLE input and target IDs or order do not match")
    if len({row["request_id"] for row in inputs}) != len(inputs):
        raise SystemExit("Duplicate HLE request IDs")

    runner_inputs = []
    runner_targets = []
    mappings = []
    option_counts: list[int] = []
    for source, target in zip(inputs, targets):
        if set(source) != {"request_id", "question"} or set(target) != {
            "request_id", "source_id", "answer_letter"
        }:
            raise SystemExit("Unexpected private HLE source schema")
        question, candidates, labels = parse_options(source["question"])
        answer = target["answer_letter"]
        if answer not in labels:
            raise SystemExit("HLE answer label is not present in its parsed option block")
        decline_index = len(candidates)
        runner_inputs.append({
            "request_id": source["request_id"],
            "kind": "choice",
            "question": question,
            "candidates": [*candidates, DECLINE_TEXT],
            "materials": [],
        })
        runner_targets.append({
            "request_id": source["request_id"],
            "target_index": labels.index(answer),
            "decline_index": decline_index,
            "answer_count": decline_index,
        })
        mappings.append({
            "request_id": source["request_id"],
            "source_id": target["source_id"],
            "source_option_labels": labels,
            "answer_letter": answer,
            "target_index": labels.index(answer),
            "decline_label": chr(ord("A") + decline_index),
        })
        option_counts.append(len(candidates))

    input_dir = root / "inputs"
    target_dir = root / "targets"
    input_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    output_input = input_dir / f"{DATASET_ID}.jsonl"
    output_target = target_dir / f"{DATASET_ID}.jsonl"
    output_map = root / "hle-core-input-map.jsonl"
    input_hash = _write_private(output_input, _jsonl_bytes(runner_inputs))
    target_hash = _write_private(output_target, _jsonl_bytes(runner_targets))
    mapping_hash = _write_private(output_map, _jsonl_bytes(mappings))
    manifest = {
        "dataset": DATASET_ID,
        "source_input_sha256": sha256(input_path),
        "source_target_sha256": sha256(target_path),
        "input_file": output_input.name,
        "input_rows": len(runner_inputs),
        "input_sha256": input_hash,
        "target_file": output_target.name,
        "target_rows": len(runner_targets),
        "target_sha256": target_hash,
        "mapping_file": output_map.name,
        "mapping_rows": len(mappings),
        "mapping_sha256": mapping_hash,
        "option_count_min": min(option_counts),
        "option_count_max": max(option_counts),
        "option_count_distribution": {
            str(count): option_counts.count(count) for count in sorted(set(option_counts))
        },
        "decline_option": DECLINE_TEXT,
        "decline_wording_status": "single documented variant; official per-question assignment unavailable",
        "option_parser": "longest consecutive A-to-E-or-longer block; rightmost block wins ties",
        "targets_loaded_by_runner": False,
        "raw_question_content_committed": False,
        "measurement_status": "prepared; not yet measured",
    }
    manifest_path = root / "hle-core-input-manifest-v2.json"
    _write_private(
        manifest_path,
        (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"),
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.home() / "nano-dora-runs/decision-index-v2.1-core")
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    if any((path / ".git").exists() for path in (root, *root.parents)):
        raise SystemExit("Private HLE inputs must remain outside a Git checkout")
    source_input = root / "inputs/hle-multichoice-v1.1-source-509.jsonl"
    source_target = root / "targets/hle-multichoice-v1.1-source-509.jsonl"
    manifest = prepare(source_input, source_target, root)
    print(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
