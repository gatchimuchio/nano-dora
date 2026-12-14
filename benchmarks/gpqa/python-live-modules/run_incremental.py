# SPDX-License-Identifier: Apache-2.0
"""Measure changed module decisions with fresh LIVE runs, and audit reuse for unchanged cases."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
import time

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 回答成果名
from minidora.参照 import 参照記録
from nanodora.scientific import PROOF, VERSION, ScientificCore
from run_modules_live import data, infer, SHA


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def module_identity():
    import nanodora.scientific as implementation
    folder = Path(implementation.__file__).parent
    return {'version': VERSION, 'source_sha256': {x.name: digest(x) for x in sorted(folder.glob('*.py'))}}


def signatures(io):
    signatures = []
    synthetic_reference = 参照記録(識別子='invariance-probe', 対象='synthetic irrelevant reference', 内容='A wrench has a handle.', 由来='synthetic', 供給器='invariance-probe')
    for idx, q, c, _ in data():
        compiler = 公開HDSコンパイラ()
        kernel = compiler.問題コンパイル束(q, c)
        fallback = object()
        observed = []
        for refs in ((), (synthetic_reference,)):
            core = ScientificCore(HDSコンパイラ=compiler, 最大作用回数=40)
            result = core.選択実行(q, c, カーネル正本=kernel, 初期参照=refs, _同入力基準=fallback)
            if result is fallback:
                observed.append(None)
            else:
                facts = result.状態.成果辞書()
                assert result.終端.value == 'COMMIT' and PROOF in facts and facts[回答成果名] in 'ABCD'
                observed.append(facts[回答成果名])
        if observed[0] != observed[1]:
            raise ValueError('Module branch depends on reference evidence; a fully fresh run is required')
        signatures.append((idx, observed[0]))
    put(io, {'dataset_sha256': SHA, 'identity': module_identity(), 'fresh_reference_invariant_checked': len(signatures),
             'module_decision_signatures': signatures})
    print({'identity': VERSION, 'module_commits': sum(label is not None for _,label in signatures), 'total_checks': len(signatures)}, flush=True)


def load_plan(oldpath, newpath):
    before, after = (json.loads(x.read_bytes()) for x in (oldpath,newpath))
    assert before['dataset_sha256'] == after['dataset_sha256'] == SHA
    assert before['fresh_reference_invariant_checked'] == after['fresh_reference_invariant_checked'] == 198
    assert before['identity']['version'] == 'science-2' and after['identity'] == module_identity()
    old, new = (dict(d['module_decision_signatures']) for d in (before, after))
    assert set(old) == set(new) == set(range(198))
    changed = {i for i, previous in old.items() if new[i] != previous}
    return old, new, changed


def live_changed(oldpath,newpath,out,workers):
    old, new, changed = load_plan(oldpath,newpath)
    starts = time.monotonic()
    previous = json.loads(out.read_bytes()) if out.exists() else None
    header = {'changed_requested': len(changed), 'dataset_sha256': SHA, 'identity': module_identity(),
              'module_plan_hashes': [digest(oldpath), digest(newpath)]}
    rows = {}
    if previous:
        assert all(previous[key] == value for key, value in header.items())
        rows = {row['index']:row for row in previous['rows']}
        assert set(rows) <= changed
    prior_time = previous['wall_seconds'] if previous else 0.

    def checkpoint():
        d = {**header, 'state': 'COMPLETED' if changed == set(rows) else 'RUNNING', 'completed': len(rows),
             'wall_seconds': round(time.monotonic() - starts + prior_time, 3), 'rows': list(rows.values())}
        put(out, d)
        print({key:d[key] for key in ('state','completed','changed_requested','wall_seconds')},flush=True)

    checkpoint()
    if changed <= set(rows):
        return
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context('spawn')) as pool:
        pending = {pool.submit(infer,q,c): (i,gold) for i,q,c,gold in data() if i in changed and i not in rows}
        for future in as_completed(pending):
            idx,gold = pending[future]
            value = future.result()
            choice, off = value.pop('choice'), value.pop('off_choice')
            assert value['status'] in {'COMMIT','SUSPEND'} and value['off_status'] in {'COMMIT','SUSPEND'}
            if new[idx] is not None:
                assert value['module_fired'] and new[idx] == choice
            else:
                assert not value['module_fired'] and value['off_status'] == value['status'] and choice == off
            rows[idx] = {'index':idx, 'correct': choice==gold, 'off_correct':off==gold, **value}
            checkpoint()


def combine(oldpath,newpath,full,partial,out):
    old, new, changed = load_plan(oldpath,newpath)
    base, refreshed = (json.loads(x.read_bytes()) for x in (full,partial))
    assert base['state']=='COMPLETED' and base['completed']==base['requested']==198 and base['failures']==0 and base['not_returned']==0
    assert base['dataset_sha256']==refreshed['dataset_sha256']==SHA
    assert base['module_source_sha256']==json.loads(oldpath.read_bytes())['identity']['source_sha256']['scientific.py']
    assert refreshed['identity']==module_identity() and refreshed['module_plan_hashes']==[digest(oldpath),digest(newpath)]
    assert refreshed['state']=='COMPLETED' and refreshed['completed']==refreshed['changed_requested']==len(changed)
    base_rows, new_rows = ({x['index']:x for x in h['rows']} for h in (base,refreshed))
    assert len(base_rows)==len(base['rows'])==198 and set(base_rows)==set(range(198))
    assert set(new_rows)==changed
    # Base decisions for unchanged branches have already been run LIVE; neither
    # their status nor their answers are replaced by a no-reference result.
    for i in base_rows.keys()-changed:
        assert base_rows[i]['module_fired']==(old[i] is not None)
    rows = {**base_rows, **new_rows}
    on = sum(row['correct'] for row in rows.values())
    off = sum(row['off_correct'] for row in rows.values())
    add = sum(row['correct'] and not row['off_correct'] for row in rows.values())
    loss = sum(row['off_correct'] and not row['correct'] for row in rows.values())
    assert on == off+add-loss
    statuses = Counter(row['status'] for row in rows.values())
    assert statuses['COMMIT']+statuses['SUSPEND']==198
    result = {'state':'COMPLETED','benchmark':'GPQA Diamond','dataset_sha256':SHA,'identity':module_identity(),
              'method':'Incremental LIVE E2E. Reused LIVE pairs only when their module decision branch and candidate are unchanged; reran all changed pairs with fresh LIVE sources.',
              'requested':198, 'completed':198, 'fresh_live_pairs':len(changed),'unchanged_live_pairs_reused':198-len(changed),
              'rows_with_final_references':sum(row['final_refs']>0 for row in rows.values()),'correct':on,'off_correct':off,
              'accuracy_percent_all':100*on/198,'paired_gain':add,'paired_regression':loss,
              'answered':statuses['COMMIT'],'suspended':statuses['SUSPEND'],'failures':0,
              'module_fired':sum(r['module_fired'] for r in rows.values()),
              'module_fired_correct':sum(r['module_fired'] and r['correct'] for r in rows.values()),
              'sources':{'prior_full_live_sha256':digest(full),'new_changed_live_sha256':digest(partial),
                         'module_plan_sha256':[digest(oldpath),digest(newpath)]}}
    put(out,result)
    print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    cmds=parser.add_subparsers(dest='cmd',required=True)
    sig=cmds.add_parser('signatures'); sig.add_argument('out',type=Path)
    live=cmds.add_parser('live-changed'); combine_cli=cmds.add_parser('combine')
    for sub in (live,combine_cli):
        sub.add_argument('old',type=Path); sub.add_argument('new',type=Path)
    live.add_argument('out',type=Path); live.add_argument('--workers',type=int,default=2)
    combine_cli.add_argument('full',type=Path); combine_cli.add_argument('partial',type=Path); combine_cli.add_argument('out',type=Path)
    a=parser.parse_args()
    if a.cmd=='signatures': signatures(a.out)
    elif a.cmd=='live-changed': live_changed(a.old,a.new,a.out,a.workers)
    else: combine(a.old,a.new,a.full,a.partial,a.out)
