"""Run the MMLU-Pro module against sealed core rows without reading gold data."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from string import ascii_uppercase


TARGET = 12032
QUESTIONS_SHA256 = "1203af11613173f80609f16cda9bb140482d965aa04829d2fcf654c9d3226772"
ORDER_SHA256 = "c5b65ef066a84d7e0246132051608cdf111de88f540be27b9f0dd314b2a51a3a"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--baseline-run-id", required=True)
    parser.add_argument("--baseline-source-commit", required=True)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args()

    module_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(module_dir))
    from minidora.HDS選択継承循環 import 回答成果名
    from nanodora import 公開HDSコンパイラ
    from mmlu_pro_hds import MODULE_NAME, MMLUProCore
    from mmlu_pro_proof import VERSION, find_proof, proof_digest
    if "nanodora.scientific" in sys.modules:
        raise RuntimeError("GPQA scientific module must remain absent in MMLU-Pro evaluation")

    input_dir = args.input_dir
    question_bytes = (input_dir / "questions.jsonl").read_bytes()
    order_bytes = (input_dir / "order.json").read_bytes()
    input_manifest = json.loads((input_dir / "input_manifest.json").read_bytes())
    if sha(question_bytes) != QUESTIONS_SHA256 or sha(order_bytes) != ORDER_SHA256:
        raise ValueError("MMLU-Pro question input or order hash mismatch")
    if (input_manifest.get("gold_available_to_inference") is not False
            or input_manifest.get("score_files_copied_to_inference") is not False
            or input_manifest.get("target") != TARGET
            or input_manifest.get("questions_sha256") != QUESTIONS_SHA256
            or input_manifest.get("order_sha256") != ORDER_SHA256
            or input_manifest.get("source_archive_sha256") != "20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417"):
        raise ValueError("inference input manifest does not isolate gold")

    questions = {}
    for row in read_jsonl(input_dir / "questions.jsonl"):
        if set(row) != {"question_id", "question", "options"}:
            raise ValueError("inference question row contains an unexpected field")
        question_id = row["question_id"]
        if question_id in questions:
            raise ValueError("duplicate inference question ID")
        if not isinstance(row["question"], str) or not isinstance(row["options"], list):
            raise ValueError("invalid inference input")
        if not 2 <= len(row["options"]) <= 26:
            raise ValueError("unsupported candidate count")
        questions[question_id] = row

    baseline_rows = {row["id"]: row for row in read_jsonl(input_dir / "baseline.jsonl")}
    order = json.loads(order_bytes)
    if len(order) != TARGET or len(questions) != TARGET or len(baseline_rows) != TARGET:
        raise ValueError("module A/B cohort size mismatch")
    if set(order) != set(questions) or set(order) != set(baseline_rows):
        raise ValueError("fixed-order cohort mismatch")
    if input_manifest.get("baseline_jsonl_sha256") != sha((input_dir / "baseline.jsonl").read_bytes()):
        raise ValueError("sealed core baseline input hash mismatch")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="module-predictions-", suffix=".part", dir=args.output_dir)
    tmp_path = Path(temp_name)
    fired = accepted = 0
    started = time.monotonic()
    try:
        with os.fdopen(fd, "wb") as output:
            for position, question_id in enumerate(order, 1):
                source = questions[question_id]
                baseline = baseline_rows[question_id]
                question = source["question"]
                choices = tuple(source["options"])
                input_sha = sha(encoded([question, list(choices)]))
                if baseline.get("id") != question_id or baseline.get("input_sha256") != input_sha:
                    raise ValueError("sealed core prediction does not match the MMLU-Pro input")
                off_status = baseline.get("off_status")
                off_choice = baseline.get("off_choice")
                if off_status not in {"COMMIT", "SUSPEND", "FAIL"}:
                    raise ValueError("invalid core terminal state")
                if off_status == "COMMIT":
                    if not isinstance(off_choice, str) or off_choice not in ascii_uppercase[:len(choices)]:
                        raise ValueError("invalid core choice")
                elif off_choice is not None:
                    raise ValueError("noncommitted core result contains a choice")

                proposal = find_proof(question, choices)
                module_result = None
                on_status, on_choice = off_status, off_choice
                module_accepted = False
                if proposal is not None:
                    fired += 1
                    compiler = 公開HDSコンパイラ()
                    kernel = compiler.問題コンパイル束(question, choices)
                    core = MMLUProCore(HDSコンパイラ=compiler, 最大作用回数=40)
                    module_result = core.module_only(
                        question, choices, カーネル正本=kernel, 初期参照=()
                    )
                    if module_result is not None and module_result.終端.value == "COMMIT":
                        candidate = module_result.状態.成果辞書().get(回答成果名)
                        expected = ascii_uppercase[proposal.index]
                        if candidate != expected:
                            raise ValueError("HDS accepted a choice different from the verified proposal")
                        on_status, on_choice = "COMMIT", candidate
                        module_accepted = True
                        accepted += 1

                row = {
                    "id": question_id,
                    "n": len(choices),
                    "input_sha256": input_sha,
                    "off_status": off_status,
                    "off_choice": off_choice,
                    "on_status": on_status,
                    "on_choice": on_choice,
                    "module_fired": proposal is not None,
                    "module_accepted": module_accepted,
                    "module_name": MODULE_NAME if proposal is not None else None,
                    "module_rule": proposal.rule if proposal is not None else None,
                    "module_proof_sha256": proof_digest(proposal) if proposal is not None else None,
                }
                output.write(encoded(row) + b"\n")
                if position % 1000 == 0 or position == TARGET:
                    print(json.dumps({"processed": position, "target": TARGET,
                                      "module_fired": fired, "module_accepted": accepted}))
            output.flush()
            os.fsync(output.fileno())
        predictions_path = args.output_dir / "predictions.jsonl"
        tmp_path.replace(predictions_path)
    finally:
        tmp_path.unlink(missing_ok=True)

    prediction_sha = sha(predictions_path.read_bytes())
    manifest = {
        "schema_version": 1,
        "benchmark": "TIGER-Lab/MMLU-Pro",
        "split": "test",
        "mode": "core_plus_mmlu_pro_module",
        "module_version": VERSION,
        "module_name": MODULE_NAME,
        "baseline_run_id": str(args.baseline_run_id),
        "baseline_source_commit": args.baseline_source_commit,
        "module_source_commit": args.source_commit,
        "source_archive_sha256": "20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417",
        "questions_sha256": QUESTIONS_SHA256,
        "order_sha256": ORDER_SHA256,
        "rows": TARGET,
        "predictions_sha256": prediction_sha,
        "module_fired": fired,
        "module_accepted": accepted,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "gold_available_to_inference": False,
        "prediction_rows_contain_question_text_or_gold": False,
    }
    (args.output_dir / "predictions_manifest.json").write_bytes(json.dumps(manifest, indent=2).encode() + b"\n")
    print(json.dumps({"predictions_sha256": prediction_sha, "rows": TARGET,
                      "module_fired": fired, "module_accepted": accepted,
                      "gold_available_to_inference": False}))


if __name__ == "__main__":
    main()
