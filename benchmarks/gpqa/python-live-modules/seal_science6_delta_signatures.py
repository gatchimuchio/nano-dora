# SPDX-License-Identifier: Apache-2.0
"""Seal module proof outcomes and full proof fingerprints independent of previous scores."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import inspect
import json
import multiprocessing as mp

import nanodora
from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 回答成果名
from nanodora.scientific import PROOF, ScientificCore, VERSION
from science6_trace import DATASET_SHA, SIZE, atomic_write, json_bytes, must, public_cases, sha, source_tree
from seal_science6_development import REFERENCE


def signature(index, question, options):
    compiler = 公開HDSコンパイラ()
    kernel = compiler.問題コンパイル束(question, options)
    sentinel = object()
    seen = []
    for refs in ((), (REFERENCE,)):
        engine = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
        result = engine.選択実行(question, options, カーネル正本=kernel, 初期参照=refs, _同入力基準=sentinel)
        if result is sentinel:
            seen.append((None,None,None))
            continue
        effects = result.状態.成果辞書()
        decision, proof = effects.get(回答成果名), effects.get(PROOF)
        must(result.終端.value == "COMMIT" and decision in tuple("ABCD") and proof, "Unattributed module response")
        must("ABCD"[proof["index"]] == decision and bool(proof["law"]), "Proof index or law mismatch")
        # Canonicalize revision metadata only. Any scientific or evidence change remains visible.
        normalized = {key: value for key, value in proof.items() if key != "module_version"}
        seen.append((decision,proof["law"],sha(json_bytes(normalized))))
    must(seen[0] == seen[1], "Module outcome varied with independent synthetic reference")
    return (index,*seen[0])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    must(not args.output.exists(), "Refusing to overwrite seal")
    identity={"version":VERSION,"source_sha256":source_tree(nanodora)}
    rows=[]
    with ProcessPoolExecutor(max_workers=6,mp_context=mp.get_context("spawn")) as workers:
        tasks={workers.submit(signature,*case):case[0] for case in public_cases()}
        for job in as_completed(tasks):
            try: rows.append(job.result())
            except Exception as exc:
                raise RuntimeError(f"Signature row {tasks[job]} failed with {type(exc).__name__}") from None
    must(identity["source_sha256"]==source_tree(nanodora), "Scientific source changed during seal")
    invariant = (nanodora.判断, ScientificCore.選択実行, ScientificCore._execute_with_science)
    runtime = sha(json_bytes([inspect.getsource(callable) for callable in invariant]))
    output={"state":"SEALED_MODULE_FINGERPRINTS","identity":identity,"dataset_sha256":DATASET_SHA,
            "invariant_runtime_sha256":runtime,
            "completed":len(rows),"rows":sorted(rows),"runner_sha256":sha(Path(__file__).read_bytes())}
    must(len(rows)==SIZE,"Seal incompleteness")
    atomic_write(args.output,json_bytes(output)+b"\n")
    print(json.dumps({"cases":len(rows),"proofs":sum(row[1] is not None for row in rows)}))


if __name__=="__main__":
    main()
