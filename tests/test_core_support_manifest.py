import importlib.util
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

if __name__=="__main__":
    unittest.main()
