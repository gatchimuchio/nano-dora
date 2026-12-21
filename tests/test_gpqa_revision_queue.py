# SPDX-License-Identifier: Apache-2.0
"""Test the CI coordinator without invoking GitHub or any external provider."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

WORKFLOW=Path(__file__).resolve().parents[1]/'.github/workflows/gpqa-main-drain.yml'


class MainRevisionQueue(unittest.TestCase):
    def run_script(self, status, measured, current, diamond_status="completed"):
        raw=WORKFLOW.read_text()
        script=re.search(r"^          python - <<'PY'\n(.*?)^          PY$",raw,re.M|re.S)[1]
        script='\n'.join(line[10:] for line in script.splitlines())
        tested='a'*40
        def gh_response(args, text):
            url=args[-1]
            if '/runs?' in url:
                return json.dumps({'workflow_runs':[{'status':diamond_status if 'gpqa-full.yml' in url else status,'head_sha':tested}]})
            if '/contents/' in url:
                revision=current if url.endswith('ref=main') else measured
                return json.dumps({'content':base64.b64encode(f'VERSION = "{revision}"\n'.encode()).decode()})
            raise AssertionError(url)
        with patch.dict(os.environ,{'GITHUB_REPOSITORY':'example/repo'}),patch('subprocess.check_output',side_effect=gh_response),patch('subprocess.run') as sent:
            try:exec(compile(script,'coordinator','exec'),{})
            except SystemExit as e:self.assertEqual(e.code,0)
            return sent.call_args_list

    def test_preserve_queued_and_running(self):
        for status in ('queued','pending','in_progress','waiting'):
            self.assertEqual(self.run_script(status,'science-r1','science-r2'),[])

    def test_preserve_active_diamond(self):
        self.assertEqual(self.run_script("completed","science-r1","science-r2","in_progress"),[])

    def test_do_not_repeat_unchanged(self):
        self.assertEqual(self.run_script('completed','science-r1','science-r1'),[])

    def test_dispatch_latest_once(self):
        sent=self.run_script('completed','science-r1','science-r2')
        self.assertEqual(len(sent),2)
        self.assertEqual(sent[0].args[0],['gh','api','--method','POST','repos/example/repo/actions/workflows/gpqa-main.yml/dispatches','-f','ref=main'])
        self.assertEqual(sent[1].args[0],['gh','api','--method','POST','repos/example/repo/actions/workflows/gpqa-full.yml/dispatches','-f','ref=main'])

if __name__=='__main__':unittest.main()
