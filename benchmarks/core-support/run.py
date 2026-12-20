"""Common answer-blind end-to-end path; no benchmark-specific solver routing.

The inference worker receives only the question, candidates, and supplied
materials, not row ID, gold, prior prediction, category, or dataset identity.
A separate evaluator joins the sealed predictions against the key.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path
import time

from minidora.参照 import 参照記録
from nanodora import 判断, 支援設定, 文書参照供給器, 公開参照供給器, 資料構文化記憶

from reference_policy import PROFILES, validate

CONFIG = None


def read_rows(path):
    with path.open(encoding="utf-8") as file:
        yield from (json.loads(line) for line in file if line.strip())


def implementation_digest(specialist=False, documents=False):
    """Hash actual import locations, including the isolated CI layout.

    Logical names, not absolute paths, make independently staged shards
    comparable. The digest covers Python sources, not the host interpreter,
    dependency binaries, or the operating system.
    """
    def module_file(name):
        spec=importlib.util.find_spec(name)
        if spec is None or spec.origin is None:
            raise RuntimeError("Missing implementation source: "+name)
        return Path(spec.origin)
    files={"runner.py":Path(__file__), "reference_policy.py":module_file("reference_policy")}
    for package in ("nanodora", "minidora") + (("modules",) if documents else ()):
        root=module_file(package).parent
        for path in root.rglob("*.py"):
            if "rejected" not in path.name:
                files[package+"/"+path.relative_to(root).as_posix()]=path
    if documents:
        files["document_module.py"]=module_file("document_module")
    if specialist:
        import ast
        files["specialist_module.py"]=module_file("specialist_module")
        pending=["mmlu_pro_proof"]
        while pending:
            name=pending.pop()
            key="specialist/"+name+".py"
            if key in files:
                continue
            path=module_file(name)
            files[key]=path
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node,ast.ImportFrom) and node.module and node.module.startswith("mmlu_"):
                    pending.append(node.module)
                elif isinstance(node,ast.Import):
                    pending.extend(x.name for x in node.names if x.name.startswith("mmlu_"))
    return hashlib.sha256(json.dumps(
        [(name,hashlib.sha256(path.read_bytes()).hexdigest()) for name,path in sorted(files.items())],
        separators=(",",":")).encode()).hexdigest()


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path else None


def require_unchanged(before,after):
    if before != after:
        raise RuntimeError("Inference inputs or implementation changed; predictions remain unsealed")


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
                    資料構文化メモリ=資料構文化記憶(32) if mode=="corpus" else 資料構文化記憶() if documents and mode=="provided" else None,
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
        if CONFIG.登録資料能力 and result["状態"]=="SUSPEND":
            from document_module import repair_response_task
            result=repair_response_task(payload,CONFIG,result)
        return {"status": result["状態"], "choice": (result["採用"] or {}).get("ラベル"),
                "observations": result["支援観測"], "residuals": result["残差"]}
    except Exception as error:
        return {"status": "ERROR", "choice": None, "error": type(error).__name__}



def checkpoint_read(directory, contract, expected):
    """A segment is reusable only if its exact identity, data and ordering
    match the present run. Prior predictions never enter inference workers."""
    descriptor=json.loads((directory/"manifest.json").read_text(encoding="utf-8"))
    file=directory/"predictions.jsonl"
    if (descriptor.get("contract")!=contract
            or descriptor.get("sha256")!=file_digest(file)
            or descriptor.get("completed")!=len(expected)):
        raise ValueError("Incompatible or damaged sealed checkpoint")
    predictions=list(read_rows(file))
    if len(predictions)!=len(expected):
        raise ValueError("Incomplete checkpoint")
    for row,(position,identifier,_) in zip(predictions,expected):
        if (row.get("position"),row.get("id"))!=(position,identifier):
            raise ValueError("Checkpoint input identity/order mismatch")
        if row.get("status") not in ("COMMIT","SUSPEND","FAIL","ERROR"):
            raise ValueError("Invalid checkpoint terminal")
    return predictions


def checkpoint_write(root, directory, contract, predictions):
    """Publish a complete segment as a single directory rename. A killed
    process can leave a staging directory, never an accepted partial segment.
    """
    with tempfile.TemporaryDirectory(prefix=".staging-",dir=root) as temp:
        stage=Path(temp)/"sealed"
        stage.mkdir()
        f=stage/"predictions.jsonl"
        with f.open("x",encoding="utf-8",newline="\n") as output:
            for row in predictions:
                output.write(json.dumps(row,ensure_ascii=False)+"\n")
            output.flush()
            os.fsync(output.fileno())
        descriptor={"contract":contract,"completed":len(predictions),"sha256":file_digest(f)}
        with (stage/"manifest.json").open("x",encoding="utf-8") as output:
            json.dump(descriptor,output,ensure_ascii=False,sort_keys=True)
            output.flush()
            os.fsync(output.fileno())
        # Existing nonempty segment must not be overwritten. A competing
        # run is allowed to compute independently, but reuse is explicit.
        os.rename(stage,directory)


def checkpointed(jobs, contract, root, count, infer, ensure_unchanged):
    root.mkdir(parents=True,exist_ok=True)
    # The run contract fixes block shape; a different input, source or
    # configuration cannot silently create a mixed run in this directory.
    plan=root/"contract.json"
    if plan.exists():
        if json.loads(plan.read_text(encoding="utf-8"))!=contract:
            raise ValueError("Checkpoint run contract mismatch")
    else:
        with tempfile.TemporaryDirectory(prefix=".contract-",dir=root) as temp:
            f=Path(temp)/"contract.json"
            with f.open("x",encoding="utf-8") as file:
                json.dump(contract,file,ensure_ascii=False,sort_keys=True)
                file.flush()
                os.fsync(file.fileno())
            os.link(f,plan)
    expected_names={f"block-{index:06d}" for index in range((len(jobs)+count-1)//count)}
    if any(p.name.startswith("block-") and p.name not in expected_names for p in root.iterdir()):
        raise ValueError("Unexpected checkpoint block")
    for index,offset in enumerate(range(0,len(jobs),count)):
        block=jobs[offset:offset+count]
        directory=root/f"block-{index:06d}"
        ensure_unchanged()
        if directory.exists():
            predictions=checkpoint_read(directory,contract,block)
        else:
            predictions=[{"position":i,"id":identifier,**result}
                         for (i,identifier,_),result in zip(block,infer(p[2] for p in block),strict=True)]
            ensure_unchanged()
            checkpoint_write(root,directory,contract,predictions)
            predictions=checkpoint_read(directory,contract,block)
        print("sealed block",index+1,"/",len(expected_names),flush=True)
        yield from predictions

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
    p.add_argument("--checkpoint-every",type=int,default=0,help="Seal offline inference blocks and resume from verified blocks after interruption")
    a = p.parse_args()
    if not 0 <= a.shard < a.shards or a.workers < 1:
        p.error("invalid shard or worker count")
    if a.checkpoint_every<0 or (a.checkpoint_every and a.mode=="live"):
        p.error("checkpointing requires a nonnegative block size and offline sources")
    if a.supplied_state and a.mode != "provided":
        p.error("supplied-state readers require provided-only mode")
    if (a.mode == "corpus") != (a.corpus is not None):
        p.error("corpus mode requires independent corpus JSONL")
    try:
        policy = validate(a.cohort, a.mode, open_web_diagnostic=a.open_web_diagnostic)
    except ValueError as exc:
        p.error(str(exc))
    input_digest = file_digest(a.input)
    corpus_digest = file_digest(a.corpus)
    rows = list(read_rows(a.input))
    # Validate all rows before any inference and never send IDs to the worker.
    payloads = [(i, r.get("question_id", r.get("request_id", i)), request(r))
                for i, r in enumerate(rows)]
    if a.mode == "live" and any("資料" in payload for _, _, payload in payloads):
        p.error("provided documents/tool schemas must not be sent to live sources")
    jobs = [x for x in payloads if x[0] % a.shards == a.shard]
    counters = Counter()
    # Capture adapter versions before creating workers, not after a long
    # measurement when the host checkout might already have changed.
    if a.specialist_calculations:
        from specialist_module import SpecialistCalculations
        specialist_version=SpecialistCalculations.版
    else:
        specialist_version=None
    if a.supplied_state:
        from document_module import SuppliedStateReasoning
        supplied_state_version=SuppliedStateReasoning.版
    else:
        supplied_state_version=None
    code_digest = implementation_digest(a.specialist_calculations, a.supplied_state)
    metadata = {"implementation_sha256": code_digest,
                "predicate_memory_version": "1",
                "definition_memory_version": "1",
                "wide_judgment_version": "1" if a.supplied_state else None,
                "response_task_version": "1" if a.supplied_state else None,
                "source_memory_version": "2" if a.mode=="corpus" else "1" if a.supplied_state else None,
                "supplied_state_version": supplied_state_version,
                "specialist_version": specialist_version,
                "reference_policy": policy, "mode": a.mode, "target": len(rows), "shard": a.shard, "shards": a.shards,
                "input_sha256": input_digest, "corpus_sha256": corpus_digest,
                "budget": a.budget, "recovery": a.recovery, "specialist_calculations":a.specialist_calculations}
    def ensure_unchanged():
        require_unchanged((code_digest,input_digest,corpus_digest),
                          (implementation_digest(a.specialist_calculations, a.supplied_state),file_digest(a.input),file_digest(a.corpus)))
    started = time.monotonic()
    # Do not reuse or overwrite a previously published final file. Following
    # an interrupted checkpointed run only the atomic segment directories
    # are reused; the final output isn't created until all segments exist.
    manifest=a.output.with_suffix(a.output.suffix+".manifest.json")
    if manifest.exists() or (a.output.exists() and not a.checkpoint_every):
        p.error("Final output or manifest already exists")
    with ProcessPoolExecutor(max_workers=a.workers, initializer=initialize,
            initargs=(a.mode, a.corpus, a.budget, a.recovery, a.specialist_calculations, a.supplied_state)) as pool:
        def infer(payloads):
            return pool.map(run,payloads,chunksize=1)
        if a.checkpoint_every:
            contract={**metadata,"checkpoint_version":"1","block_size":a.checkpoint_every}
            root=a.output.with_suffix(a.output.suffix+".checkpoints")
            # Gather sealed segments first: no incomplete final file can
            # conceal a usable prefix or be mistaken for a scored cohort.
            predictions=list(checkpointed(jobs,contract,root,a.checkpoint_every,infer,ensure_unchanged))
            iterator=iter(predictions)
            metadata.update(checkpoint_version="1",checkpoint_block_size=a.checkpoint_every)
        else:
            iterator=({"position":i,"id":identifier,**result}
                      for (i,identifier,_),result in zip(jobs,infer(x[2] for x in jobs),strict=True))
        def emit(out):
            for result in iterator:
                counters[result["status"]]+=1
                out.write(json.dumps(result,ensure_ascii=False)+"\n")
                if sum(counters.values())%100==0:
                    print(sum(counters.values()),"/",len(jobs),dict(counters),flush=True)
        if a.checkpoint_every:
            with tempfile.TemporaryDirectory(prefix=".final-",dir=a.output.parent) as temp:
                f=Path(temp)/"predictions.jsonl"
                with f.open("x",encoding="utf-8",newline="\n") as out:
                    emit(out)
                    out.flush()
                    os.fsync(out.fileno())
                ensure_unchanged()
                # Publishing via a hard link is exclusive and atomic. If
                # interruption happened between file and manifest publication,
                # resume only when the rebuilt complete file is identical.
                if a.output.exists():
                    if file_digest(f)!=file_digest(a.output):
                        raise ValueError("Unsealed final output differs from complete checkpoints")
                else:
                    os.link(f,a.output)
        else:
            with a.output.open("x",encoding="utf-8",buffering=1) as out:
                emit(out)
    ensure_unchanged()
    if sum(counters.values())!=len(jobs):
        raise RuntimeError("Incomplete shard; predictions remain unsealed")
    metadata.update(completed=sum(counters.values()),statuses=dict(counters),
                    predictions_sha256=file_digest(a.output),seconds=time.monotonic()-started)
    with tempfile.TemporaryDirectory(prefix=".manifest-",dir=manifest.parent) as temp:
        f=Path(temp)/"manifest.json"
        with f.open("x",encoding="utf-8") as out:
            json.dump(metadata,out,indent=2)
            out.flush()
            os.fsync(out.fileno())
        os.link(f,manifest)
    print(json.dumps(metadata), flush=True)


if __name__ == "__main__":
    main()
