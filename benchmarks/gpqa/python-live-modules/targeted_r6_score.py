# SPDX-License-Identifier: Apache-2.0
"""Aggregate a full run over the prior misses. No per-question results leave the private ledger."""
import argparse
from collections import Counter
import json
from pathlib import Path

from score_science6_live import read_key
from score_science6r4_direct_live import score as verify_baseline
from run_science6r6_direct_live import PROFILE, runtime_identity, validate_row
from science6_trace import DATASET_SHA, SIZE, atomic_write, input_sha, json_bytes, must, public_cases, sha

def group(baseline):
    raw=Path(baseline).read_bytes()
    report=verify_baseline(raw)
    must(report['scope']==PROFILE and report['identity']['frozen']==runtime_identity()['frozen'],'Baseline runtime mismatch')
    keys=read_key()
    ledger=json.loads(raw)
    missed={r['input_sha256']:r for r in ledger['rows'] if r['choice']!=keys[r['index']][0]}
    must(len(missed)==SIZE-report['correct'],'Baseline cohort mismatch')
    return dict(source=sha(raw),dataset_sha256=DATASET_SHA,size=len(missed),input_fingerprints=sorted(missed)),missed,report


def summarize(baseline,directory):
    d=Path(directory)
    roster,old,prev=group(baseline)
    sealed=(d/'terminal.private.json').read_bytes()
    check=json.loads(sealed)
    must(check['state']=='SEALED_UNSCORED' and not check['errors'],'Pending or failed run cannot be scored')
    must(check['identity']==runtime_identity() and check['scope']==PROFILE and
         check['runner_sha256']==sha(Path(__file__).with_name('targeted_r6_run.py').read_bytes()),'Execution settings changed')
    must(json_bytes(roster)==(d/'cohort.private.json').read_bytes() and
         check['manifest_sha256']==sha(json_bytes(roster)) and
         set(check['rows'])==set(old) and check['size']==len(old),'Cohort is incomplete or altered')
    keys=read_key()
    inputs=public_cases()
    summary=Counter()
    modes={mode:Counter() for mode in ('module','fallback')}
    cross={status:Counter() for status in ('COMMIT','SUSPEND')}
    queries=Counter()
    providers=Counter()
    for digest,row in check['rows'].items():
        validate_row(row)
        prior=old[digest]
        i=prior['index']
        must(input_sha(*inputs[i][1:])==digest,'Bad input lineage')
        correct=keys[i][0]==row['choice']
        core=keys[i][0]==row['off_choice']
        for table in (summary,modes['module' if row['module_fired'] else 'fallback'],cross[prior['status']]):
            table['n']+=1
            table['correct']+=correct
            table['incorrect_answered']+=row['status']=='COMMIT' and not correct
            table['suspended']+=row['status']=='SUSPEND'
            table['with_references']+=row['final_refs']>0
            table['core_correct']+=core
            table['gain']+=correct and not core
            table['regression']+=core and not correct
        queries.update(row['live_queries'])
        providers.update(row['provider_status'])
    must(summary['correct']+summary['incorrect_answered']+summary['suspended']==len(old),'Score accounting failed')
    must(summary['correct']-summary['core_correct']==summary['gain']-summary['regression'],'Pairing failed')
    return dict(state='COMPLETED_TARGETED_DIRECT_E2E',benchmark='GPQA Diamond',subset='All previously missed or suspended items from the R4 direct run',
        dataset_sha256=DATASET_SHA,baseline_sha256=roster['source'],baseline_run_id=prev['run_id'],run_id=check['run_id'],
        baseline_full_score=prev['correct'],baseline_denominator=SIZE,
        measured_denominator=len(old),full_score=None,full_rerun=False,
        version=check['identity']['version'],started_utc=check['started'],ended_utc=check['last_checkpoint'],
        wall_seconds=check['wall_seconds'],execution_failures=0,**summary,by_decision_origin=modes,by_previous_terminal=cross,
        provider_status=providers,live_queries=queries,profile=PROFILE,
        identity_sha256=sha(json_bytes(check['identity'])),frozen_identity=check['identity']['frozen'],
        runner_sha256=check['runner_sha256'],scorer_sha256=sha(Path(__file__).read_bytes()),
        manifest_sha256=check['manifest_sha256'],ledger_sha256=sha(sealed),
        interpretation='This is an aggregate regression measurement on selected development items with newly fetched references. Do not add it to the previous full score. The model was developed on the questions and correctness feedback. No test result used for inference.')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('baseline',type=Path)
    a.add_argument('run_root',type=Path)
    a.add_argument('--report',type=Path)
    args=a.parse_args()
    if args.report is None:
        roster=group(args.baseline)[0]
        args.run_root.mkdir(mode=0o700)
        atomic_write(args.run_root/'cohort.private.json',json_bytes(roster))
    else:
        result=summarize(args.baseline,args.run_root)
        with args.report.open('x',encoding='utf-8') as f:
            json.dump(result,f,ensure_ascii=False,indent=2,sort_keys=True)
            f.write('\n')
        print({k:result[k] for k in ['state','n','correct','incorrect_answered','suspended','core_correct','by_decision_origin']})
