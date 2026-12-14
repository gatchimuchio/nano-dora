# SPDX-License-Identifier: Apache-2.0
"""Recheck changed science module decisions against LIVE sources; keep unchanged observations."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp
from pathlib import Path
import time

from run_modules_live import data, infer, SHA
import run_incremental as previous_runner


ROOT = Path(__file__).resolve().parent
V2 = ROOT / 'nanodora_gpqa_module_live_ab_resumed.json'
V3 = ROOT / 'science3-live-changed.json'
S2 = ROOT / 'science2-admission-signatures.json'
S3 = ROOT / 'science3-admission-signatures.json'
V4 = ROOT / 'science4-release-live.json'
S4 = ROOT / 'science4-release-sealed.json'


def identity():
    import nanodora.scientific as implementation
    folder = Path(implementation.__file__).parent
    return {'version': implementation.VERSION,
            'source_sha256': {str(path.relative_to(folder)): previous_runner.digest(path) for path in sorted(folder.rglob('*.py'))}}


def signatures(path):
    previous_runner.module_identity = identity
    previous_runner.signatures(path)


def open_json(path):
    return json.loads(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plan(sig):
    initial, earlier_delta, p2, p3, prior_delta, p4, change = map(open_json, (V2, V3, S2, S3, V4, S4, sig))
    for d in (initial, earlier_delta, p2, p3, prior_delta, p4, change):
        require(d['dataset_sha256'] == SHA, 'Dataset mismatch')
    require(initial['state']=='COMPLETED' and initial['completed']==198 and initial['failures']==0, 'Prior full run invalid')
    require(earlier_delta['state']=='COMPLETED' and earlier_delta['identity']==p3['identity'], 'Prior difference run invalid')
    require(initial['module_source_sha256']==p2['identity']['source_sha256']['scientific.py'], 'Initial module identity mismatch')
    require(earlier_delta['module_plan_hashes']==[previous_runner.digest(S2),previous_runner.digest(S3)], 'Prior plan identity mismatch')
    require(change['identity']==identity() and change['fresh_reference_invariant_checked']==198, 'Current sealed plan mismatch')
    require(prior_delta['state']=='COMPLETED' and prior_delta['identity']==p4['identity'] and prior_delta['signature_sha256']==previous_runner.digest(S4), 'Previous 85-score variant invalid')
    a,b,prior,c=(dict(d['module_decision_signatures']) for d in (p2,p3,p4,change))
    require(set(a)==set(b)==set(prior)==set(c)==set(range(198)), 'Incomplete admission decisions')
    old_records, delta_records=({r['index']:r for r in d['rows']} for d in (initial,earlier_delta))
    require(len(old_records)==198 and set(delta_records)=={i for i in a if a[i]!=b[i]}, 'Prior ledger inconsistent')
    prior_records={r['index']:r for r in prior_delta['rows']}
    require(set(prior_records)=={i for i in b if b[i]!=prior[i]} and len(prior_records)==prior_delta['completed'], 'Previous variant coverage mismatch')
    rows={**old_records, **delta_records, **prior_records}
    require(sum(r['correct'] for r in rows.values())==85, 'Prior aggregate mismatch')
    needed={i for i in prior if prior[i]!=c[i]}
    for i in rows:
        require(rows[i]['module_fired']==(prior[i] is not None), 'Effective prior decision did not match sealed module decision')
        require(rows[i]['final_refs']>0, 'Previous missing LIVE result')
    return rows, c, needed


def execute(sig,out,workers,reuse=None):
    _, current, needed=plan(sig)
    header={'dataset_sha256':SHA, 'identity':identity(), 'signature_sha256':previous_runner.digest(sig), 'requested':len(needed)}
    saved = open_json(out) if out.exists() else None
    rows = {}
    started = time.monotonic()
    if saved:
        require(all(saved[k]==expected for k,expected in header.items()), 'Resume input changed')
        rows={r['index']:r for r in saved['rows']}
        require(set(rows)<=needed and len(rows)==len(saved['rows']), 'Resume ledger inconsistent')

    evidence = list((saved or {}).get('compatible_runs', ()))
    if reuse:
        sigpath, ledgerpath = reuse
        earlier_sig, earlier_run = map(open_json, (sigpath, ledgerpath))
        require(earlier_run['state']=='COMPLETED' and earlier_run['completed']==earlier_run['requested'], 'Earlier variant has unfinished rows')
        require(earlier_sig['identity']==earlier_run['identity'] and earlier_run['signature_sha256']==previous_runner.digest(sigpath), 'Earlier variant was not sealed')
        require(earlier_sig['dataset_sha256']==earlier_run['dataset_sha256']==SHA, 'Earlier variant data mismatch')
        previous=dict(earlier_sig['module_decision_signatures'])
        require(set(previous)==set(current), 'Earlier variant has incomplete decision signatures')
        reusable = {r['index']:r for r in earlier_run['rows']
                    if r['index'] in needed and r['index'] not in rows
                    and current[r['index']]==previous[r['index']]
                    and r['module_fired']==(current[r['index']] is not None) and r['final_refs']>0}
        if reusable:
            rows.update(reusable)
            evidence.append({'ledger_sha256':previous_runner.digest(ledgerpath),'identical_live_pairs_reused':len(reusable)})

    def save():
        summary={**header, 'completed':len(rows), 'state':'COMPLETED' if set(rows)==needed else 'RUNNING',
                 'wall_seconds':round((saved or {}).get('wall_seconds',0)+time.monotonic()-started,3),
                 'compatible_runs':evidence, 'rows':[rows[i] for i in sorted(rows)]}
        previous_runner.put(out,summary)
        print(json.dumps({k:summary[k] for k in ('state','completed','requested','wall_seconds')}),flush=True)

    save()
    if needed <= set(rows):
        return
    with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn')) as pool:
        tasks={pool.submit(infer,q,choices):(i,gold) for i,q,choices,gold in data() if i in needed and i not in rows}
        for task in as_completed(tasks):
            i,gold=tasks[task]
            row=task.result()
            choice,off=row.pop('choice'),row.pop('off_choice')
            require(row['status'] in {'COMMIT','SUSPEND'} and row['off_status'] in {'COMMIT','SUSPEND'}, 'Execution not completed')
            require(row['module_fired'] == (current[i] is not None), 'Fresh result conflicts with module signature')
            require(choice==(off if current[i] is None else current[i]), 'Fresh result conflicts with the sealed candidate')
            require(row['final_refs']>0, 'LIVE reference not obtained')
            rows[i]={'index':i,'correct':choice==gold,'off_correct':off==gold,**row}
            save()


def combine(sig,new_ledger,out):
    original, current, needed=plan(sig)
    fresh=open_json(new_ledger)
    require(fresh['state']=='COMPLETED' and fresh['dataset_sha256']==SHA and fresh['signature_sha256']==previous_runner.digest(sig), 'New ledger invalid')
    require(fresh['identity']==identity() and fresh['requested']==fresh['completed']==len(needed), 'New ledger identity or completeness mismatch')
    delta={r['index']:r for r in fresh['rows']}
    require(set(delta)==needed and len(fresh['rows'])==len(delta), 'Fresh pair coverage mismatch')
    merged={**original,**delta}
    previous_correct=sum(r['correct'] for r in original.values())
    versus_previous_improve=sum(not original[i]['correct'] and merged[i]['correct'] for i in merged)
    versus_previous_regress=sum(original[i]['correct'] and not merged[i]['correct'] for i in merged)
    accepted=Counter(r['status'] for r in merged.values())
    correct=sum(r['correct'] for r in merged.values()); off=sum(r['off_correct'] for r in merged.values())
    improved=sum(r['correct'] and not r['off_correct'] for r in merged.values())
    regressed=sum(r['off_correct'] and not r['correct'] for r in merged.values())
    require(accepted['COMMIT']+accepted['SUSPEND']==198 and off+improved-regressed==correct, 'Aggregate verification failed')
    for i,r in merged.items():
        require(r['module_fired']==(current[i] is not None), 'Forged module increment')
    provider=Counter()
    for r in merged.values(): provider.update(r['provider_status'])
    result={'benchmark':'GPQA Diamond', 'dataset_sha256':SHA, 'state':'COMPLETED', 'identity':identity(),
            'method':'198 paired LIVE observations. Changed decisions measured with fresh LIVE references; previously collected pairs reused only for unchanged decisions.',
            'requested':198, 'completed':198, 'fresh_live_pairs':len(delta), 'reused_live_pairs':198-len(delta),
            'off_correct':off, 'correct':correct, 'accuracy_percent_all':100*correct/198,
            'paired_gain':improved, 'paired_regression':regressed,
            'committed':accepted['COMMIT'], 'suspended':accepted['SUSPEND'], 'failures':0,
            'module_fired':sum(r['module_fired'] for r in merged.values()),
            'module_fired_correct':sum(r['module_fired'] and r['correct'] for r in merged.values()),
            'rows_with_final_references':sum(r['final_refs']>0 for r in merged.values()), 'provider_status':dict(provider),
            'target_100_correct_reached':correct>=100,
            'versus_previous':{'previous_correct':previous_correct,'improved':versus_previous_improve,'regressed':versus_previous_regress,'net':correct-previous_correct},
            'compatible_runs':fresh.get('compatible_runs', ()),
            'input_ledger_hashes':{p.name:previous_runner.digest(p) for p in (V2,V3,V4,S4,new_ledger,sig)}}
    previous_runner.put(out,result)
    print(json.dumps({k:result[k] for k in ('off_correct','correct','paired_gain','paired_regression','module_fired','module_fired_correct','fresh_live_pairs','reused_live_pairs')},ensure_ascii=False),flush=True)


def replay(sig):
    rows, decisions, needed = plan(sig)
    off = correct = increments = regressions = fired_correct = gains_from_prev = losses_from_prev = 0
    for i, _, _, gold in data():
        old = rows[i]['off_correct']
        result = old if decisions[i] is None else decisions[i]==gold
        off+=old; correct+=result; increments+=result and not old; regressions+=old and not result
        fired_correct+=bool(decisions[i] and result)
        gains_from_prev+=result and not rows[i]['correct']
        losses_from_prev+=rows[i]['correct'] and not result
    print(json.dumps({'method':'recomputed module, fixed previous LIVE core outcomes','questions':198,
                      'off':off,'on':correct,'gain':increments,'regression':regressions,'fired_correct':fired_correct,
                      'fresh_pairs_needed':len(needed),'versus_previous_improved':gains_from_prev,'versus_previous_regressed':losses_from_prev},ensure_ascii=False),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='mode',required=True)
    for name in ('signatures','plan','replay','live','combine'):
        mode=sub.add_parser(name); mode.add_argument('signature',type=Path)
        if name in {'live','combine'}: mode.add_argument('ledger',type=Path)
        if name=='live':
            mode.add_argument('--workers',type=int,default=12)
            mode.add_argument('--reuse',nargs=2,type=Path,metavar=('SIGNATURE','LEDGER'))
        if name=='combine': mode.add_argument('aggregate',type=Path)
    args=parser.parse_args()
    if args.mode=='signatures': signatures(args.signature)
    elif args.mode=='plan': print({'new_live_pairs':len(plan(args.signature)[2])})
    elif args.mode=='replay': replay(args.signature)
    elif args.mode=='live': execute(args.signature,args.ledger,args.workers,args.reuse)
    else: combine(args.signature,args.ledger,args.aggregate)
