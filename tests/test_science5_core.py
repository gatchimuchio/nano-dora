# SPDX-License-Identifier: Apache-2.0
import unittest
from unittest.mock import patch
from nanodora import 判断
from nanodora.scientific import VERSION


class LaterModuleCoreTest(unittest.TestCase):
    question='An external charge q is at a distance d from the center of a grounded conducting sphere of radius R. Find the potential energy.'
    choices=['U=-kq^2R/(2*(d^2-R^2))','U=-kq^2R/(d^2-R^2)','U=kq^2R/(2*(d^2-R^2))']

    def test_new_evidence_commits_in_real_core(self):
        out=判断({'問い':self.question,'候補':self.choices},科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(out['状態'],'COMMIT')
        self.assertEqual(out['採用']['ラベル'],'A')
        self.assertEqual(out['科学計算根拠']['module_version'],VERSION)

    def test_conflicting_new_evidence_is_not_overlaid(self):
        q='Which outcome is supported?'
        r={'問い':q,'候補':['one','two','three']}
        def a(*_):
            return ((1,'example_a','x',None,('a',)),)
        def b(*_):
            return ((2,'example_b','y',None,('b',)),)
        with patch('nanodora.scientific._EXPANSION',((a,'test'),(b,'test'))):
            out=判断(r,科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(out.pop('科学計算根拠'))
        self.assertEqual(out,判断(r))
