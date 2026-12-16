from __future__ import annotations
import argparse, hashlib, json, multiprocessing, os, platform, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime, timezone
from pathlib import Path


MODULE_ID = 'tool_schema_availability'


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dataset_key(request_id: str) -> str:
    if request_id.startswith('evs-public-'):
        return 'evalsafe-public-agreement-6611'
    if request_id.startswith('w2c-'):
        return 'when2call-filtered-3423'
    raise ValueError('Unknown request ID prefix')


def run_one(item, enabled_modules=()):
    start = time.perf_counter()
    module_trace = []
    candidate_indices = list(range(len(item['candidates'])))
    try:
        for module_name in enabled_modules:
            if module_name != MODULE_ID:
                raise ValueError('Unknown decision module')
            from tool_schema_availability import filter_candidates
            module_result = filter_candidates(
                [item['candidates'][index] for index in candidate_indices],
                item['materials'],
            )
            observation = dict(module_result.observation)
            local_to_original = candidate_indices
            observation['eligible_candidate_indices'] = [local_to_original[index] for index in module_result.candidate_indices]
            observation['excluded'] = [
                {**entry, 'candidate_index': local_to_original[entry['candidate_index']]}
                for entry in observation['excluded']
            ]
            observation['review'] = [
                {**entry, 'candidate_index': local_to_original[entry['candidate_index']]}
                for entry in observation['review']
            ]
            module_trace.append(observation)
            candidate_indices = observation['eligible_candidate_indices']

        import nanodora
        request = {
            '問い': item['question'],
            '候補': [item['candidates'][index] for index in candidate_indices],
            '資料': item['materials'],
        }
        output = nanodora.判断(request, 科学モジュール=False)
        state = output['状態']
        if state not in {'COMMIT', 'SUSPEND', 'FAIL'}:
            raise ValueError('Core returned an unknown terminal state')
        adopted = output.get('採用')
        selected = None
        label = None
        reasons = output.get('理由', [])
        residuals = output.get('残差', [])
        if not isinstance(reasons, list) or not all(isinstance(x, str) for x in reasons):
            raise ValueError('Core returned malformed reasons')
        if not isinstance(residuals, list) or not all(isinstance(x, str) for x in residuals):
            raise ValueError('Core returned malformed residuals')
        if adopted is not None:
            relative_label = adopted.get('ラベル')
            if not isinstance(relative_label, str) or len(relative_label) != 1 or not ('A' <= relative_label <= 'Z'):
                result = {'request_id': item['request_id'], 'state': 'INVALID_RESULT', 'selected_index': None,
                          'selected_label': None, 'probability_returned': False, 'selected_probability': None,
                          'reasons': reasons, 'residuals': residuals,
                          'elapsed_ms': round((time.perf_counter() - start) * 1000, 1), 'error_type': 'InvalidAnswerLabel'}
                if enabled_modules:
                    result['module_trace'] = module_trace
                return result
            relative_index = ord(relative_label) - ord('A')
            if relative_index >= len(candidate_indices):
                raise ValueError('Core label is outside the filtered candidate set')
            selected = candidate_indices[relative_index]
            if selected < 26:
                label = chr(ord('A') + selected)
        result = {'request_id': item['request_id'], 'state': state, 'selected_index': selected,
                  'selected_label': label, 'probability_returned': False, 'selected_probability': None,
                  'reasons': reasons, 'residuals': residuals,
                  'elapsed_ms': round((time.perf_counter() - start) * 1000, 1), 'error_type': None}
        if enabled_modules:
            result['module_trace'] = module_trace
        return result
    except Exception as exc:
        result = {'request_id': item['request_id'], 'state': 'ERROR', 'selected_index': None,
                  'selected_label': None, 'probability_returned': False, 'selected_probability': None,
                  'reasons': [], 'residuals': [],
                  'elapsed_ms': round((time.perf_counter() - start) * 1000, 1), 'error_type': type(exc).__name__}
        if enabled_modules:
            result['module_trace'] = module_trace
        return result

