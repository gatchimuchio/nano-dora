# SPDX-License-Identifier: Apache-2.0
"""Regression: sealed programs are read-only; live state must not be beside code."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

SCRIPT=Path(__file__).resolve().parents[1]/"benchmarks/gpqa/python-live-modules/live_transport_backoff.py"
spec=importlib.util.spec_from_file_location("gpqa_transport_under_test",SCRIPT)
transport=importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)


class TransportStateTest(unittest.TestCase):
    def test_read_only_code_layout_and_shared_state(self):
        # No actual URL is requested. The transport is a local stub.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            readonly=root/"code"
            readonly.mkdir()
            readonly.chmod(0o555)
            state=root/"state"
            calls=[]
            def fetch(url,headers,timeout):
                calls.append((url,timeout))
                return {"ok":True}
            try:
                # The old choice of state under a sealed code directory fails.
                with patch.object(transport,"DIRECTORY",readonly/"live-transport-state"):
                    with self.assertRaises(PermissionError):
                        transport.wrap(fetch,"Wikipedia:en")("unused",{},1)
                self.assertEqual(calls,[])
                with patch.object(transport,"DIRECTORY",state):
                    self.assertEqual(transport.wrap(fetch,"Wikipedia:en")("unused",{},1),{"ok":True})
                    self.assertEqual(len(calls),1)
                    self.assertTrue((state/"Wikipedia_en.until").is_file())
            finally:
                readonly.chmod(0o755)

    def test_rate_limit_and_provider_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)/"state"
            def limited(url,headers,timeout):
                raise HTTPError(url,429,"limit",{"Retry-After":"60"},None)
            with patch.object(transport,"DIRECTORY",state):
                with self.assertRaises(HTTPError):
                    transport.wrap(limited,"Crossref")("unused",{},1)
                with self.assertRaises(transport.ProviderCooldown):
                    transport.wrap(lambda *a:self.fail("fetch called during cooldown"),"Crossref")("unused",{},1)
                self.assertEqual(transport.wrap(lambda *a:42,"EuropePMC")("unused",{},1),42)

    def test_reject_nonprivate_storage(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)/"state"
            state.mkdir(mode=0o755)
            with patch.object(transport,"DIRECTORY",state):
                with self.assertRaises(PermissionError):
                    transport.wrap(lambda *a:42,"Crossref")("unused",{},1)
                with self.assertRaises(ValueError):
                    transport.wrap(lambda *a:42,"../escape")("unused",{},1)


if __name__=="__main__":
    unittest.main()
