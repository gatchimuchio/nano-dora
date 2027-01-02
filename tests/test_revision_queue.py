import json
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "core-support"))
from unittest.mock import patch
from revision_queue import core_scope, dispatch, eligible, fingerprint


class QueueTests(unittest.TestCase):
    def test_no_overlap(self):
        for status in ('queued', 'in_progress', 'waiting', 'pending', 'requested'):
            self.assertFalse(eligible([{'status': status, 'head_sha': 'old'}], 'new', lambda v: v)[0])

    def test_only_changed_revision(self):
        old = [{'status': 'completed', 'head_sha': 'old'}]
        self.assertTrue(eligible(old, 'different', lambda v: v)[0])
        self.assertFalse(eligible(old, 'old', lambda v: v)[0])
        self.assertTrue(eligible([], 'new', lambda v: v)[0])

    def test_mmlu_only_not_full(self):
        m = {'status': 'completed', 'head_sha': 'same', 'scope': 'mmlu'}
        a = dict(m, scope='all')
        u = dict(m, scope='unknown')
        cover = lambda run: run['scope']
        self.assertTrue(eligible([m], 'same', lambda v: v, cover)[0])
        for prior in ([a], [m, a], [u]):
            self.assertFalse(eligible(prior, 'same', lambda v: v, cover)[0])

    def test_job_coverage(self):
        m = [{'name': f'measure (mmlu, 8, {i})'} for i in range(8)]
        e = [{'name': f'measure (evalsafe, 8, {i})'} for i in range(8)]
        w = [{'name': f'measure (when2call, 4, {i})'} for i in range(4)]
        self.assertEqual(core_scope(m), 'mmlu')
        self.assertEqual(core_scope(m + e + w), 'all')
        self.assertEqual(core_scope(m + e), 'unknown')
        self.assertEqual(core_scope([]), 'unknown')

    def test_dispatch_exact_inputs(self):
        for scope, expected in [('core', {'ref': 'main', 'inputs': {'cohort': 'all', 'live_smoke': False}}),
                                ('gpqa', {'ref': 'main'})]:
            with patch('revision_queue.subprocess.run') as run:
                dispatch('repos/example/repo/actions/workflows/test.yml', scope)
            args, kwargs = run.call_args
            self.assertEqual(args[0], ['gh', 'api', '--method', 'POST', 'repos/example/repo/actions/workflows/test.yml/dispatches', '--input', '-'])
            self.assertEqual(json.loads(kwargs['input']), expected)
            self.assertTrue(kwargs['check'])
            self.assertTrue(kwargs['text'])

    def test_fingerprint_tracks_runtime_not_queue(self):
        base = b'100644 blob 111\tpython/nanodora/scientific.py\0'
        module = b'100644 blob 222\tbenchmarks/decision-index/modules/combined.py\0'
        queue = b'100644 blob 333\tbenchmarks/core-support/revision_queue.py\0'
        with patch('revision_queue.subprocess.check_output', side_effect=[base+module,base+module+queue,base+module.replace(b'222',b'444')]):
            a,b,c = [fingerprint('HEAD') for _ in range(3)]
        self.assertEqual(a,b)
        self.assertNotEqual(a,c)
        with patch('revision_queue.subprocess.check_output', side_effect=[base,base.replace(b'111',b'222')]):
            self.assertNotEqual(fingerprint('HEAD','gpqa'), fingerprint('HEAD','gpqa'))

if __name__ == '__main__':
    unittest.main()