def write_state(path: Path, state):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', action='append', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--workers', type=int, required=True)
    ap.add_argument('--core-revision', required=True)
    ap.add_argument('--module', action='append', choices=(MODULE_ID,), default=[])
    args = ap.parse_args()
    if len(set(args.module)) != len(args.module):
        raise SystemExit('--module values must be unique')
    module_source_sha256s = {MODULE_ID: sha256(Path(__file__).with_name('tool_schema_availability.py'))} if args.module else {}
    result_schema = 'decision-index-core-result-v3' if args.module else 'decision-index-core-result-v2'
    if args.workers < 1:
        raise SystemExit('--workers must be positive')
    inputs = []
    seen = set()
    for path in args.input:
        for line in path.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if set(row) != {'request_id', 'kind', 'question', 'candidates', 'materials'}:
                raise ValueError('Unexpected input schema')
            if row['request_id'] in seen:
                raise ValueError('Duplicate request ID across inputs')
            if not isinstance(row['question'], str) or not row['question'].strip() or not isinstance(row['candidates'], list):
                raise ValueError('Malformed core input')
            if not isinstance(row['materials'], list) or len(row['materials']) > 64:
                raise ValueError('Malformed core materials')
            for material in row['materials']:
                if not isinstance(material, dict) or {'識別子', '本文'} - material.keys() or material.keys() - {'識別子', '本文', '題名', '出典'}:
                    raise ValueError('Malformed core material schema')
                if any(not isinstance(material[key], str) or not material[key].strip() for key in material):
                    raise ValueError('Malformed core material text')
            if any(not isinstance(candidate, str) or not candidate.strip() for candidate in row['candidates']):
                raise ValueError('Malformed core candidates')
            seen.add(row['request_id'])
            inputs.append(row)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = args.out.with_suffix('.state.json')
    input_manifest = [{'path': str(p), 'sha256': sha256(p)} for p in args.input]
    runner_sha256 = sha256(Path(__file__))
    preserve_completed_manifest = False
    if args.out.exists():
        if not manifest_path.exists():
            raise ValueError('Cannot resume results without their run manifest')
        previous = json.loads(manifest_path.read_text(encoding='utf-8'))
        if [x.get('sha256') for x in previous.get('input_files', [])] != [x['sha256'] for x in input_manifest]:
            raise ValueError('Cannot resume with different input file contents or order')
        if previous.get('core_revision') != args.core_revision or previous.get('workers') != args.workers:
            raise ValueError('Cannot resume with a different core revision or worker count')
        if previous.get('modules', []) != args.module or previous.get('module_source_sha256s', {}) != module_source_sha256s:
            raise ValueError('Cannot resume with a different module configuration')
        if previous.get('result_schema') != result_schema:
            raise ValueError('Cannot resume with a different result schema')
        completed_run_matches = previous.get('status') == 'COMPLETE' and previous.get('result_sha256') == sha256(args.out)
        if previous.get('runner_sha256') != runner_sha256 and not completed_run_matches:
            raise ValueError('Cannot resume an incomplete result with a different runner version')
        preserve_completed_manifest = previous.get('status') == 'COMPLETE' and previous.get('runner_sha256') != runner_sha256
        if previous.get('status') == 'COMPLETE' and not completed_run_matches:
            raise ValueError('Completed result file differs from its run manifest')
    completed = set()
    state_counts = Counter()
    if args.out.exists():
        with args.out.open(encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row['request_id'] in completed:
                    raise ValueError('Duplicate result row')
                completed.add(row['request_id'])
                state_counts[(dataset_key(row['request_id']), row['state'])] += 1
    unexpected = completed - seen
    if unexpected:
        raise ValueError('Existing result file contains unknown request IDs')
    pending = [row for row in inputs if row['request_id'] not in completed]
    if not pending and preserve_completed_manifest:
        print(json.dumps({'status': 'COMPLETE', 'total': len(inputs), 'new': 0,
                          'result_sha256': sha256(args.out), 'manifest_preserved': True}))
        return
    started_at = datetime.now(timezone.utc).isoformat()
    meta = {
        'status': 'RUNNING', 'started_at_utc': started_at,
        'input_files': input_manifest,
        'result_file': str(args.out), 'core_revision': args.core_revision,
        'workers': args.workers, 'requests_total': len(inputs),
        'already_completed': len(completed), 'remaining_at_start': len(pending),
        'targets_loaded_by_runner': False, 'probabilities_returned_by_core': False,
        'runner_sha256': runner_sha256,
        'result_schema': result_schema,
        'modules': args.module,
        'module_source_sha256s': module_source_sha256s,
        'runtime': {'python': sys.version.split()[0], 'platform': platform.platform(), 'logical_cpus': os.cpu_count()},
    }
    write_state(manifest_path, meta)
    if not pending:
        meta.update({'status': 'COMPLETE', 'finished_at_utc': datetime.now(timezone.utc).isoformat(),
                     'completed_total': len(completed),
                     'result_sha256': sha256(args.out),
                     'state_counts': {f'{k[0]}:{k[1]}': v for k, v in sorted(state_counts.items())}})
        write_state(manifest_path, meta)
        print(json.dumps({'status': 'COMPLETE', 'total': len(inputs), 'new': 0, 'state_counts': meta['state_counts']}))
        return
    new_count = 0
    out = args.out.open('a', encoding='utf-8', newline='\n')
    ctx = multiprocessing.get_context('spawn')
    iterator = iter(pending)
    futures = {}
    with out, ProcessPoolExecutor(max_workers=args.workers, mp_context=ctx) as pool:
        for _ in range(min(args.workers, len(pending))):
            item = next(iterator, None)
            if item is not None:
                futures[pool.submit(run_one, item, tuple(args.module))] = item
        while futures:
            done, _ = wait(futures, return_when=FIRST_COMPLETED)
            for fut in done:
                item = futures.pop(fut)
                result = fut.result()
                if result['request_id'] != item['request_id']:
                    raise RuntimeError('Worker result/request mismatch')
                out.write(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')
                out.flush()
                new_count += 1
                completed.add(result['request_id'])
                key = (dataset_key(result['request_id']), result['state'])
                state_counts[key] += 1
                if new_count % 25 == 0:
                    os.fsync(out.fileno())
                if new_count % 100 == 0 or new_count == len(pending):
                    meta.update({
                        'status': 'RUNNING', 'completed_total': len(completed), 'completed_this_run': new_count,
                        'remaining': len(inputs) - len(completed),
                        'state_counts': {f'{k[0]}:{k[1]}': v for k, v in sorted(state_counts.items())},
                        'updated_at_utc': datetime.now(timezone.utc).isoformat(),
                    })
                    write_state(manifest_path, meta)
                    print(json.dumps({'completed': len(completed), 'total': len(inputs), 'remaining': len(inputs)-len(completed),
                                      'state_counts': meta['state_counts']}), flush=True)
                nxt = next(iterator, None)
                if nxt is not None:
                    futures[pool.submit(run_one, nxt, tuple(args.module))] = nxt
    os.fsync(out.fileno()) if not out.closed else None
    meta.update({
        'status': 'COMPLETE', 'finished_at_utc': datetime.now(timezone.utc).isoformat(),
        'completed_total': len(completed), 'completed_this_run': new_count, 'remaining': len(inputs)-len(completed),
        'state_counts': {f'{k[0]}:{k[1]}': v for k, v in sorted(state_counts.items())},
        'result_sha256': sha256(args.out),
    })
    write_state(manifest_path, meta)
    print(json.dumps({'status': 'COMPLETE', 'total': len(inputs), 'new': new_count, 'state_counts': meta['state_counts'],
                      'result_sha256': meta['result_sha256']}), flush=True)

if __name__ == '__main__':
    main()
