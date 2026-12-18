"""Prepare question-only inference inputs from a complete frozen core run."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


SOURCE_ARCHIVE_SHA256 = "20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417"
QUESTIONS_SHA256 = "1203af11613173f80609f16cda9bb140482d965aa04829d2fcf654c9d3226772"
LABELS_SHA256 = "8ae39a4902024575bc8eb249a049915b9f90dedef1c676ebf2c1b652959aebed"
PARQUET_SHA256 = "0e24a191921c2f453518a537a8b2117bd137e7714d4ef1565e9ba06c1ecb9ad8"
ORDER_SHA256 = "c5b65ef066a84d7e0246132051608cdf111de88f540be27b9f0dd314b2a51a3a"
TARGET = 12032
QUESTION_FIELDS = {"question_id", "question", "options"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--baseline-report", type=Path, required=True)
    args = parser.parse_args()

    work = args.work_dir
    data = work / "datasource"
    rows_dir = work / "core_live" / "run" / "rows"
    order_path = work / "core_live" / "order.json"
    progress_path = work / "progress.json"
    if not progress_path.is_file():
        progress_path = work / "results" / "progress.json"
    if not progress_path.is_file():
        raise FileNotFoundError("complete checkpoint progress record is missing")
    progress = json.loads(progress_path.read_bytes())
    if (progress.get("state") != "COMPLETE" or progress.get("completed") != TARGET
            or progress.get("target") != TARGET or progress.get("remaining") != 0):
        raise ValueError("baseline checkpoint is not complete")

    core_report = json.loads(args.baseline_report.read_bytes())
    measurement = core_report.get("measurement", {})
    verification = measurement.get("verification", {})
    if (core_report.get("benchmark") != "TIGER-Lab/MMLU-Pro"
            or core_report.get("mode") != "core_only"
            or core_report.get("source_archive_sha256") != SOURCE_ARCHIVE_SHA256
            or measurement.get("complete") is not True
            or measurement.get("target") != TARGET
            or measurement.get("completed") != TARGET
            or verification.get("outcome") != "matched"
            or verification.get("rows") != TARGET):
        raise ValueError("committed MMLU-Pro core baseline report is incomplete or mismatched")

    question_bytes = (data / "questions.jsonl").read_bytes()
    label_bytes = (data / "labels.jsonl").read_bytes()
    parquet_bytes = (data / "test.parquet").read_bytes()
    order_bytes = order_path.read_bytes()
    if (sha(question_bytes) != QUESTIONS_SHA256 or sha(label_bytes) != LABELS_SHA256
            or sha(parquet_bytes) != PARQUET_SHA256 or sha(order_bytes) != ORDER_SHA256):
        raise ValueError("MMLU-Pro pinned input digest mismatch")

    questions: dict[int, dict] = {}
    question_count = 0
    for line in question_bytes.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if set(row) != QUESTION_FIELDS:
            raise ValueError("question source contains fields outside the inference contract")
        question_id = row["question_id"]
        question = row["question"]
        options = row["options"]
        if (not isinstance(question_id, int) or isinstance(question_id, bool)
                or not isinstance(question, str) or not question.strip()
                or not isinstance(options, list) or not 2 <= len(options) <= 26
                or any(not isinstance(choice, str) or not choice.strip() for choice in options)):
            raise ValueError("invalid MMLU-Pro question input")
        if question_id in questions:
            raise ValueError("duplicate question ID")
        questions[question_id] = row
        question_count += 1

    order = json.loads(order_bytes)
    if (not isinstance(order, list) or len(order) != TARGET or len(set(order)) != TARGET
            or set(order) != set(questions) or question_count != TARGET):
        raise ValueError("fixed order does not cover the official cohort exactly once")

    baseline_lines: list[bytes] = []
    for question_id in order:
        path = rows_dir / f"{question_id}.json"
        if not path.is_file():
            raise FileNotFoundError(f"missing baseline row {question_id}")
        row = json.loads(path.read_bytes())
        question = questions[question_id]
        expected_digest = sha(encoded([question["question"], question["options"]]))
        if row.get("id") != question_id or row.get("input_sha256") != expected_digest:
            raise ValueError("baseline row is not bound to the fixed question and ordered options")
        if row.get("n") != len(question["options"]):
            raise ValueError("baseline option count mismatch")
        if row.get("off_status") not in {"COMMIT", "SUSPEND", "FAIL"}:
            raise ValueError("invalid baseline terminal state")
        if row["off_status"] == "COMMIT":
            label = row.get("off_choice")
            if not isinstance(label, str) or len(label) != 1 or not "A" <= label <= "Z":
                raise ValueError("invalid committed baseline choice")
        elif row.get("off_choice") is not None:
            raise ValueError("noncommitted baseline row has a choice")
        baseline_lines.append(encoded({
            "id": question_id,
            "n": row["n"],
            "input_sha256": expected_digest,
            "off_status": row["off_status"],
            "off_choice": row.get("off_choice"),
        }))

    if args.input_dir.exists() and any(args.input_dir.iterdir()):
        raise ValueError("inference input directory must be empty")
    args.input_dir.mkdir(parents=True, exist_ok=True)
    # The verified source has exactly the three allowed fields, so its bytes
    # can be copied without normalization or access to scoring data.
    (args.input_dir / "questions.jsonl").write_bytes(question_bytes)
    (args.input_dir / "order.json").write_bytes(order_bytes)
    baseline_path = args.input_dir / "baseline.jsonl"
    baseline_path.write_bytes(b"\n".join(baseline_lines) + b"\n")
    manifest = {
        "target": TARGET,
        "source_archive_sha256": SOURCE_ARCHIVE_SHA256,
        "questions_sha256": QUESTIONS_SHA256,
        "order_sha256": ORDER_SHA256,
        "baseline_rows": TARGET,
        "baseline_jsonl_sha256": sha(baseline_path.read_bytes()),
        "inference_fields": ["question_id", "question", "options", "off_status", "off_choice"],
        "gold_available_to_inference": False,
        "score_files_copied_to_inference": False,
    }
    (args.input_dir / "input_manifest.json").write_bytes(json.dumps(manifest, indent=2).encode() + b"\n")
    print(json.dumps({"input_rows": TARGET, "questions_sha256": QUESTIONS_SHA256,
                      "order_sha256": ORDER_SHA256, "baseline_rows_sha256": manifest["baseline_jsonl_sha256"],
                      "gold_available_to_inference": False,
                      "labels_sha256_verified_outside_inference": sha(label_bytes),
                      "test_parquet_sha256_verified_outside_inference": sha(parquet_bytes)}))


if __name__ == "__main__":
    main()
