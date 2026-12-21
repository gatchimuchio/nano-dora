# SPDX-License-Identifier: Apache-2.0
"""Ordinary API/CLI ingress, with no network access and no benchmark data."""
from collections import Counter
from io import StringIO
import json
import unittest
from unittest.mock import patch

from minidora.参照 import 参照取得診断
from nanodora import 判断, 入力不正, 支援設定
from nanodora.__main__ import _実行
from nanodora.live_science import LiveScientificReferences


class EmptyReferences:
    並列安全 = False
    診断内再試行 = True
    名称 = 'synthetic-provider'
    def __init__(self, _question):
        self.status = Counter()
        self.children = Counter()
        self.blocked = 0
    def 検索診断(self, query, limit=8):
        self.status['空'] += 1
        return (), 参照取得診断(query, self.名称, '空', 0, 1)
    def 検索(self, query, limit=8):
        return self.検索診断(query, limit)[0]


class PublicLiveScienceTest(unittest.TestCase):
    request = {'問い': 'An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume.',
               '候補': ['54 L', '49.2 L', '48 mL', '6 L']}

    def test_public_api_and_cli_same_decision(self):
        with patch('nanodora.live_science.LiveScientificReferences', EmptyReferences):
            result = 判断(self.request, 科学モジュール=True, 科学外部参照=True)
            self.assertEqual(result['状態'], 'COMMIT')
            self.assertEqual(result['採用']['本文'], '49.2 L')
            self.assertEqual(result['科学計算根拠']['law'], 'ideal_gas_equation')
            self.assertIn('off_choice', result['科学外部参照観測'])
            out = StringIO()
            self.assertEqual(_実行(StringIO(json.dumps(self.request)+'\n'), out,
                                科学モジュール=True, 科学外部参照=True), 0)
            self.assertEqual(json.loads(out.getvalue()), json.loads(json.dumps(result)))

    def test_network_opt_in_and_input_boundary(self):
        with patch('nanodora.live_science.LiveScientificReferences') as provider:
            判断(self.request, 科学モジュール=True)
            for kwargs, request in [
                ({'科学外部参照': True}, self.request),
                ({'科学外部参照': True, '科学モジュール': True, '支援': 支援設定()}, self.request),
                ({'科学外部参照': True, '科学モジュール': True}, dict(self.request, 資料=[])),
                ({'科学外部参照': True, '科学モジュール': True, '_実行構成': lambda *a: None}, self.request),
            ]:
                with self.assertRaises(入力不正):
                    判断(request, **kwargs)
            provider.assert_not_called()

    def test_verbatim_question_is_not_sent(self):
        with patch('nanodora.live_science.一般知識参照供給器') as factory:
            factory.return_value._供給器群 = []
            provider = LiveScientificReferences('A standalone question?')
            refs, diag = provider.検索診断('A standalone question? extra text')
            self.assertEqual(refs, ())
            self.assertEqual(diag.状態, '失敗')
            self.assertEqual(provider.blocked, 1)
            factory.return_value.検索診断.assert_not_called()

    def test_actual_query_budget_and_cache_are_per_decision(self):
        with patch('nanodora.live_science.一般知識参照供給器') as factory:
            factory.return_value._供給器群=[]
            factory.return_value.検索診断.return_value=((),参照取得診断("topic","mock","空",0,1))
            provider=LiveScientificReferences("A long unrelated question?")
            provider.query_limit=2
            provider.検索診断("topic alpha")
            provider.検索診断("topic alpha")
            provider.検索診断("topic beta")
            value,diag=provider.検索診断("topic gamma")
            self.assertEqual(factory.return_value.検索診断.call_count,2)
            self.assertEqual(provider.query_cache_hits,1)
            self.assertEqual(provider.budget_skips,1)
            self.assertEqual(diag.状態,"失敗")
            next_request=LiveScientificReferences("Another long question?")
            next_request.検索診断("topic alpha")
            self.assertEqual(factory.return_value.検索診断.call_count,3)

if __name__ == '__main__':
    unittest.main()
