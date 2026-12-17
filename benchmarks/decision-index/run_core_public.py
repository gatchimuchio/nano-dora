from __future__ import annotations
import argparse, hashlib, json, math, multiprocessing, os, platform, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime, timezone
from pathlib import Path


MODULES = {
    'evalsafe.noul_paragraph_context': {
        'dataset': 'evalsafe-public-agreement-6611',
        'source': Path(__file__).parent / 'modules' / 'evalsafe' / 'noul_paragraph_context.py',
    },
    'when2call.tool_schema_availability': {
        'dataset': 'when2call-filtered-3423',
        'source': Path(__file__).parent / 'modules' / 'when2call' / 'tool_schema_availability.py',
    },
    'hle.scientific_reasoning': {
        'dataset': 'hle-multichoice-v1.1-canonical-decline-509',
        'source': Path(__file__).parent / 'modules' / 'hle' / 'scientific_reasoning.py',
    },
    'hle.question_context_material': {
        'dataset': 'hle-multichoice-v1.1-canonical-decline-509',
        'source': Path(__file__).parent / 'modules' / 'hle' / 'question_context_material.py',
    },
    'hle.choice_consensus': {
        'dataset': 'hle-multichoice-v1.1-canonical-decline-509',
        'source': Path(__file__).parent / 'modules' / 'hle' / 'choice_consensus.py',
    },
    'hle.candidate_verification': {
        'dataset': 'hle-multichoice-v1.1-canonical-decline-509',
        'source': Path(__file__).parent / 'modules' / 'hle' / 'candidate_verification.py',
    },
    'hle.question_context_candidate_gate': {
        'dataset': 'hle-multichoice-v1.1-canonical-decline-509',
        'source': Path(__file__).parent / 'modules' / 'hle' / 'question_context_candidate_gate.py',
    },
}


def available_worker_count() -> int:
    """Return the CPU concurrency available to this process, including cgroup limits."""
    counts = []
    process_cpu_count = getattr(os, 'process_cpu_count', None)
    if process_cpu_count is not None:
        try:
            count = process_cpu_count()
            if count:
                counts.append(count)
        except OSError:
            pass
    if hasattr(os, 'sched_getaffinity'):
        try:
            count = len(os.sched_getaffinity(0))
            if count:
                counts.append(count)
        except OSError:
            pass
    count = os.cpu_count()
    if count:
        counts.append(count)
    available = min(counts) if counts else 1

    quota = None
    period = None
    try:
        fields = Path('/sys/fs/cgroup/cpu.max').read_text(encoding='ascii').split()
        if len(fields) == 2 and fields[0] != 'max':
            quota, period = int(fields[0]), int(fields[1])
    except (OSError, ValueError):
        pass
    if quota is None:
        try:
            quota = int(Path('/sys/fs/cgroup/cpu/cpu.cfs_quota_us').read_text(encoding='ascii').strip())
            period = int(Path('/sys/fs/cgroup/cpu/cpu.cfs_period_us').read_text(encoding='ascii').strip())
        except (OSError, ValueError):
            quota = None
    if quota is not None and period and quota > 0:
        available = min(available, max(1, math.ceil(quota / period)))
    return max(1, available)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path: Path):
    """Read LF-delimited JSON records without treating U+2028 as a delimiter."""
    text = path.read_text(encoding='utf-8')
    return [json.loads(line) for line in text.split('\n') if line.strip()]


def dataset_key(request_id: str) -> str:
    if request_id.startswith('evs-public-'):
        return 'evalsafe-public-agreement-6611'
    if request_id.startswith('w2c-'):
        return 'when2call-filtered-3423'
    if request_id.startswith('hle-'):
        return 'hle-multichoice-v1.1-canonical-decline-509'
    raise ValueError('Unknown request ID prefix')


