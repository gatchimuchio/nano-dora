# SPDX-License-Identifier: Apache-2.0
"""Re-run changed scientific decisions on the already sealed new LIVE cohort.

The original full replay verdict remains read-only. Unchanged outcomes are carried
with explicit per-case lineage after exact normalized proof comparison.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp
from pathlib import Path
import time

import nanodora
from nanodora.scientific import VERSION
from replay_science6_live import apply_case, manifest_identity
from science6_trace import DATASET_SHA, ROOT, SIZE, atomic_write, frozen_identity, json_bytes, must, public_cases, sha, source_tree

ANCHOR = Path(__file__).resolve().parent


def read_seal(path, expected_runner):
    raw = path.read_bytes()
    seal = json.loads(raw)
    must(seal["state"] == "SEALED_MODULE_FINGERPRINTS" and seal["dataset_sha256"] == DATASET_SHA
         and seal["completed"] == SIZE and seal["runner_sha256"] == expected_runner,
         "Unsealed scientific fingerprints")
    must([row[0] for row in seal["rows"]] == list(range(SIZE)), "Fingerprint case coverage differs")
    return seal, sha(raw)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("prior", type=Path)
    cli.add_argument("old_seal", type=Path)
    cli.add_argument("new_seal", type=Path)
    cli.add_argument("output", type=Path)
    cfg = cli.parse_args()
    must(not cfg.output.exists(),"Refusing to overwrite independent verdict")
    start = time.monotonic()
    sign_runner_hash = sha((ROOT / "seal_science6_delta_signatures.py").read_bytes())
    old, old_hash = read_seal(cfg.old_seal,sign_runner_hash)
    new, new_hash = read_seal(cfg.new_seal,sign_runner_hash)
    current = {"version":VERSION,"source_sha256":source_tree(nanodora)}
    must(new["identity"] == current, "New seal is not for the loaded release")
    must(new["invariant_runtime_sha256"] == old["invariant_runtime_sha256"], "Scientific runtime changed beyond module decisions")
    must(current != old["identity"], "No new implementation present")
    base_raw=cfg.prior.read_bytes()
    base=json.loads(base_raw)
    mraw=(cfg.folder/"manifest.json").read_bytes()
    m=json.loads(mraw)
    must(m["state"] == "COMPLETED" and m["requested"] == m["completed"] == SIZE
         and not m["failures_by_row"] and m["dataset_sha256"] == DATASET_SHA,"Fresh LIVE manifest is incomplete")
    must(m["identity"] == {**frozen_identity(),"collector_sha256":sha((ANCHOR/"collect_science6_live.py").read_bytes())},
         "LIVE acquisition identity changed")
    must(base["state"]=="REPLAYED_UNSCORED" and base["acquisition_manifest_sha256"]==sha(mraw)
         and base["fresh_live_pairs"]==base["off_replay_equal"]==SIZE and base["reused_prior_runs"]==0
         and base["identity"]==old["identity"] and base["acquisition"]==manifest_identity(m),
         "Baseline is not the full replay of this LIVE cohort")
    ids=m["traces_sha256"]
    must([row["index"] for row in base["rows"]]==list(range(SIZE)) and set(ids)=={str(i) for i in range(SIZE)},
         "Unexpected LIVE case membership")
    changed=set()
    cases=public_cases()
    rows={}
    sig={}
    for earlier, nxt, verdict in zip(old["rows"],new["rows"],base["rows"],strict=True):
        index, old_label, old_law, normalized_hash = earlier
        must(index==nxt[0]==verdict["index"], "Case ordering mismatch")
        must(verdict["observation_sha256"]==ids[str(index)],"Baseline observation seal mismatch")
        if verdict["module_fired"]:
            must((old_label,old_law)==(verdict["choice"],verdict["module_law"]) and normalized_hash,
                 "Prior full LIVE module output differs from its sealed proof")
        else:
            must((old_label,old_law,normalized_hash)==(None,None,None)
                 and (verdict["choice"],verdict["status"])==(verdict["off_choice"],verdict["off_status"]),
                 "Prior LIVE fallback differs from its sealed non-admission")
        sig[index]=nxt[1:]
        if earlier!=nxt:
            changed.add(index)
        else:
            rows[index]={**verdict,"module_version":VERSION,"on_replayed_in_revision":False,
                         "unchanged_verdict_reused_from":old["identity"]["version"]}
    print(json.dumps({"cohort":SIZE,"changed_proofs":len(changed),"unchanged_proofs":len(rows)}),flush=True)
    if changed:
        with ProcessPoolExecutor(max_workers=min(8,len(changed)),mp_context=mp.get_context("spawn")) as pool:
            tasks={pool.submit(apply_case,cfg.folder,*cases[i],ids[str(i)]):i for i in sorted(changed)}
            for task in as_completed(tasks):
                index=tasks[task]
                try: result=task.result()
                except Exception as exc:
                    raise RuntimeError(f"Changed-case replay {index} failed with {type(exc).__name__}") from None
                label,law,_=sig[index]
                if label is not None:
                    must(result["module_fired"] and (result["choice"],result["module_law"])==(label,law),
                         "Replayed LIVE proof result differs from its new sealed prediction")
                else:
                    must(not result["module_fired"],"Unexpected replay module adoption")
                previous=base["rows"][index]
                must(all(result[k]==previous[k] for k in ("off_choice","off_status","final_references_sha256","observation_sha256")),
                     "Changed-case replay altered the shared OFF observation")
                rows[index]={**result,"on_replayed_in_revision":True}
                print(json.dumps({"replayed_changed":len(rows)-(SIZE-len(changed)),"requested_changed":len(changed)}),flush=True)
    must(source_tree(nanodora)==current["source_sha256"] and set(rows)==set(range(SIZE)),
         "Revision identity or coverage changed")
    scope={**base["scope"],"same_run_delta":True,"new_external_acquisitions":0,
           "comparison":"Full pinned old LIVE acquisition/replay; only cases whose normalized new scientific proof changed were re-executed using their exact LIVE inputs. The others were checked for outcome and proof equality and carried forward."}
    report={**base,"identity":current,"scope":scope,"rows":[rows[i] for i in range(SIZE)],
            "paired_on_replayed_with_same_fresh_inputs":len(changed),
            "unchanged_ons_carried_forward_same_live_run":SIZE-len(changed),
            "revision_replay_seconds":round(time.monotonic()-start,3),
            "delta_runner_sha256":sha(Path(__file__).read_bytes()),"original_full_verdict_sha256":sha(base_raw),
            "module_verdict_seals_sha256":[old_hash,new_hash]}
    atomic_write(cfg.output,json_bytes(report)+b"\n")
    print(json.dumps({"state":report["state"],"completed":SIZE,"changed_replayed":len(changed),
                      "unchanged_carried":SIZE-len(changed)}),flush=True)


if __name__=="__main__":
    main()
