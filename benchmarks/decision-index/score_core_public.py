from __future__ import annotations
import argparse, hashlib, json, os
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(os.environ.get('NANO_DORA_DI_ROOT', Path.home() / 'nano-dora-runs' / 'decision-index-v2.1-core'))
RUN = ROOT / 'runs'
RESULTS = Path(os.environ.get('NANO_DORA_DI_RESULTS', RUN / 'core-public-results.jsonl'))
STATE = RESULTS.with_suffix('.state.json')
SCORED = RUN / (RESULTS.stem.replace('-results', '') + '-scored.json')
DATASETS = {
    'evalsafe-public-agreement-6611': (ROOT/'inputs/evalsafe-public-agreement-6611.jsonl', ROOT/'targets/evalsafe-public-agreement-6611.jsonl', 6582),
    'when2call-filtered-3423': (ROOT/'inputs/when2call-filtered-3423.jsonl', ROOT/'targets/when2call-filtered-3423.jsonl', 3423),
}
def sha256(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()
def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x]
def summarize(name, inputs, targets, result_map):
    if [x['request_id'] for x in inputs] != [x['request_id'] for x in targets]: raise ValueError(name+': input/target order mismatch')
    if set(result_map) != {x['request_id'] for x in inputs}: raise ValueError(name+': result/input population mismatch')
    by_kind=defaultdict(lambda:{'n':0,'answered':0,'correct':0,'score_sum':0.0,'random_pick_accuracy_sum':0.0,'uniform_probability_score_sum':0.0})
    states=Counter(); errors=Counter(); row_results=[]
    for x,t in zip(inputs,targets):
        r=result_map[x['request_id']]; k=len(x['candidates'])
        if not isinstance(r.get('reasons'),list) or not all(isinstance(v,str) for v in r['reasons']): raise ValueError(name+': missing or malformed reasons '+x['request_id'])
        if not isinstance(r.get('residuals'),list) or not all(isinstance(v,str) for v in r['residuals']): raise ValueError(name+': missing or malformed residuals '+x['request_id'])
        if r.get('probability_returned') is not False or r.get('selected_probability') is not None: raise ValueError(name+': probability output contract changed '+x['request_id'])
        if k<2 or not 0<=t['target_index']<k: raise ValueError(name+': malformed target '+x['request_id'])
        if r['state']=='COMMIT':
            i=r.get('selected_index')
            if not isinstance(i,int) or not 0<=i<k: raise ValueError(name+': invalid COMMIT '+x['request_id'])
            c=int(i==t['target_index']); p=1.0
            score=50.0*(1+c-(p-c)**2); answered=True
        else:
            if r.get('selected_index') is not None: raise ValueError(name+': non-COMMIT has selected_index '+x['request_id'])
            c=0; p=None; score=50.0*(1+1.0/(k*k)); answered=False
        q=by_kind[x['kind']]; q['n']+=1; q['answered']+=int(answered); q['correct']+=c; q['score_sum']+=score
        q['random_pick_accuracy_sum']+=1.0/k; q['uniform_probability_score_sum']+=50.0*(1+1.0/(k*k)); states[r['state']]+=1
        if r.get('error_type'): errors[str(r['error_type'])]+=1
        row_results.append({'request_id':x['request_id'],'kind':x['kind'],'state':r['state'],'error_type':r.get('error_type'),'answered':answered,'selected_index':r.get('selected_index'),'target_index':t['target_index'],'correct':c,'selected_probability':p,'decision_score':round(score,10)})
    kinds={}
    for kind,q in sorted(by_kind.items()):
        n=q['n']; kinds[kind]={'n':n,'answered':q['answered'],'unanswered':n-q['answered'],'answer_rate':q['answered']/n,'correct':q['correct'],'accuracy_all':q['correct']/n,'accuracy_answered':q['correct']/q['answered'] if q['answered'] else None,'decision_score':q['score_sum']/n,'random_single_pick_accuracy':q['random_pick_accuracy_sum']/n,'random_single_pick_decision_score':100*q['random_pick_accuracy_sum']/n,'uniform_probability_decision_score':q['uniform_probability_score_sum']/n}
    n=len(inputs)
    accuracy=sum(v['accuracy_all'] for v in kinds.values())/len(kinds) if name.startswith('evalsafe-') else sum(v['accuracy_all']*v['n'] for v in kinds.values())/n
    return {'dataset':name,'n':n,'official_n':DATASETS[name][2],'population_matches_official_count':n==DATASETS[name][2],'answered':sum(v['answered'] for v in kinds.values()),'unanswered':n-sum(v['answered'] for v in kinds.values()),'answer_rate':sum(v['answered'] for v in kinds.values())/n,'accuracy':accuracy,'decision_score':sum(v['score_sum'] for v in by_kind.values())/n,'random_single_pick_accuracy':sum(v['random_pick_accuracy_sum'] for v in by_kind.values())/n,'random_single_pick_decision_score':100*sum(v['random_pick_accuracy_sum'] for v in by_kind.values())/n,'uniform_probability_decision_score':sum(v['uniform_probability_score_sum'] for v in by_kind.values())/n,'state_counts':dict(sorted(states.items())),'error_type_counts':dict(sorted(errors.items())),'by_kind':kinds,'row_results':row_results}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--dataset', action='append', choices=tuple(DATASETS), default=None,
                    help='Score only the named benchmark. Repeat to select more than one.')
    args=ap.parse_args()
    selected_datasets=args.dataset or list(DATASETS)
    if len(set(selected_datasets))!=len(selected_datasets): raise SystemExit('--dataset values must be unique')
    state=json.loads(STATE.read_text(encoding='utf-8'))
    if state.get('status')!='COMPLETE': raise SystemExit('Refusing to score before inference is COMPLETE')
    rh=sha256(RESULTS)
    if state.get('result_sha256')!=rh: raise SystemExit('Result hash differs from closed-run manifest')
    all_results=read_jsonl(RESULTS); result_map={r['request_id']:r for r in all_results}
    if len(result_map)!=len(all_results): raise SystemExit('Duplicate result IDs')
    input_hashes={x.get('sha256') for x in state.get('input_files',[])}; expected=set(); reports=[]
    for name in selected_datasets:
        ip,tp,official_n=DATASETS[name]
        if sha256(ip) not in input_hashes: raise SystemExit(name+': input hash absent from run manifest')
        inputs=read_jsonl(ip); targets=read_jsonl(tp); expected.update(x['request_id'] for x in inputs)
        dataset_ids={x['request_id'] for x in inputs}
        reports.append(summarize(name,inputs,targets,{i:result_map[i] for i in dataset_ids if i in result_map}))
    if set(result_map)!=expected: raise SystemExit('Result IDs do not match finalized input populations')
    outdata={'created_at_utc':datetime.now(timezone.utc).isoformat(),'run_started_at_utc':state.get('started_at_utc'),'core_revision':state.get('core_revision'),'result_sha256':rh,'scorer_sha256':sha256(__file__),'scored_after_complete':True,'targets_loaded_by_runner':False,'probabilities_returned_by_core':False,'datasets':reports}
    SCORED.write_text(json.dumps(outdata,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'score_file':str(SCORED),'score_sha256':sha256(SCORED),'summary':[{k:v for k,v in r.items() if k!='row_results'} for r in reports]},ensure_ascii=False,sort_keys=True))
if __name__=='__main__': main()
