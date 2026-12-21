import argparse
import csv
import hashlib
import json
import multiprocessing as mp
import os
import platform
import random
import sys
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

from nanodora import 判断
from nanodora.general_science import VERSION
from nanodora.live_science import LiveScientificReferences as Live, normalized

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "nanodora_gpqa_module_live_ab.json"
SHA = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
LABELS = "ABCD"
WORKERS = 12


def infer(question, choices):
    started = time.monotonic()
    judged = 判断({"問い": question, "候補": list(choices)},
                科学モジュール=True, 科学外部参照=True)
    assert judged["科学外部参照観測"]["science_profile"] == "general"
    assert not any(m == "nanodora.scientific" or m == "nanodora.legacy_contract"
                   or m.startswith("nanodora._legacy80") or m.startswith("minidora.科学専門能力")
                   for m in sys.modules), "Historical evaluator loaded in the general inference worker"
    proof = judged["科学計算根拠"]
    return {
        "status": judged["状態"],
        "choice": None if judged["採用"] is None else judged["採用"]["ラベル"],
        "seconds": round(time.monotonic() - started, 3),
        "module_fired": proof is not None, "module_law": None if proof is None else proof["law"],
        **judged["科学外部参照観測"],
    }


def data():
    p = ROOT / "diamond.csv"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == SHA
    rng = random.Random(0)
    with p.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f)):
            options = [row[f"Incorrect Answer {i}"] for i in (1, 2, 3)] + [row["Correct Answer"]]
            rng.shuffle(options)
            yield idx, row["Question"], tuple(options), LABELS[options.index(row["Correct Answer"])]


