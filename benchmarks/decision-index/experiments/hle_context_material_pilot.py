from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path


DATASET = "hle-multichoice-v1.1-canonical-decline-509"
DEFAULT_SOURCE_ROOT = Path.home() / "nano-dora-runs" / "decision-index-v2.1-core"
DEFAULT_PILOT_ROOT = DEFAULT_SOURCE_ROOT / "experiments" / "hle-question-context-material-pilot"
DEFAULT_OPTION_PILOT_ROOT = DEFAULT_SOURCE_ROOT / "experiments" / "hle-candidate-method-pilot"
INPUT_NAME = f"{DATASET}.jsonl"
DECLINE_TEXT = "I don't know"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def write_private(path: Path, content: bytes) -> str:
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


def ensure_private_root(path: Path) -> Path:
    root = path.expanduser().resolve()
    if any((parent / ".git").exists() for parent in (root, *root.parents)):
        raise SystemExit("Private HLE pilot files must remain outside a Git checkout")
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    root.chmod(0o700)
    return root


def prepare_input(source_root: Path, pilot_root: Path, minimum_question_characters: int) -> dict:
    """Select pilot rows from inputs only. This function has no target-file parameter."""
    if minimum_question_characters < 1:
        raise SystemExit("Minimum question length must be positive")
    source_root = source_root.expanduser().resolve()
    root = ensure_private_root(pilot_root)
    source_input = source_root / "inputs" / INPUT_NAME
    rows = read_jsonl(source_input)
    selected = [row for row in rows if isinstance(row.get("question"), str)
                and len(row["question"]) >= minimum_question_characters]
    if not selected:
        raise SystemExit("No HLE questions meet the pilot input-length condition")
    request_ids = [row.get("request_id") for row in selected]
    if any(not isinstance(request_id, str) or not request_id for request_id in request_ids):
        raise SystemExit("Malformed HLE request ID in selected input")
    if len(set(request_ids)) != len(request_ids):
        raise SystemExit("Duplicate HLE request ID in selected input")

    input_dir = root / "inputs"
    input_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    input_dir.chmod(0o700)
    output_input = input_dir / INPUT_NAME
    input_bytes = "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for row in selected
    ).encode("utf-8")
    input_hash = write_private(output_input, input_bytes)
    manifest = {
        "dataset": DATASET,
        "selection": f"question character length >= {minimum_question_characters}",
        "source_input_sha256": sha256(source_input),
        "pilot_input_sha256": input_hash,
        "source_rows": len(rows),
        "pilot_rows": len(selected),
        "targets_read": False,
        "targets_written": False,
        "inference_must_run_before_target_subset_creation": True,
    }
    manifest_path = root / "input-manifest.json"
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    write_private(manifest_path, manifest_bytes)
    return manifest


def prepare_option_pilot(source_root: Path, pilot_root: Path,
                         minimum_answer_choices: int, maximum_rows: int) -> dict:
    """Select a bounded development sample using choice count alone."""
    if minimum_answer_choices < 2 or maximum_rows < 1:
        raise SystemExit("Minimum answer-choice count and maximum row count must be positive")
    source_root = source_root.expanduser().resolve()
    root = ensure_private_root(pilot_root)
    source_input = source_root / "inputs" / INPUT_NAME
    rows = read_jsonl(source_input)
    eligible = [row for row in rows if isinstance(row.get("candidates"), list)
                and len(row["candidates"]) >= minimum_answer_choices + 1
                and row["candidates"][-1] == DECLINE_TEXT]
    selected = eligible[:maximum_rows]
    if not selected:
        raise SystemExit("No HLE inputs meet the option-count pilot condition")
    request_ids = [row.get("request_id") for row in selected]
    if any(not isinstance(request_id, str) or not request_id for request_id in request_ids):
        raise SystemExit("Malformed HLE request ID in selected input")
    if len(set(request_ids)) != len(request_ids):
        raise SystemExit("Duplicate HLE request ID in selected input")

    input_dir = root / "inputs"
    input_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    input_dir.chmod(0o700)
    output_input = input_dir / INPUT_NAME
    input_bytes = "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for row in selected
    ).encode("utf-8")
    input_hash = write_private(output_input, input_bytes)
    manifest = {
        "dataset": DATASET,
        "selection": f"at least {minimum_answer_choices} answer choices; first {maximum_rows} eligible input rows",
        "source_input_sha256": sha256(source_input),
        "pilot_input_sha256": input_hash,
        "source_rows": len(rows),
        "eligible_rows": len(eligible),
        "pilot_rows": len(selected),
        "targets_read": False,
        "targets_written": False,
        "inference_must_run_before_target_subset_creation": True,
    }
    manifest_path = root / "input-manifest.json"
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    write_private(manifest_path, manifest_bytes)
    return manifest


