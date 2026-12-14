# SPDX-License-Identifier: Apache-2.0
"""Shared blind GPQA inputs and JSON-only fresh LIVE observation/replay."""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import csv
import gzip
import hashlib
import json
import os
import random
import time

import minidora
from minidora.HDS参照 import HDS参照検索
from minidora.HDS選択継承循環 import 回答成果名, 参照成果名
from minidora.HDS駆動コア import HDS駆動コア
from minidora.参照 import 参照供給器, 参照取得診断, 参照記録
from minidora.計算実行器 import 計算実行器
from nanodora import 判断
from run_modules_live import Live
import live_transport_backoff

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "diamond.csv"
DATASET_SHA = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
CORE = "fe5822de63644bdaea9208a98046f71684dffae2"
SIZE = 198
TERMINALS = {"COMMIT", "SUSPEND"}
LABELS = "ABCD"


def must(ok, message):
    if not ok:
        raise ValueError(message)


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_tree(package):
    folder = Path(package.__file__).resolve().parent
    return {str(p.relative_to(folder)): sha(p.read_bytes()) for p in sorted(folder.rglob("*.py"))}


def frozen_identity():
    return {
        "upstream": CORE,
        "upstream_files_sha256": sha(json_bytes(source_tree(minidora))),
        "transport_source_sha256": sha(Path(live_transport_backoff.__file__).read_bytes()),
        "baseline_runner_source_sha256": sha((ROOT / "run_modules_live.py").read_bytes()),
        "trace_source_sha256": sha(Path(__file__).read_bytes()),
    }


def public_cases():
    must(sha(DATASET.read_bytes()) == DATASET_SHA, "Dataset changed")
    rng = random.Random(0)
    with DATASET.open(encoding="utf-8-sig", newline="") as source:
        rows = []
        for index, row in enumerate(csv.DictReader(source)):
            options = [row[f"Incorrect Answer {n}"] for n in (1, 2, 3)] + [row["Correct Answer"]]
            rng.shuffle(options)
            rows.append((index, row["Question"], tuple(options)))
    must(len(rows) == SIZE, "Dataset completeness mismatch")
    return rows


def input_sha(question, choices):
    return sha(json_bytes([question, choices]))


def encode_reference(value):
    must(isinstance(value, 参照記録), "Unrecognized reference class")
    data = asdict(value)
    must(decode_reference(json.loads(json_bytes(data))) == value, "Reference is not losslessly JSON serializable")
    return data


def decode_reference(entry):
    entry = dict(entry)
    entry["条件"] = tuple(tuple(part) for part in entry["条件"])
    return 参照記録(**entry)


def decode_diagnostic(entry):
    entry = dict(entry)
    entry["子診断"] = tuple(decode_diagnostic(x) for x in entry["子診断"])
    return 参照取得診断(**entry)


class Recorder(Live):
    def __init__(self, question):
        super().__init__(question)
        self.calls = []

    def 検索診断(self, query, limit=8):
        values, diagnosis = super().検索診断(query, limit)
        self.calls.append([str(query), limit, [encode_reference(v) for v in values], asdict(diagnosis)])
        return values, diagnosis


class Replay(参照供給器):
    並列安全 = False
    診断内再試行 = True
    名称 = Live.名称

    def __init__(self, calls):
        self.calls = calls
        self.offset = 0

    def 検索診断(self, query, limit=8):
        must(self.offset < len(self.calls), "Replay generated an additional query")
        expected, count, values, diagnosis = self.calls[self.offset]
        must((str(query), limit) == (expected, count), "Replay query or requested limit changed")
        self.offset += 1
        return tuple(decode_reference(v) for v in values), decode_diagnostic(diagnosis)

    def 検索(self, query, limit=8):
        return self.検索診断(query, limit)[0]

    def check_complete(self):
        must(self.offset == len(self.calls), "Replay left recorded queries unused")


def core_stage(compiler, question, choices, provider):
    core = HDS駆動コア(HDSコンパイラ=compiler, 最大作用回数=40)
    kernel = compiler.問題コンパイル束(question, choices)
    diagnostics = []
    initial = tuple(HDS参照検索(
        provider, kernel.意味IR, 観測要求=tuple(kernel.参照観測要求), 診断収集=diagnostics,
    ))
    baseline = core.選択実行(
        question, choices, 初期参照=initial, 初期参照診断=tuple(diagnostics), 参照供給器=provider,
        計算実行器_=計算実行器(), 既存能力継承=True, 最大回復回数=6, カーネル正本=kernel,
    )
    effects = baseline.状態.成果辞書()
    references = effects.get(参照成果名, initial)
    status = baseline.終端.value
    choice = effects.get(回答成果名) if status == "COMMIT" else None
    must(status in TERMINALS and (choice in tuple(LABELS)) == (status == "COMMIT"), "Invalid OFF terminal")
    summary = {
        "off_choice": choice, "off_status": status, "initial_refs": len(initial), "final_refs": len(references),
        "final_references_sha256": sha(json_bytes([encode_reference(r) for r in references])),
    }
    return baseline, kernel, references, summary


def record_case(index, question, choices):
    started = time.monotonic()
    provider = Recorder(question)
    stats = {}

    def run(compiler, text, options, supplied):
        must(not supplied, "Unexpected input references")
        baseline, _, _, summary = core_stage(compiler, text, options, provider)
        stats.update(summary)
        return baseline

    response = 判断({"問い": question, "候補": list(choices)}, _実行構成=run)
    must(response["状態"] == stats["off_status"] and (
        response["採用"]["ラベル"] if response["採用"] is not None else None
    ) == stats["off_choice"], "Public OFF verdict mismatch")
    return {
        "index": index, "input_sha256": input_sha(question, choices), "calls": provider.calls,
        "seconds": round(time.monotonic() - started, 3),
        "live_queries": dict(provider.status), "provider_status": dict(provider.children),
        "full_question_queries_blocked": provider.blocked, **stats,
    }


def trace_path(folder, index):
    return folder / f"{index:03}.json.gz"


def read_trace(folder, index, question, choices, expected_sha=None):
    path = trace_path(folder, index)
    raw = path.read_bytes()
    must(expected_sha is None or sha(raw) == expected_sha, "Fresh observation changed")
    row = json.loads(gzip.decompress(raw))
    must(row["index"] == index and row["input_sha256"] == input_sha(question, choices), "Fresh observation input mismatch")
    return row, sha(raw)


def atomic_write(path, raw):
    pending = path.with_suffix(path.suffix + ".tmp")
    fd = os.open(pending, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as file:
        file.write(raw)
    os.replace(pending, path)
