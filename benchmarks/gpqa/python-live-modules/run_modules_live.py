import argparse
import csv
import hashlib
import json
import multiprocessing as mp
import os
import platform
import random
import re
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

from minidora.HDS参照 import HDS参照検索
from minidora.HDS選択継承循環 import 参照成果名, 回答成果名
from minidora.HDS駆動コア import HDS駆動コア
from minidora.参照 import 参照取得診断
from minidora.標準参照 import 一般知識参照供給器
from minidora.計算実行器 import 計算実行器
from nanodora import 判断
from nanodora.scientific import ScientificCore, VERSION
from live_transport_backoff import wrap

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "nanodora_gpqa_module_live_ab.json"
SHA = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
LABELS = "ABCD"
WORKERS = 12


def normalized(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


class Live:
    並列安全 = False
    診断内再試行 = True
    名称 = "MINIDORA_GPQA正本記録"

    def __init__(self, question):
        self.base = 一般知識参照供給器(
            OpenAlex_API_key=None, EuropePMC有効=True, EuropePMC同義語展開=False,
            Crossref有効=True, Wikipedia言語=("en",), timeout=8.0,
            最大本文文字数=6000, 並列=True, 最大並列=4,
        )
        for leaf in self.base._供給器群:
            leaf._get_json = wrap(leaf._get_json, leaf.名称)
        self.question = normalized(question)
        self.status = Counter()
        self.children = Counter()
        self.blocked = 0

    def 検索診断(self, query, limit=8):
        query = " ".join(str(query).split())
        if self.question and (query_norm := normalized(query)) and (
            f" {self.question} " in f" {query_norm} "
        ):
            self.blocked += 1
            return (), 参照取得診断("[省略]", self.名称, "失敗", 0, 1, "原問題全文は外部送信しない")
        values, diagnostic = self.base.検索診断(query, limit)
        self.status[diagnostic.状態] += 1
        for child in diagnostic.子診断:
            self.children[f"{child.供給器}:{child.状態}"] += 1
        return values, diagnostic

    def 検索(self, query, limit=8):
        return self.検索診断(query, limit)[0]


def infer(question, choices):
    started = time.monotonic()
    provider = Live(question)
    metrics = {}

    def run(compiler, text, options, supplied):
        assert not supplied
        core = HDS駆動コア(HDSコンパイラ=compiler, 最大作用回数=40)
        kernel = compiler.問題コンパイル束(text, options)
        diagnostics = []
        initial = tuple(HDS参照検索(
            provider, kernel.意味IR, 観測要求=tuple(kernel.参照観測要求), 診断収集=diagnostics,
        ))
        metrics["initial_refs"] = len(initial)
        final = core.選択実行(
            text, options, 初期参照=initial, 初期参照診断=tuple(diagnostics),
            参照供給器=provider, 計算実行器_=計算実行器(), 既存能力継承=True,
            最大回復回数=6, カーネル正本=kernel,
        )
        baseline = final.状態.成果辞書()
        references = baseline.get(参照成果名, initial)
        metrics["final_refs"] = len(references)
        metrics["off_choice"] = baseline.get(回答成果名) if final.終端.value == "COMMIT" else None
        metrics["off_status"] = final.終端.value
        specialist = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
        return specialist.選択実行(text, options, _同入力基準=final, 初期参照=references, カーネル正本=kernel)

    judged = 判断({"問い": question, "候補": list(choices)}, 科学モジュール=True, _実行構成=run)
    proof = judged["科学計算根拠"]
    return {
        "status": judged["状態"],
        "choice": None if judged["採用"] is None else judged["採用"]["ラベル"],
        "seconds": round(time.monotonic() - started, 3),
        "module_fired": proof is not None, "module_law": None if proof is None else proof["law"],
        "live_queries": dict(provider.status),
        "provider_status": dict(provider.children),
        "full_question_queries_blocked": provider.blocked,
        **metrics,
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
    code_sha = hashlib.sha256(Path(__import__("nanodora.scientific", fromlist=["__file__"]).__file__).read_bytes()).hexdigest()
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
