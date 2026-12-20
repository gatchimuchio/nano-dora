import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

class ManifestTests(unittest.TestCase):
    def test_source_digest_and_mutation_guard(self):
        root=Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"
        spec=importlib.util.spec_from_file_location("core_support_runner",root/"run.py")
        runner=importlib.util.module_from_spec(spec)
        sys.path.insert(0,str(root))
        try:
            spec.loader.exec_module(runner)
            first=runner.implementation_digest()
            self.assertRegex(first,r"^[0-9a-f]{64}$")
            self.assertEqual(first,runner.implementation_digest())
            self.assertIsNone(runner.file_digest(None))
            with tempfile.TemporaryDirectory() as temp:
                p=Path(temp)/"input.jsonl"
                p.write_text("first")
                before=runner.file_digest(p)
                runner.require_unchanged(before,runner.file_digest(p))
                p.write_text("second")
                with self.assertRaisesRegex(RuntimeError,"unsealed"):
                    runner.require_unchanged(before,runner.file_digest(p))
        finally:
            sys.path.remove(str(root))

    def test_checkpoint_seals_and_resumes_without_reusing_unsealed_predictions(self):
        root=Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"
        sys.path.insert(0,str(root))
        try:
            spec=importlib.util.spec_from_file_location("core_support_runner_test",root/"run.py")
            runner=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(runner)
            jobs=[(i,"id-"+str(i),{"input":i}) for i in range(7)]
            contract={"source":"fixed","block_size":3}
            with tempfile.TemporaryDirectory() as temp:
                folder=Path(temp)/"blocks"
                seen=[]
                def fail_on_second(payloads):
                    for payload in payloads:
                        self.assertEqual(set(payload),{"input"})
                        seen.append(payload["input"])
                        if payload["input"]==4:
                            raise InterruptedError("simulated executor stop")
                        yield {"status":"SUSPEND","choice":None,"observations":{}}
                with self.assertRaises(InterruptedError):
                    list(runner.checkpointed(jobs,contract,folder,3,fail_on_second,lambda:None))
                self.assertEqual(seen,[0,1,2,3,4])
                self.assertTrue((folder/"block-000000"/"manifest.json").is_file())
                self.assertFalse((folder/"block-000001").exists())
                # A partial staging directory is not a valid checkpoint.
                (folder/".staging-interrupted").mkdir()
                seen.clear()
                def infer(payloads):
                    for payload in payloads:
                        seen.append(payload["input"])
                        yield {"status":"SUSPEND","choice":None,"observations":{}}
                result=list(runner.checkpointed(jobs,contract,folder,3,infer,lambda:None))
                self.assertEqual(seen,[3,4,5,6])
                self.assertEqual([r["position"] for r in result],list(range(7)))
                self.assertEqual(list(runner.checkpointed(jobs,contract,folder,3,infer,lambda:None)),result)
                with self.assertRaisesRegex(ValueError,"contract"):
                    list(runner.checkpointed(jobs,{**contract,"source":"changed"},folder,3,infer,lambda:None))
                f=folder/"block-000000"/"predictions.jsonl"
                f.write_text(f.read_text()+"\n")
                with self.assertRaisesRegex(ValueError,"damaged"):
                    list(runner.checkpointed(jobs,contract,folder,3,infer,lambda:None))
        finally:
            sys.path.remove(str(root))

if __name__=="__main__":
    unittest.main()
