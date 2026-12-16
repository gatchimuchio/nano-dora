from __future__ import annotations
import hashlib, json, os, random, re, urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get('NANO_DORA_DI_ROOT', Path.home() / 'nano-dora-runs' / 'decision-index-v2.1-core'))
SEED = 20261216
AA_METHOD = 'https://artificialanalysis.ai/methodology/decision-index'
EVALSAFE_REV = 'bda14bdd85be4d93140a842332359f526543b314'
WHEN2CALL_REV = '0582f7749df63a96fdc3070932e83e72396ace53'


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dump_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')


def dump_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='\n') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')


def top_option(probabilities):
    if not probabilities:
        return None
    maximum = max(float(p['probability']) for p in probabilities)
    top = [str(p['option']).strip().casefold() for p in probabilities
           if float(p['probability']) == maximum]
    return top[0] if len(top) == 1 else None


def evalsafe_candidates(kind, question):
    if kind == 'choice':
        return [f"{x['name']}: {x['description']}" for x in question['choices']], [str(x['name']).strip().casefold() for x in question['choices']]
    if kind == 'noul':
        levels = question['levels']
        return [f"{x['label']}: {x['description']}" for x in levels], [str(x['label']).strip().casefold() for x in levels]
    if kind == 'score':
        levels = question['levels']
        return [f"{x['value']}: {x['description']}" for x in levels], [str(x['value']).strip().casefold() for x in levels]
    raise ValueError('Unexpected EvalSafe question kind')


def fetch_methodology():
    req = urllib.request.Request(AA_METHOD, headers={'User-Agent': 'nano-dora-decision-index-reproduction/1.0'})
    data = urllib.request.urlopen(req, timeout=60).read()
    html = data.decode('utf-8', 'replace')
    matches = re.findall(r'live_(?:multiple|simple)_[A-Za-z0-9_-]+', html)
    ids = sorted(set(matches))
    if len(ids) != 229:
        raise ValueError(f'Expected 229 exact When2Call exclusion IDs, got {len(ids)}')
    snapshot = ROOT / 'source' / 'official' / 'decision-index-methodology.html'
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    snapshot.write_bytes(data)
    metadata = {
        'source_url': AA_METHOD,
        'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
        'html_sha256': sha256(snapshot),
        'unique_exclusion_id_count': len(ids),
        'listed_exclusion_id_occurrences': len(matches),
        'excluded_task_ids': ids,
    }
    dump_json(ROOT / 'targets' / 'official-when2call-exclusions.json', metadata)
    return html, ids, metadata


def build_evalsafe():
    import pyarrow.parquet as pq
    cases_path = ROOT / 'source' / 'evalsafe-onet' / 'cases.parquet'
    questions_path = ROOT / 'source' / 'evalsafe-onet' / 'questions.parquet'
    cases = {r['case_id']: r for r in pq.read_table(cases_path).to_pylist()}
    rows = pq.read_table(questions_path).to_pylist()
    rows.sort(key=lambda r: (r['case_id'], r['question_instance_id']))
    inputs, targets = [], []
    kind_counts = Counter()
    candidate_counts = Counter()
    excluded_reason_counts = Counter()
    source_candidates = Counter()
    for r in rows:
        a, b = r['openai'], r['anthropic']
        top_a = top_option(a.get('probabilities') or [])
        top_b = top_option(b.get('probabilities') or [])
        if a.get('status') != 'ok' or b.get('status') != 'ok' or top_a is None or top_b is None or top_a != top_b:
            excluded_reason_counts['not_two_unique_matching_reference_tops'] += 1
            continue
        q = json.loads(r['question_json'])
        levels, option_keys = evalsafe_candidates(r['kind'], q)
        if len(levels) != len(option_keys) or len(set(option_keys)) != len(option_keys):
            raise ValueError('EvalSafe option keys are duplicated or malformed')
        state = json.loads(r['state_json'])
        if not isinstance(state, str) or not state:
            raise ValueError('EvalSafe state must be the full document text')
        if r['kind'] == 'score':
            expected = r['consensus'].get('expected_score')
            if expected is None:
                raise ValueError('Score reference has no consensus expected_score')
            values = [float(x['value']) for x in q['levels']]
            distances = [abs(v - float(expected)) for v in values]
            nearest = min(distances)
            nearest_indices = [i for i, d in enumerate(distances) if abs(d - nearest) < 1e-12]
            if len(nearest_indices) != 1:
                raise ValueError('Ambiguous nearest score level in selected EvalSafe row')
            target_index = nearest_indices[0]
        else:
            consensus_top = top_option(r['consensus'].get('probabilities') or [])
            if consensus_top is None or consensus_top not in option_keys:
                raise ValueError('Consensus top answer cannot be mapped to question options')
            target_index = option_keys.index(consensus_top)
        if top_option(r['consensus'].get('probabilities') or []) != top_a:
            raise ValueError('Public consensus top differs from its matching reference top')
        request_id = f"evs-public-{len(inputs)+1:05d}"
        # Keep the document as a reference and the benchmark question as the query.
        inputs.append({
            'request_id': request_id,
            'kind': r['kind'],
            'question': q['instruction'],
            'candidates': levels,
            'materials': [{'識別子': 'document', '本文': state}],
        })
        targets.append({
            'request_id': request_id,
            'case_id': r['case_id'],
            'question_instance_id': r['question_instance_id'],
            'question_id': r['question_id'],
            'kind': r['kind'],
            'target_index': target_index,
            'target_reference_option': option_keys[target_index],
            'consensus_expected_score': r['consensus'].get('expected_score'),
        })
        kind_counts[r['kind']] += 1
        candidate_counts[len(levels)] += 1
        source_candidates[r['kind']] += 1
    if len(inputs) != 6611:
        raise ValueError(f'Expected reproducible public reference agreement count 6611, got {len(inputs)}')
    in_path = ROOT / 'inputs' / 'evalsafe-public-agreement-6611.jsonl'
    out_path = ROOT / 'targets' / 'evalsafe-public-agreement-6611.jsonl'
    dump_jsonl(in_path, inputs)
    dump_jsonl(out_path, targets)
    return {
        'source_rows': len(rows), 'requested_official_rows': 6582,
        'reproducible_public_agreement_rows': len(inputs),
        'difference_from_official_count': len(inputs) - 6582,
        'selection_rule': 'Both public reference outputs status=ok, each has one unique maximum probability, and normalized top option keys are equal.',
        'official_filter_exact_ids_are_not_published_for_EvalSafe': True,
        'do_not_drop_the_29_difference_rows_without_authoritative_filter': True,
        'kind_counts': dict(sorted(kind_counts.items())),
        'option_count_distribution': dict(sorted(candidate_counts.items())),
        'excluded_count': len(rows) - len(inputs),
        'input_file': str(in_path), 'input_sha256': sha256(in_path),
        'target_file': str(out_path), 'target_sha256': sha256(out_path),
    }