def run_one(item, enabled_modules=()):
    start = time.perf_counter()
    module_trace = []
    candidate_indices = list(range(len(item['candidates'])))
    question = item['question']
    materials = item['materials']
    scientific_modules = False
    try:
        for module_name in enabled_modules:
            module_spec = MODULES.get(module_name)
            if module_spec is None:
                raise ValueError('Unknown decision module')
            benchmark = dataset_key(item['request_id'])
            if benchmark != module_spec['dataset']:
                module_trace.append({
                    'module': module_name,
                    'scope': module_spec['dataset'],
                    'status': 'SKIPPED_OUT_OF_SCOPE',
                    'benchmark': benchmark,
                })
                continue
            local_candidates = [item['candidates'][index] for index in candidate_indices]
            if module_name == 'evalsafe.noul_paragraph_context':
                from modules.evalsafe.noul_paragraph_context import prepare_materials

                module_result = prepare_materials(item['kind'], materials)
                observation = dict(module_result.observation)
                observation['scope'] = module_spec['dataset']
                observation['eligible_candidate_indices'] = list(candidate_indices)
                module_trace.append(observation)
                materials = module_result.materials
                continue
            elif module_name == 'when2call.tool_schema_availability':
                from modules.when2call.tool_schema_availability import filter_candidates
                module_result = filter_candidates(local_candidates, item['materials'])
            elif module_name == 'hle.scientific_reasoning':
                from modules.hle.scientific_reasoning import activate

                activation = activate(question, local_candidates, materials)
                observation = dict(activation.observation)
                observation['scope'] = module_spec['dataset']
                observation['eligible_candidate_indices'] = list(candidate_indices)
                module_trace.append(observation)
                scientific_modules = activation.enabled
                continue
            elif module_name == 'hle.question_context_material':
                from modules.hle.question_context_material import prepare

                preparation = prepare(question, materials)
                observation = dict(preparation.observation)
                observation['scope'] = module_spec['dataset']
                observation['eligible_candidate_indices'] = list(candidate_indices)
                module_trace.append(observation)
                question = preparation.question
                materials = preparation.materials
                continue
            elif module_name == 'hle.choice_consensus':
                from modules.hle.choice_consensus import filter_candidates

                import nanodora
                module_result = filter_candidates(
                    question,
                    local_candidates,
                    materials,
                    lambda request: nanodora.判断(
                        request, 科学モジュール=scientific_modules
                    ),
                )
            elif module_name == 'hle.candidate_verification':
                from modules.hle.candidate_verification import filter_candidates

                import nanodora
                module_result = filter_candidates(
                    question,
                    local_candidates,
                    materials,
                    lambda request: nanodora.判断(
                        request, 科学モジュール=scientific_modules
                    ),
                )
            elif module_name == 'hle.question_context_candidate_gate':
                from modules.hle.question_context_candidate_gate import gate_candidates

                import nanodora
                module_result = gate_candidates(
                    question,
                    local_candidates,
                    materials,
                    lambda request: nanodora.判断(
                        request, 科学モジュール=scientific_modules
                    ),
                )
                question = module_result.question
                materials = module_result.materials
            else:
                raise ValueError('Decision module has no registered implementation')
            observation = dict(module_result.observation)
            observation['scope'] = module_spec['dataset']
            local_to_original = list(candidate_indices)
            if any(not isinstance(index, int) or not 0 <= index < len(local_to_original)
                   for index in module_result.candidate_indices):
                raise ValueError('Decision module returned an index outside its candidate set')
            if len(set(module_result.candidate_indices)) != len(module_result.candidate_indices):
                raise ValueError('Decision module returned duplicate candidate indices')
            mapped_indices = [
                local_to_original[index] for index in module_result.candidate_indices
            ]
            if len(mapped_indices) < 2:
                raise ValueError('Decision module returned fewer than two candidates')
            if mapped_indices != sorted(mapped_indices):
                raise ValueError('Decision module changed original candidate order')
            observation['eligible_candidate_indices'] = mapped_indices
            for index_key in ('finalist_candidate_indices', 'group_winner_indices'):
                if index_key in observation:
                    observation[index_key] = [local_to_original[index] for index in observation[index_key]]
            if 'order_verified_winner_index' in observation:
                observation['order_verified_winner_index'] = local_to_original[
                    observation['order_verified_winner_index']
                ]
            for entries_key in ('excluded', 'review'):
                if entries_key in observation:
                    observation[entries_key] = [
                        {**entry, 'candidate_index': local_to_original[entry['candidate_index']]}
                        for entry in observation[entries_key]
                    ]
            module_trace.append(observation)
            candidate_indices = observation['eligible_candidate_indices']

        import nanodora
        request = {
            '問い': question,
            '候補': [item['candidates'][index] for index in candidate_indices],
            '資料': materials,
        }
        output = nanodora.判断(request, 科学モジュール=scientific_modules)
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
    ap.add_argument('--workers', type=int, default=None,
                    help='worker-process count; defaults to the CPU maximum available to this process')
    ap.add_argument('--core-revision', required=True)
    ap.add_argument('--module', action='append', choices=tuple(MODULES), default=[])
    args = ap.parse_args()
    if len(set(args.module)) != len(args.module):
        raise SystemExit('--module values must be unique')
    module_source_sha256s = {name: sha256(MODULES[name]['source']) for name in args.module}
    result_schema = 'decision-index-core-result-v4' if args.module else 'decision-index-core-result-v2'
    if args.workers is not None and args.workers < 1:
        raise SystemExit('--workers must be positive')
    workers = args.workers if args.workers is not None else available_worker_count()
    inputs = []
    seen = set()
    for path in args.input:
        for row in read_jsonl(path):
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
        if previous.get('core_revision') != args.core_revision or previous.get('workers') != workers:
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
        'workers': workers, 'worker_selection': 'explicit' if args.workers is not None else 'available_cpu_max',
        'requests_total': len(inputs),
        'already_completed': len(completed), 'remaining_at_start': len(pending),
        'targets_loaded_by_runner': False, 'probabilities_returned_by_core': False,
        'runner_sha256': runner_sha256,
        'result_schema': result_schema,
        'modules': args.module,
        'module_source_sha256s': module_source_sha256s,
        'module_scopes': {name: MODULES[name]['dataset'] for name in args.module},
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
    with out, ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as pool:
        for _ in range(min(workers, len(pending))):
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
