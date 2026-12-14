# SPDX-License-Identifier: Apache-2.0
"""Collect only the cohort in the private manifest via the ordinary direct runner."""
from pathlib import Path
import fcntl
import json
import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
import time
import uuid
from run_science6r6_direct_live import (PROFILE, WORKERS, infer, now, runtime_identity, validate_row, worker_init)
from science6_trace import DATASET_SHA, atomic_write, input_sha, json_bytes, must, public_cases, sha

def run(directory, resume=False):
    d=Path(directory)
    sig=runtime_identity()
    manifest=(d/'cohort.private.json').read_bytes()
    group=json.loads(manifest)
    must(group['dataset_sha256']==DATASET_SHA and sig["version"]=="science-6r6" and sig['hash_seed']=='0',"pin mismatch")
    pinned=json.load(open('science6r6-final-preflight-blind-seal.json'))
    must(pinned["identity"]["source_sha256"]==sig["source_sha256"],'Different wheel')
    should=set(group['input_fingerprints'])
    todo=[(i,q,c) for i,q,c in public_cases() if input_sha(q,c) in should]
    must(len(should)==len(todo)==group["size"] and len(todo)>0,'cohort mismatch')
    fixed=dict(identity=sig,scope=PROFILE,runner_sha256=sha(Path(__file__).read_bytes()),manifest_sha256=sha(manifest),size=len(todo))
    ledger=d/'terminal.private.json'
    with (d/'lock').open('a') as fh:
        fcntl.flock(fh,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if resume:
            obj=json.loads(ledger.read_bytes())
            must(obj['state']=='RUNNING' and all(obj[k]==v for k,v in fixed.items()),"cannot resume")
        else:
            must(not ledger.exists(),"already started")
            obj=dict(**fixed,state='RUNNING',started=now(),run_id=uuid.uuid4().hex,rows={},wall_seconds=0.,errors={})
        start=time.monotonic()
        elapsed=obj['wall_seconds']
        def checkpoint():
            obj["wall_seconds"]=round(elapsed+time.monotonic()-start,3)
            obj["last_checkpoint"]=now()
            atomic_write(ledger,json_bytes(obj))
            print(json.dumps(dict(state=obj['state'],size=len(todo),completed=len(obj["rows"]),errors=len(obj["errors"]),
                references=sum(r['final_refs']>0 for r in obj["rows"].values()),elapsed=obj["wall_seconds"])),flush=True)
        checkpoint()
        with ProcessPoolExecutor(max_workers=WORKERS,mp_context=multiprocessing.get_context('spawn'),
                                 initializer=worker_init,initargs=(sig,)) as pool:
            futures={pool.submit(infer,q,c):input_sha(q,c) for _,q,c in todo if input_sha(q,c) not in obj['rows']}
            for f in as_completed(futures):
                token=futures[f]
                try:
                    row=f.result()
                    validate_row(row)
                    obj['rows'][token]=row
                    obj['errors'].pop(token,None)
                except Exception as exc:
                    obj['errors'][token]=type(exc).__name__
                checkpoint()
        must(sig==runtime_identity() and not obj['errors'] and set(obj['rows'])==should,'unfinished ledger')
        obj['state']='SEALED_UNSCORED'
        checkpoint()

if __name__=='__main__':
    import sys
    run(sys.argv[1],'--resume' in sys.argv)