def build_when2call(excluded_ids, method_metadata):
    src = ROOT / 'source' / 'when2call' / 'when2call_test_mcq.jsonl'
    rows = [json.loads(line) for line in src.read_text(encoding='utf-8').splitlines() if line]
    if len(rows) != 3652:
        raise ValueError(f'Expected 3652 When2Call test rows, got {len(rows)}')
    categories = {r['correct_answer'] for r in rows}
    ask_categories = {c for c in categories if 'info' in str(c).casefold()}
    if len(ask_categories) != 1:
        raise ValueError('Cannot identify the single ask-for-information target category from the source schema')
    ask_category = next(iter(ask_categories))
    matches_by_id = defaultdict(list)
    for r in rows:
        if r['source_id'] in excluded_ids and r['correct_answer'] == ask_category:
            matches_by_id[r['source_id']].append(r)
    if len(matches_by_id) != 229 or any(len(matches_by_id[x]) != 1 for x in excluded_ids):
        raise ValueError('Exact task-ID and ask-for-information match did not produce one excluded row per listed ID')
    removed = {r['uuid'] for bucket in matches_by_id.values() for r in bucket}
    if len(removed) != 229:
        raise ValueError('When2Call row-level exclusions are not unique')
    rng = random.Random(SEED)
    kept = sorted((r for r in rows if r['uuid'] not in removed), key=lambda r: r['uuid'])
    inputs, targets = [], []
    duplicates = 0
    material_counts = Counter()
    for r in kept:
        answer_items = list(r['answers'].items())
        if len(answer_items) != 4:
            raise ValueError('When2Call row does not have exactly four reply options')
        if r['correct_answer'] not in r['answers']:
            raise ValueError('When2Call target category is not present in its answer map')
        definitions = [json.loads(x) if isinstance(x, str) else x for x in r['tools']]
        if len(definitions) > 64:
            raise ValueError('When2Call tool definitions exceed the API material limit')
        materials = [
            {'識別子': f'tool-{i}', '本文': json.dumps(definition, ensure_ascii=False, sort_keys=True, separators=(',', ':'))}
            for i, definition in enumerate(definitions, 1)
        ]
        rng.shuffle(answer_items)
        candidates = [text for _, text in answer_items]
        if len(set(candidates)) != 4:
            duplicates += 1
        material_counts[len(materials)] += 1
        target_index = next(i for i, (category, _) in enumerate(answer_items) if category == r['correct_answer'])
        request_id = f"w2c-{len(inputs)+1:05d}"
        inputs.append({'request_id': request_id, 'kind': 'choice', 'question': str(r['question']), 'candidates': candidates, 'materials': materials})
        targets.append({
            'request_id': request_id,
            'uuid': r['uuid'], 'source_id': r['source_id'],
            'target_category': r['correct_answer'], 'target_index': target_index,
            'option_categories_in_shuffled_order': [category for category, _ in answer_items],
        })
    if len(inputs) != 3423:
        raise ValueError(f'Expected 3423 retained When2Call rows, got {len(inputs)}')
    in_path = ROOT / 'inputs' / 'when2call-filtered-3423.jsonl'
    out_path = ROOT / 'targets' / 'when2call-filtered-3423.jsonl'
    dump_jsonl(in_path, inputs)
    dump_jsonl(out_path, targets)
    # Confirm all 229 IDs are filtered at row granularity, while their other same-source_id rows remain.
    id_rows = [r for r in rows if r['source_id'] in excluded_ids]
    kept_same_ids = [r for r in kept if r['source_id'] in excluded_ids]
    if len(id_rows) != 687 or len(kept_same_ids) != 458:
        raise ValueError('Source-ID collision audit failed')
    return {
        'source_rows': len(rows), 'excluded_exact_rows': len(removed), 'retained_rows': len(inputs),
        'official_task_id_count': len(excluded_ids), 'rows_sharing_excluded_source_ids': len(id_rows),
        'same_source_id_rows_retained': len(kept_same_ids), 'source_id_only_filter_used': False,
        'option_shuffle_seed': SEED, 'duplicate_candidate_text_rows': duplicates,
        'tool_definition_count_distribution': dict(sorted(material_counts.items())),
        'selection_rule': 'Exclude only the row whose source_id is in the official 229-ID list and whose correct answer is the ask-for-information category. Preserve same-source_id rows for other categories.',
        'input_file': str(in_path), 'input_sha256': sha256(in_path),
        'target_file': str(out_path), 'target_sha256': sha256(out_path),
        'methodology_html_sha256': method_metadata['html_sha256'],
    }