def main(resume=None, output=OUT):
    items = list(data())
    assert len(items) == 198
    started = time.monotonic()
    rows = {}
    code_sha = hashlib.sha256(Path(__import__("nanodora.general_science", fromlist=["__file__"]).__file__).read_bytes()).hexdigest()
    prior_seconds = 0.0
    segments = []
    if resume is not None:
        original = resume.read_bytes()
        previous = json.loads(original)
        expected = {
            "state": "RUNNING", "dataset_sha256": SHA, "requested": 198,
            "failures": 0, "module_source_sha256": code_sha, "module_version": VERSION,
        }
        if any(previous.get(k) != v for k, v in expected.items()):
            raise ValueError("Checkpoint does not match this benchmark revision")
        for row in previous["rows"]:
            idx = row["index"]
            if idx not in range(198) or idx in rows or row["status"] not in {"COMMIT", "SUSPEND"}:
                raise ValueError("Invalid or duplicated checkpoint row")
            rows[idx] = row
        if len(rows) != previous["completed"] or len(rows) >= 198:
            raise ValueError("Checkpoint completion boundary mismatch")
        prior_seconds = previous["wall_seconds"]
        segments = [*previous.get("prior_segments", ()), {
            "checkpoint_sha256": hashlib.sha256(original).hexdigest(),
            "completed_through_checkpoint": len(rows),
            "cumulative_wall_seconds": prior_seconds,
        }]
    if output.exists():
        raise FileExistsError("Choose a new output path so no observed results are overwritten")

    def checkpoint(state):
        statuses = Counter(r["status"] for r in rows.values())
        queries = Counter()
        providers = Counter()
        for row in rows.values():
            queries.update(row.get("live_queries", {}))
            providers.update(row.get("provider_status", {}))
        answered = statuses["COMMIT"]
        correct = sum(r["correct"] for r in rows.values())
        done = sum(statuses[s] for s in ("COMMIT", "SUSPEND", "FAIL"))
        summary = {
            "state": state, "benchmark": "GPQA Diamond", "dataset_sha256": SHA,
            "requested": len(items), "completed": done, "answered": answered,
            "correct": correct, "incorrect_answered": answered - correct,
            "suspended": statuses["SUSPEND"], "failures": statuses["FAIL"] + statuses["ERROR"],
            "not_returned": len(items) - len(rows),
            "accuracy_percent_all": 100 * correct / len(items) if done == len(items) else None,
            "accuracy_percent_answered": 100 * correct / answered if answered else None,
            "rows_with_final_references": sum(r.get("final_refs", 0) > 0 for r in rows.values()),
            "live_queries": dict(queries), "provider_status": dict(providers),
            "full_question_queries_blocked": sum(r.get("full_question_queries_blocked", 0) for r in rows.values()),
            "wall_seconds": round(prior_seconds + time.monotonic() - started, 3),
            "prior_segments": segments,
            "module_fired": sum(row.get("module_fired",False) for row in rows.values()),
            "module_fired_correct": sum(row.get("module_fired",False) and row["correct"] for row in rows.values()),
            "off_correct": sum(row.get("off_correct",False) for row in rows.values()),
            "off_answered": sum(row.get("off_status")=="COMMIT" for row in rows.values()),
            "paired_gain": sum(not row.get("off_correct",False) and row["correct"] for row in rows.values()),
            "paired_regression": sum(row.get("off_correct",False) and not row["correct"] for row in rows.values()),
            "module_source_sha256": code_sha, "module_version": VERSION,
            "scope": {
                "engine": "Python nanoDora scientific extension, paired OFF and ON share kernel and final LIVE references",
                "frozen_core": "MINIDORA-BETA fe5822de63644bdaea9208a98046f71684dffae2",
                "python": platform.python_version(), "os": platform.system(),
                "workers": WORKERS, "overall_wall_clock_limit": None,
                "cross_question_memory": False, "scientific_specialist_modules": True,
                "external_ai": False, "specialist_modules": True,
                "standard_providers": ["Europe PMC", "Crossref", "English Wikipedia"],
                "gold_explanations_supplied": False,
                "old_comparison_scope_difference": "outbound guard blocks transformed queries containing an entire original question; no per-case text exposed",
            },
            "rows": [rows[i] for i in sorted(rows)],
        }
        temp = output.with_suffix(".tmp")
        temp.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temp, output)
        return {k: summary[k] for k in ("state", "completed", "correct", "answered", "suspended", "failures",
                                        "rows_with_final_references", "wall_seconds")}

    checkpoint("RUNNING")
    pool = ProcessPoolExecutor(max_workers=WORKERS, mp_context=mp.get_context("spawn"))
    queued = {pool.submit(infer, q, c): (idx, gold) for idx, q, c, gold in items if idx not in rows}
    while queued:
        ready, _ = wait(queued, timeout=20, return_when=FIRST_COMPLETED)
        for future in ready:
            idx, gold = queued.pop(future)
            try:
                value = future.result()
                label = value.pop("choice")
                if (label in tuple(LABELS)) != (value["status"] == "COMMIT"):
                    raise ValueError("invalid terminal output")
                value["correct"] = label == gold
                off = value.pop("off_choice")
                value["off_correct"] = off == gold
                if not value["module_fired"] and (off != label or value["off_status"] != value["status"]):
                    raise RuntimeError("unattributed module effect")
            except Exception as e:
                value = {"status": "ERROR", "error_type": type(e).__name__, "correct": False}
            rows[idx] = {"index": idx, "transport": "rate_limit_backoff", **value}
        if ready:
            print(json.dumps(checkpoint("RUNNING"), ensure_ascii=False), flush=True)
    pool.shutdown()
    state = "COMPLETED" if len(rows) == 198 and all(
        r["status"] != "ERROR" for r in rows.values()
    ) else "EXECUTION_FAILURE"
    print(json.dumps(checkpoint(state), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume-from", type=Path, help="Use completed pairs from an interrupted run")
    parser.add_argument("--output", type=Path, default=OUT, help="Fresh result path")
    cli = parser.parse_args()
    main(cli.resume_from, cli.output)
