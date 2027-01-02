# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual revision queue entrypoint without external requests."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"))
import revision_queue

class MainRevisionQueue(unittest.TestCase):
    def run_script(self,status,measured,current,diamond_status="completed"):
        head="b"*40
        old="a"*40
        sent=[]
        def response(args,text=True):
            if args[:2]==["git","rev-parse"]:
                return head
            url=args[-1]
            if "/branches/main" in url:
                return json.dumps({"commit":{"sha":head}})
            if "gpqa-full.yml/runs?" in url:
                return json.dumps({"workflow_runs":[{"status":diamond_status,"head_sha":old,"id":5}]})
            if "gpqa-main.yml/runs?" in url:
                runs=[{"status":status,"head_sha":old,"id":7}]
                if sent:
                    runs.append({"status":"queued","head_sha":head,"event":"workflow_dispatch","id":8})
                return json.dumps({"workflow_runs":runs})
            raise AssertionError(url)
        def dispatch(args,**kwargs):
            sent.append((args,kwargs))
        with patch.dict(os.environ,{"GITHUB_REPOSITORY":"example/repo"}),\
             patch.object(revision_queue,"fingerprint",side_effect=lambda ref,scope:current if ref=="HEAD" else measured),\
             patch.object(revision_queue.subprocess,"check_output",side_effect=response),\
             patch.object(revision_queue.subprocess,"run",side_effect=dispatch),\
             patch.object(revision_queue.time,"sleep"):
            revision_queue.main("gpqa")
        return sent
    def test_preserve_queued_and_running(self):
        for status in ("queued","pending","in_progress","waiting","requested"):
            self.assertEqual(self.run_script(status,"old","new"),[])
    def test_preserve_active_diamond(self):
        self.assertEqual(self.run_script("completed","old","new","in_progress"),[])
    def test_do_not_repeat_unchanged(self):
        self.assertEqual(self.run_script("completed","same","same"),[])
    def test_dispatch_latest_once(self):
        sent=self.run_script("completed","old","new")
        self.assertEqual(len(sent),1)
        self.assertEqual(sent[0][0],["gh","api","--method","POST","repos/example/repo/actions/workflows/gpqa-main.yml/dispatches","--input","-"])
        self.assertEqual(json.loads(sent[0][1]["input"]),{"ref":"main"})
        self.assertTrue(sent[0][1]["check"])
if __name__=="__main__":
    unittest.main()