def main():
    _, excluded_ids, method_metadata = fetch_methodology()
    evalsafe = build_evalsafe()
    when2call = build_when2call(set(excluded_ids), method_metadata)
    # Input/target separation: inference file keys contain no row IDs or reference answers.
    for path, allowed in (
        (Path(evalsafe['input_file']), {'request_id', 'kind', 'question', 'candidates', 'materials'}),
        (Path(when2call['input_file']), {'request_id', 'kind', 'question', 'candidates', 'materials'}),
    ):
        for line in path.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if set(row) != allowed:
                raise ValueError('Inference input contains unexpected fields')
    source_manifest = {
        'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
        'evalsafe': {
            'repo': 'typesafeAI/evalsafe-onet', 'revision': EVALSAFE_REV,
            'license': 'Apache-2.0',
            'files': {p.name: sha256(p) for p in sorted((ROOT / 'source' / 'evalsafe-onet').glob('*')) if p.is_file()},
        },
        'when2call': {
            'repo': 'nvidia/When2Call', 'revision': WHEN2CALL_REV,
            'license': 'CC BY 4.0', 'test_file_sha256': sha256(ROOT / 'source' / 'when2call' / 'when2call_test_mcq.jsonl'),
        },
        'official_methodology': method_metadata,
        'option_shuffle_seed': SEED,
        'inference_target_separation': 'Separate JSONL files. The runner reads inputs and provided materials only. The scorer reads targets after all inference rows are finalized.',
        'benchmark_results_are_local_and_not_published': True,
    }
    dump_json(ROOT / 'source-manifest.json', source_manifest)
    dump_json(ROOT / 'preparation-manifest.json', {
        'project': 'Artificial Analysis Decision Index v2.1 core-only public-data baseline',
        'prepared_at_utc': datetime.now(timezone.utc).isoformat(),
        'evalsafe': evalsafe,
        'when2call': when2call,
        'private_or_gated_sets': ['AA-Paperclip', 'AA-Omniscience-Decision v1.1', 'HLE-MultiChoice v1.1 pending owner acceptance', 'AA-Symmetry v1.1'],
        'scope_note': 'The public EvalSafe artifact reproduces 6,611 rows under the documented agreement rule, not the official 6,582. No 29 rows were discarded without an authoritative exact filter. This public set is supplementary and does not satisfy the official-count gate.',
    })
    print(json.dumps({
        'evalsafe_rows': evalsafe['reproducible_public_agreement_rows'],
        'evalsafe_official_count': evalsafe['requested_official_rows'],
        'evalsafe_gap': evalsafe['difference_from_official_count'],
        'evalsafe_kind_counts': evalsafe['kind_counts'],
        'evalsafe_option_count_distribution': evalsafe['option_count_distribution'],
        'when2call_rows': when2call['retained_rows'],
        'when2call_excluded': when2call['excluded_exact_rows'],
        'when2call_source_id_collision_rows': when2call['rows_sharing_excluded_source_ids'],
        'when2call_same_source_id_retained': when2call['same_source_id_rows_retained'],
        'when2call_duplicate_candidate_text_rows': when2call['duplicate_candidate_text_rows'],
        'option_shuffle_seed': SEED,
        'inputs_have_targets_or_source_ids': False,
        'source_manifest_sha256': sha256(ROOT / 'source-manifest.json'),
        'preparation_manifest_sha256': sha256(ROOT / 'preparation-manifest.json'),
    }, ensure_ascii=False, sort_keys=True))

if __name__ == '__main__':
    main()