def seal_target_subset(source_root: Path, pilot_root: Path, results_path: Path) -> dict:
    """Create a private scoring target file only after inference output is hash-sealed."""
    source_root = source_root.expanduser().resolve()
    root = ensure_private_root(pilot_root)
    input_path = root / "inputs" / INPUT_NAME
    results_path = results_path.expanduser().resolve()
    state_path = results_path.with_suffix(".state.json")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    result_hash = sha256(results_path)
    if state.get("status") != "COMPLETE":
        raise SystemExit("Refusing to read targets before inference is COMPLETE")
    if state.get("result_sha256") != result_hash:
        raise SystemExit("Refusing to read targets because the result hash is not sealed")
    if state.get("targets_loaded_by_runner") is not False:
        raise SystemExit("Refusing to score a run that loaded targets during inference")
    input_hash = sha256(input_path)
    state_hashes = {entry.get("sha256") for entry in state.get("input_files", [])}
    if input_hash not in state_hashes:
        raise SystemExit("Pilot input hash is absent from the completed run manifest")

    inputs = read_jsonl(input_path)
    results = read_jsonl(results_path)
    input_ids = [row["request_id"] for row in inputs]
    result_ids = [row.get("request_id") for row in results]
    if len(set(input_ids)) != len(input_ids) or len(set(result_ids)) != len(result_ids):
        raise SystemExit("Duplicate request ID in the sealed pilot population")
    if set(result_ids) != set(input_ids):
        raise SystemExit("Sealed result population does not match pilot input")

    source_targets = read_jsonl(source_root / "targets" / INPUT_NAME)
    target_map = {row["request_id"]: row for row in source_targets}
    if len(target_map) != len(source_targets) or not set(input_ids) <= set(target_map):
        raise SystemExit("Source target population does not cover the sealed pilot input")
    selected_targets = [target_map[request_id] for request_id in input_ids]
    target_dir = root / "targets"
    target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    target_dir.chmod(0o700)
    target_path = target_dir / INPUT_NAME
    target_bytes = "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for row in selected_targets
    ).encode("utf-8")
    target_hash = write_private(target_path, target_bytes)
    manifest = {
        "dataset": DATASET,
        "pilot_rows": len(inputs),
        "pilot_input_sha256": input_hash,
        "sealed_results_sha256": result_hash,
        "source_targets_sha256": sha256(source_root / "targets" / INPUT_NAME),
        "pilot_targets_sha256": target_hash,
        "targets_read_after_inference_complete": True,
        "targets_loaded_by_runner": False,
    }
    manifest_path = root / "scoring-manifest.json"
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    write_private(manifest_path, manifest_bytes)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subparsers.add_parser("prepare-input")
    prepare_parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    prepare_parser.add_argument("--pilot-root", type=Path, default=DEFAULT_PILOT_ROOT)
    prepare_parser.add_argument("--minimum-question-characters", type=int, default=1024)
    option_parser = subparsers.add_parser("prepare-option-pilot")
    option_parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    option_parser.add_argument("--pilot-root", type=Path, default=DEFAULT_OPTION_PILOT_ROOT)
    option_parser.add_argument("--minimum-answer-choices", type=int, default=8)
    option_parser.add_argument("--maximum-rows", type=int, default=32)
    seal_parser = subparsers.add_parser("seal-targets")
    seal_parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE_ROOT)
    seal_parser.add_argument("--pilot-root", type=Path, default=DEFAULT_PILOT_ROOT)
    seal_parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare-input":
        summary = prepare_input(args.source_root, args.pilot_root, args.minimum_question_characters)
    elif args.command == "prepare-option-pilot":
        summary = prepare_option_pilot(args.source_root, args.pilot_root,
                                       args.minimum_answer_choices, args.maximum_rows)
    else:
        summary = seal_target_subset(args.source_root, args.pilot_root, args.results)
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
