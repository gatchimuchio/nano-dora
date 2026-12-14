# SPDX-License-Identifier: Apache-2.0
"""Seal real HDS scientific proofs for a development-only fixed-OFF estimate."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import json
import multiprocessing as mp
import time

import nanodora
from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 回答成果名
from minidora.参照 import 参照記録
from nanodora.scientific import PROOF, ScientificCore, VERSION
from science6_trace import DATASET_SHA, LABELS, SIZE, atomic_write, json_bytes, must, public_cases, sha, source_tree

REFERENCE = 参照記録(
    識別子="synthetic-development-invariance",
    対象="a wrench",
    内容="A wrench can have a handle.",
    由来="independent synthetic probe",
    供給器="fixed synthetic",
)


def seal(index, question, options):
    compiler = 公開HDSコンパイラ()
    kernel = compiler.問題コンパイル束(question, options)
    sentinel = object()
    seen = []
    for refs in ((), (REFERENCE,)):
        engine = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
        result = engine.選択実行(question, options, カーネル正本=kernel, 初期参照=refs, _同入力基準=sentinel)
        if result is sentinel:
            seen.append((None, None))
        else:
            effects = result.状態.成果辞書()
            answer, proof = effects.get(回答成果名), effects.get(PROOF)
            must(
                result.終端.value == "COMMIT" and answer in tuple(LABELS)
                and proof and LABELS[proof["index"]] == answer and proof["law"],
                "Unattributed scientific result",
            )
            seen.append((answer, proof["law"]))
    must(seen[0] == seen[1], "Proof not invariant under independent synthetic reference probe")
    return (index, *seen[0])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    must(not args.output.exists(), "Refusing to overwrite proof seal")
    identity = {"version": VERSION, "source_sha256": source_tree(nanodora)}
    start = time.monotonic()
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp.get_context("spawn")) as pool:
        jobs = {pool.submit(seal, *case): case[0] for case in public_cases()}
        for job in as_completed(jobs):
            try:
                rows.append(job.result())
            except Exception as error:
                raise RuntimeError(f"Development seal row {jobs[job]} failed with {type(error).__name__}") from None
            if len(rows) % 33 == 0:
                print(json.dumps({"sealed": len(rows), "requested": SIZE}), flush=True)
    must(identity["source_sha256"] == source_tree(nanodora), "Scientific source changed mid-run")
    report = {
        "state": "SEALED_UNSCORED", "identity": identity, "dataset_sha256": DATASET_SHA, "requested": SIZE,
        "completed": len(rows), "synthetic_reference_invariance_checked": len(rows),
        "seconds": round(time.monotonic() - start, 3), "rows": sorted(rows),
        "runner_sha256": sha(Path(__file__).read_bytes()),
    }
    atomic_write(args.output, json_bytes(report) + b"\n")
    print(json.dumps({k:report[k] for k in ("state", "completed", "seconds")}),flush=True)


if __name__ == "__main__":
    main()
