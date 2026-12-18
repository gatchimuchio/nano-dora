"""Score sealed MMLU-Pro module predictions in a separate process."""

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path


TARGET = 12032
QUESTIONS_SHA256 = "1203af11613173f80609f16cda9bb140482d965aa04829d2fcf654c9d3226772"
LABELS_SHA256 = "8ae39a4902024575bc8eb249a049915b9f90dedef1c676ebf2c1b652959aebed"
PARQUET_SHA256 = "0e24a191921c2f453518a537a8b2117bd137e7714d4ef1565e9ba06c1ecb9ad8"
SOURCE_ARCHIVE_SHA256 = "20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417"
BASELINE_RUN_ID = "50313039467"
BASELINE_SOURCE_COMMIT = "a62980053879a1c3d133996ab9178e9427edb243"
ORDER_SHA256 = "c5b65ef066a84d7e0246132051608cdf111de88f540be27b9f0dd314b2a51a3a"
MODULE_NAME = "MMLU-Pro structured mathematics, logic and graph theory"
MODULE_VERSION = "mmlu-pro-proof-v5-capabilities"
ROW_FIELDS = {
    "id", "n", "input_sha256", "off_status", "off_choice", "on_status", "on_choice",
    "module_fired", "module_accepted", "module_name", "module_rule", "module_proof_sha256",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def summary(rows: list[dict], prefix: str) -> dict:
    counts = {"n": len(rows), "answered": 0, "correct": 0, "incorrect": 0, "suspended": 0, "fail": 0}
    for row in rows:
        status = row[f"{prefix}_status"]
        choice = row[f"{prefix}_choice"]
        if status == "COMMIT":
            counts["answered"] += 1
            if choice == row["gold_answer"]:
                counts["correct"] += 1
            else:
                counts["incorrect"] += 1
        elif status == "SUSPEND":
            counts["suspended"] += 1
        elif status == "FAIL":
            counts["fail"] += 1
        else:
            raise ValueError("unknown terminal state")
    counts["accuracy_pct"] = round(100 * counts["correct"] / counts["n"], 6) if counts["n"] else None
    counts["accuracy_answered_pct"] = round(100 * counts["correct"] / counts["answered"], 6) if counts["answered"] else None
    counts["coverage_pct"] = round(100 * counts["answered"] / counts["n"], 6) if counts["n"] else None
    return counts


def categories(rows: list[dict], prefix: str) -> dict[str, dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["category"]].append(row)
    return {category: summary(group, prefix) for category, group in sorted(grouped.items())}


def module_rule_results(rows: list[dict]) -> dict[str, dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if row["module_fired"]:
            grouped[row["module_rule"]].append(row)
    results = {}
    for rule, group in sorted(grouped.items()):
        accepted = [row for row in group if row["module_accepted"]]
        correct = sum(row["on_status"] == "COMMIT" and row["on_choice"] == row["gold_answer"]
                      for row in accepted)
        improvements = sum(row["on_status"] == "COMMIT" and row["on_choice"] == row["gold_answer"]
                           and not (row["off_status"] == "COMMIT" and row["off_choice"] == row["gold_answer"])
                           for row in group)
        regressions = sum(row["off_status"] == "COMMIT" and row["off_choice"] == row["gold_answer"]
                          and not (row["on_status"] == "COMMIT" and row["on_choice"] == row["gold_answer"])
                          for row in group)
        results[rule] = {
            "fires": len(group),
            "accepted": len(accepted),
            "accepted_correct": correct,
            "accepted_precision_pct": round(100 * correct / len(accepted), 6) if accepted else None,
            "improvements": improvements,
            "regressions": regressions,
        }
    return results


def assert_matches_core_baseline(off: dict, off_categories: dict, report: dict) -> None:
    baseline = report["measurement"]
    expected = baseline["overall"]
    for key in ("n", "answered", "correct", "incorrect", "suspended", "fail"):
        if off[key] != expected[key]:
            raise ValueError(f"sealed off result differs from core report for {key}")
    expected_categories = {item["category"]: item for item in baseline["categories"]}
    if set(off_categories) != set(expected_categories):
        raise ValueError("sealed off categories differ from core report")
    for category, actual in off_categories.items():
        expected_row = expected_categories[category]
        for key in ("n", "answered", "correct", "incorrect", "suspended", "fail"):
            if actual[key] != expected_row[key]:
                raise ValueError(f"sealed off category differs for {category}/{key}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--predictions-manifest", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--test-parquet", type=Path, required=True)
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--baseline-report", type=Path, required=True)
    parser.add_argument("--expected-source-commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    prediction_bytes = args.predictions.read_bytes()
    manifest = json.loads(args.predictions_manifest.read_bytes())
    question_sha = sha(args.questions.read_bytes())
    label_sha = sha(args.labels.read_bytes())
    parquet_sha = sha(args.test_parquet.read_bytes())
    if manifest.get("predictions_sha256") != sha(prediction_bytes):
        raise ValueError("sealed predictions changed before scoring")
    if (manifest.get("rows") != TARGET or manifest.get("questions_sha256") != QUESTIONS_SHA256
            or manifest.get("order_sha256") != ORDER_SHA256
            or manifest.get("source_archive_sha256") != SOURCE_ARCHIVE_SHA256
            or str(manifest.get("baseline_run_id")) != BASELINE_RUN_ID
            or manifest.get("baseline_source_commit") != BASELINE_SOURCE_COMMIT
            or manifest.get("module_source_commit") != args.expected_source_commit
            or manifest.get("module_name") != MODULE_NAME
            or manifest.get("module_version") != MODULE_VERSION):
        raise ValueError("prediction manifest does not bind the full official cohort")
    if question_sha != QUESTIONS_SHA256 or label_sha != LABELS_SHA256 or parquet_sha != PARQUET_SHA256:
        raise ValueError("MMLU-Pro scoring input hash mismatch")

    predictions = [json.loads(line) for line in prediction_bytes.splitlines() if line.strip()]
    labels = read_jsonl(args.labels)
    questions = {row["question_id"]: row for row in read_jsonl(args.questions)}
    label_map = {row["question_id"]: row for row in labels}
    if len(predictions) != TARGET or len(labels) != TARGET or len(questions) != TARGET or len(label_map) != TARGET:
        raise ValueError("incomplete MMLU-Pro scoring cohort")
    if any(set(row) != {"question_id", "question", "options"} for row in questions.values()):
        raise ValueError("question input contains fields outside the inference contract")

    paired = []
    seen: set[int] = set()
    for row in predictions:
        if set(row) != ROW_FIELDS:
            raise ValueError("prediction row contains unexpected or missing fields")
        question_id = row["id"]
        if question_id in seen or question_id not in label_map or question_id not in questions:
            raise ValueError("duplicate or unknown question ID in predictions")
        seen.add(question_id)
        question = questions[question_id]
        label = label_map[question_id]
        expected_input = sha(json.dumps([question["question"], question["options"]], ensure_ascii=False,
                                        separators=(",", ":"), sort_keys=True).encode())
        if row["input_sha256"] != expected_input or row["n"] != len(question["options"]):
            raise ValueError("prediction row is not bound to its official question and ordered options")
        answer_index = label.get("answer_index")
        if (not isinstance(answer_index, int) or isinstance(answer_index, bool)
                or not 0 <= answer_index < len(question["options"])
                or label.get("answer") != chr(65 + answer_index)
                or not isinstance(label.get("category"), str) or not label["category"]):
            raise ValueError("official label mapping is inconsistent")
        if not isinstance(row["module_fired"], bool) or not isinstance(row["module_accepted"], bool):
            raise ValueError("module state flags must be booleans")
        if row["module_fired"] and (not isinstance(row["module_rule"], str)
                                     or row["module_name"] != manifest.get("module_name")
                                     or not isinstance(row["module_proof_sha256"], str)
                                     or len(row["module_proof_sha256"]) != 64):
            raise ValueError("module firing lacks a rule identifier")
        if not row["module_fired"] and any(row[key] is not None for key in
                                           ("module_name", "module_rule", "module_proof_sha256")):
            raise ValueError("non-firing row contains a module proof")
        if row["module_accepted"] and not row["module_fired"]:
            raise ValueError("module accepted a proposal that did not fire")
        if row["module_accepted"] and row["on_status"] != "COMMIT":
            raise ValueError("accepted module proposal did not commit")
        if not row["module_accepted"] and (row["off_status"], row["off_choice"]) != (row["on_status"], row["on_choice"]):
            raise ValueError("a non-accepted module proposal changed the frozen core result")
        paired.append({**row, "gold_answer": label["answer"], "category": label["category"]})
    if seen != set(label_map):
        raise ValueError("scoring cohort does not cover all official labels")

    off = summary(paired, "off")
    on = summary(paired, "on")
    off_categories = categories(paired, "off")
    on_categories = categories(paired, "on")
    core_report = json.loads(args.baseline_report.read_bytes())
    if (core_report.get("source_archive_sha256") != SOURCE_ARCHIVE_SHA256
            or core_report.get("measurement", {}).get("complete") is not True
            or core_report.get("measurement", {}).get("verification", {}).get("outcome") != "matched"):
        raise ValueError("archived core report is not the complete pinned baseline")
    assert_matches_core_baseline(off, off_categories, core_report)

    module_fired = sum(row["module_fired"] for row in paired)
    module_accepted = sum(row["module_accepted"] for row in paired)
    accepted_correct = sum(row["module_accepted"] and row["on_choice"] == row["gold_answer"] for row in paired)
    improvements = sum(row["on_status"] == "COMMIT" and row["on_choice"] == row["gold_answer"]
                       and not (row["off_status"] == "COMMIT" and row["off_choice"] == row["gold_answer"])
                       for row in paired)
    regressions = sum(row["off_status"] == "COMMIT" and row["off_choice"] == row["gold_answer"]
                      and not (row["on_status"] == "COMMIT" and row["on_choice"] == row["gold_answer"])
                      for row in paired)
    changed = sum((row["off_status"], row["off_choice"]) != (row["on_status"], row["on_choice"]) for row in paired)
    random_all = sum(1 / row["n"] for row in paired)
    random_answered = sum(1 / row["n"] for row in paired if row["on_status"] == "COMMIT")

    result = {
        "schema_version": 1,
        "benchmark": "TIGER-Lab/MMLU-Pro",
        "split": "test",
        "state": "COMPLETE" if len(paired) == TARGET else "PARTIAL",
        "complete": len(paired) == TARGET,
        "target": TARGET,
        "rows": len(paired),
        "module": {
            "name": manifest["module_name"],
            "version": manifest["module_version"],
            "source_commit": manifest["module_source_commit"],
            "fires": module_fired,
            "accepted": module_accepted,
            "accepted_correct": accepted_correct,
            "accepted_precision_pct": round(100 * accepted_correct / module_accepted, 6) if module_accepted else None,
            "improvements": improvements,
            "regressions": regressions,
            "changed": changed,
            "by_rule": module_rule_results(paired),
        },
        "baseline": off,
        "module_on": on,
        "net_correct_change": on["correct"] - off["correct"],
        "random_baselines": {
            "all_questions_expected_correct": random_all,
            "all_questions_expected_accuracy_pct": 100 * random_all / TARGET,
            "module_answered_expected_correct": random_answered,
            "module_answered_expected_accuracy_pct": 100 * random_answered / on["answered"] if on["answered"] else None,
        },
        "categories": {
            name: {"baseline": off_categories[name], "module_on": on_categories[name]}
            for name in sorted(off_categories)
        },
        "inputs": {
            "source_archive_sha256": SOURCE_ARCHIVE_SHA256,
            "questions_sha256": question_sha,
            "labels_sha256": label_sha,
            "test_parquet_sha256": parquet_sha,
            "order_sha256": manifest["order_sha256"],
            "predictions_sha256": manifest["predictions_sha256"],
            "baseline_run_id": manifest["baseline_run_id"],
            "baseline_source_commit": manifest["baseline_source_commit"],
        },
        "verification": {
            "outcome": "matched" if len(paired) == TARGET and off["n"] == TARGET else "mismatch",
            "rows": len(paired),
            "baseline_matches_archived_core_report": True,
            "module_predictions_hash_verified": True,
            "labels_and_parquet_hash_verified": True,
        },
        "data_policy": {
            "question_text_in_report": False,
            "choices_in_report": False,
            "gold_answers_in_report": False,
            "per_question_predictions_in_report": False,
            "module_development_scope": "fixed MMLU-Pro test cohort; report is an in-sample development result, not unseen-data performance",
        },
    }
    if result["verification"]["outcome"] != "matched":
        raise ValueError("module score verification failed")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"state": result["state"], "rows": result["rows"], "off_correct": off["correct"],
                      "on_correct": on["correct"], "fires": module_fired, "accepted": module_accepted,
                      "improvements": improvements, "regressions": regressions,
                      "net_correct_change": result["net_correct_change"],
                      "verification": result["verification"]["outcome"]}))


if __name__ == "__main__":
    main()
