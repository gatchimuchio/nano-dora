"""Common answer-blind end-to-end path; no benchmark-specific solver routing.

The inference worker receives only the question, candidates, and supplied
materials, not row ID, gold, prior prediction, category, or dataset identity.
A separate evaluator joins the sealed predictions against the key.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import time

from minidora.参照 import 参照記録
from nanodora import 判断, 支援設定, 文書参照供給器, 公開参照供給器, 資料構文化記憶

from reference_policy import PROFILES, validate

CONFIG = None


def read_rows(path):
    with path.open(encoding="utf-8") as file:
        yield from (json.loads(line) for line in file if line.strip())


def initialize(mode, corpus, budget, recovery, specialist=False, documents=False):
    global CONFIG
    provider = None
    if mode == "corpus":
        provider = 文書参照供給器(参照記録(
            r["id"], r["title"], r["text"], r["source"], "independent corpus"
        ) for r in read_rows(corpus))
    elif mode == "live":
        provider = 公開参照供給器()
    modules=()
    if specialist:
        from specialist_module import SpecialistCalculations
        modules=(SpecialistCalculations(),)
    document_modules=()
    if documents:
        from document_module import SuppliedStateReasoning
        document_modules=(SuppliedStateReasoning(),)
    CONFIG = 支援設定(provider, 外部通信=mode == "live", 登録能力=modules, 登録資料能力=document_modules,
                    資料構文化メモリ=資料構文化記憶() if documents and mode=="provided" else None,
                    最大検索回数=budget, 最大回復回数=recovery)


def request(row):
    fields = set(row)
    if fields in ({"question", "options"}, {"question_id", "question", "options"}):
        return {"問い": row["question"], "候補": row["options"]}
    if fields == {"request_id", "question", "candidates", "materials", "kind"}:
        return {"問い": row["question"], "候補": row["candidates"], "資料": row["materials"], "形式": row["kind"]}
    raise ValueError("Unexpected input fields: inference inputs must exclude gold")


def run(payload):
    try:
        if len(payload["候補"])>26:
            if CONFIG.登録資料能力:
                from document_module import judge_wide
                return judge_wide(payload,CONFIG)
            return {"status":"SUSPEND","choice":None,"residuals":["COMMON_CORE_CANDIDATE_CAPACITY"],"observations":{}}
        result = 判断(payload, 支援=CONFIG)
        return {"status": result["状態"], "choice": (result["採用"] or {}).get("ラベル"),
                "observations": result["支援観測"], "residuals": result["残差"]}
    except Exception as error:
        return {"status": "ERROR", "choice": None, "error": type(error).__name__}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--mode", choices=["provided", "corpus", "live"], required=True)
    p.add_argument("--cohort", choices=tuple(PROFILES), required=True)
    p.add_argument("--open-web-diagnostic", action="store_true")
    p.add_argument("--corpus", type=Path)
    p.add_argument("--specialist-calculations", action="store_true", help="Explicitly install the verified calculation adapter")
    p.add_argument("--supplied-state", action="store_true", help="Install the audited supplied-state readers")
    p.add_argument("--budget", type=int, default=12)
    p.add_argument("--recovery", type=int, default=2)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--shard", type=int, default=0)
    a = p.parse_args()
    if not 0 <= a.shard < a.shards or a.workers < 1:
        p.error("invalid shard or worker count")
    if a.supplied_state and a.mode != "provided":
        p.error("supplied-state readers require provided-only mode")
    if (a.mode == "corpus") != (a.corpus is not None):
        p.error("corpus mode requires independent corpus JSONL")
    try:
        policy = validate(a.cohort, a.mode, open_web_diagnostic=a.open_web_diagnostic)
    except ValueError as exc:
        p.error(str(exc))
    rows = list(read_rows(a.input))
    # Validate all rows before any inference and never send IDs to the worker.
    payloads = [(i, r.get("question_id", r.get("request_id", i)), request(r))
                for i, r in enumerate(rows)]
    if a.mode == "live" and any("資料" in payload for _, _, payload in payloads):
        p.error("provided documents/tool schemas must not be sent to live sources")
    jobs = [x for x in payloads if x[0] % a.shards == a.shard]
    counters = Counter()
    started = time.monotonic()
    with a.output.open("x", encoding="utf-8", buffering=1) as out, ProcessPoolExecutor(
        max_workers=a.workers, initializer=initialize,
        initargs=(a.mode, a.corpus, a.budget, a.recovery, a.specialist_calculations, a.supplied_state),
    ) as pool:
        for (i, identifier, _), result in zip(jobs, pool.map(run, (x[2] for x in jobs), chunksize=1)):
            counters[result["status"]] += 1
            out.write(json.dumps({"position": i, "id": identifier, **result}, ensure_ascii=False) + "\n")
            if sum(counters.values()) % 100 == 0:
                print(sum(counters.values()), "/", len(jobs), dict(counters), flush=True)
    if a.specialist_calculations:
        from specialist_module import SpecialistCalculations
    if a.supplied_state:
        from document_module import SuppliedStateReasoning
    metadata = {"predicate_memory_version": "1",
                "wide_judgment_version": "1" if a.supplied_state else None,
                "source_memory_version": "1" if a.supplied_state else None,
                "supplied_state_version": SuppliedStateReasoning.版 if a.supplied_state else None,
                "specialist_version": SpecialistCalculations.版 if a.specialist_calculations else None,
                "reference_policy": policy, "mode": a.mode, "target": len(rows), "shard": a.shard, "shards": a.shards,
                "completed": sum(counters.values()), "statuses": dict(counters),
                "input_sha256": hashlib.sha256(a.input.read_bytes()).hexdigest(),
                "corpus_sha256": hashlib.sha256(a.corpus.read_bytes()).hexdigest() if a.corpus else None,
                "predictions_sha256": hashlib.sha256(a.output.read_bytes()).hexdigest(),
                "budget": a.budget, "recovery": a.recovery, "specialist_calculations":a.specialist_calculations,
                "seconds": time.monotonic() - started}
    a.output.with_suffix(a.output.suffix + ".manifest.json").write_text(json.dumps(metadata, indent=2))
    print(json.dumps(metadata), flush=True)


if __name__ == "__main__":
    main()
