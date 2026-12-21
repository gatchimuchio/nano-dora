# SPDX-License-Identifier: Apache-2.0
"""Run the released scientific extension with the exact fresh LIVE input of the OFF core.

Does not inspect answer keys or previous observations. The output is unscored.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp
from pathlib import Path
import platform
import time

import nanodora
from nanodora import 判断
from nanodora.scientific import ScientificCore, VERSION

from science6_trace import (
    DATASET_SHA, LABELS, SIZE, TERMINALS, Replay, atomic_write, core_stage, frozen_identity,
    json_bytes, must, public_cases, read_trace, sha, source_tree,
)

ANCHOR = Path(__file__).resolve().parent


def apply_case(folder, index, question, choices, digest):
    trace, _ = read_trace(folder, index, question, choices, digest)
    provider = Replay(trace["calls"])
    same = {}

    def run(compiler, text, options, supplied):
        must(not supplied, "Unexpected supplied references")
        baseline, kernel, references, summary = core_stage(compiler, text, options, provider)
        provider.check_complete()
        must(all(trace[k] == value for k, value in summary.items()), "OFF outcome or final reference replay differ")
        same.update(summary)
        specialist = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
        return specialist.選択実行(text, options, _同入力基準=baseline, 初期参照=references, カーネル正本=kernel)

    response = 判断({"問い": question, "候補": list(choices)}, 科学モジュール=True, 科学プロファイル="development", _実行構成=run)
    status = response["状態"]
    label = None if response["採用"] is None else response["採用"]["ラベル"]
    proof = response["科学計算根拠"]
    must(status in TERMINALS and (label in tuple(LABELS)) == (status == "COMMIT"), "Invalid ON terminal")
    if proof is None:
        must((label, status) == (same["off_choice"], same["off_status"]), "ON outcome changed without accepted proof")
    must(
        proof is None or (type(proof["index"]) is int and LABELS[proof["index"]] == label),
        "Accepted proof does not support ON output",
    )
    return {
        "index": index, "status": status, "choice": label, "module_fired": proof is not None,
        "module_law": None if proof is None else proof["law"],
        "module_version": VERSION, "observation_sha256": digest,
        "live_queries": trace["live_queries"], "provider_status": trace["provider_status"],
        "full_question_queries_blocked": trace["full_question_queries_blocked"], **same,
    }


def manifest_identity(manifest):
    return {
        "completed": manifest["completed"], "requested": manifest["requested"],
        "state": manifest["state"], "dataset_sha256": manifest["dataset_sha256"],
        "shuffle_seed": manifest["shuffle_seed"],
        "upstream": manifest["identity"]["upstream"],
        "identity": manifest["identity"],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--smoke", type=int, help="Replay one available case while collecting; never full result")
    args = p.parse_args()
    raw = (args.folder / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    must(manifest["dataset_sha256"] == DATASET_SHA and manifest["shuffle_seed"] == 0, "Input data mismatch")
    must(
        manifest["identity"] == {**frozen_identity(), "collector_sha256": sha((ANCHOR / "collect_science6_live.py").read_bytes())},
        "Acquisition code, provider configuration, or frozen core mismatch",
    )
    cases = public_cases()
    if args.smoke is not None:
        target = cases[args.smoke]
        result = apply_case(args.folder, *target, manifest["traces_sha256"][str(target[0])])
        print(json.dumps({k: result[k] for k in ("index", "status", "off_status", "final_refs", "module_fired")}))
        return
    must(1 <= args.workers <= 12, "Invalid number of replay workers")
    must(not args.output.exists(), "Refusing to overwrite an existing verdict file")
    hashes = manifest["traces_sha256"]
    must(
        manifest["state"] == "COMPLETED" and manifest["completed"] == manifest["requested"] == SIZE
        and not manifest["failures_by_row"] and set(hashes) == {str(n) for n in range(SIZE)},
        "Fresh acquisition is incomplete",
    )
    identity = {"version": VERSION, "source_sha256": source_tree(nanodora)}
    started = time.monotonic()
    results = []
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp.get_context("spawn")) as pool:
        futures = {pool.submit(apply_case, args.folder, *case, hashes[str(case[0])]): case[0] for case in cases}
        for future in as_completed(futures):
            index = futures[future]
            try:
                result = future.result()
                must(result["index"] == index and result["module_version"] == VERSION, "Replay used another input or version")
                results.append(result)
            except Exception as error:
                raise RuntimeError(f"Replay of row {index} failed with {type(error).__name__}") from None
            if len(results) % 25 == 0:
                print(json.dumps({"replayed": len(results), "requested": SIZE}), flush=True)
    must(source_tree(nanodora) == identity["source_sha256"], "Scientific source changed mid-run")
    values = {
        "scope": {
            "benchmark": "GPQA Diamond", "engine": "Python nanoDora",
            "external_ai": False, "provider_input": "fresh LIVE, same for OFF and ON",
            "cross_question_memory": False, "development_split": "same public test-set problem and option forms",
            "gold_in_engine": False, "cpu_replay_only": True, "python": platform.python_version(),
            "os": platform.system(), "overall_wall_clock_limit": None,
        },
        "acquisition": manifest_identity(manifest), "acquisition_manifest_sha256": sha(raw),
        "identity": identity, "replay_runner_sha256": sha(Path(__file__).read_bytes()),
        "fresh_live_pairs": SIZE, "reused_prior_runs": 0,
        "requested": SIZE, "completed": len(results), "state": "REPLAYED_UNSCORED",
        "off_replay_equal": len(results), "replay_seconds": round(time.monotonic()-started, 3),
        "acquisition_seconds": manifest["elapsed_seconds"],
        "rows": sorted(results, key=lambda r: r["index"]),
    }
    atomic_write(args.output, json_bytes(values) + b"\n")
    print(json.dumps({k: values[k] for k in ("requested", "completed", "state", "replay_seconds", "fresh_live_pairs")}))


if __name__ == "__main__":
    main()
