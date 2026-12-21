# SPDX-License-Identifier: Apache-2.0
"""Regression: sealed programs are read-only; live state must not be beside code."""
from pathlib import Path
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from nanodora import live_transport_backoff as transport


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

    def test_serial_and_paced_across_independent_wrappers(self):
        with tempfile.TemporaryDirectory() as d, patch.object(transport,"DIRECTORY",Path(d)/"state"), patch.object(transport,"_MIN_INTERVAL",{"Crossref":.04}):
            active, peak, starts = 0, 0, []
            guard = Lock()
            def fetch(url,headers,timeout):
                nonlocal active,peak
                with guard:
                    active += 1
                    peak = max(peak,active)
                    starts.append(time.time())
                time.sleep(.008)
                with guard:
                    active -= 1
                return {"url":url}
            wrappers = [transport.wrap(fetch,"Crossref") for _ in range(4)]
            with ThreadPoolExecutor(max_workers=4) as pool:
                out = list(pool.map(lambda i: wrappers[i](str(i),{},1), range(4)))
            self.assertEqual(len(out),4)
            self.assertEqual(peak,1)
            self.assertTrue(all(b-a>=.035 for a,b in zip(starts,starts[1:])))

    def test_success_cache_is_request_scoped_and_defensive(self):
        with tempfile.TemporaryDirectory() as d, patch.object(transport,"DIRECTORY",Path(d)/"state"), patch.object(transport,"_MIN_INTERVAL",{"Crossref":0}):
            calls, metrics = [], []
            def fetch(url,headers,timeout):
                calls.append((url,headers))
                return {"items":[1,2]}
            run = transport.wrap(fetch,"Crossref",metrics.append)
            first = run("same",{"A":"1"},1)
            first["items"].append(3)
            self.assertEqual(run("same",{"A":"1"},1),{"items":[1,2]})
            self.assertEqual(len(calls),1)
            self.assertIn("request_cache_hit",metrics)
            run("same",{"A":"2"},1)
            new_run = transport.wrap(fetch,"Crossref")
            new_run("same",{"A":"1"},1)
            self.assertEqual(len(calls),3)

    def test_wikipedia_maxlag_and_no_error_cache(self):
        with tempfile.TemporaryDirectory() as d, patch.object(transport,"DIRECTORY",Path(d)/"state"):
            calls=[]
            def fetch(url,headers,timeout):
                calls.append(url)
                return {"error":{"code":"maxlag","lag":10}}
            r=transport.wrap(fetch,"Wikipedia:en")
            url="https://en.wikipedia.org/w/api.php?action=query"
            self.assertIn("error",r(url,{},1))
            self.assertIn("maxlag=5",calls[0])
            with self.assertRaises(transport.ProviderCooldown):
                r(url,{},1)
            self.assertEqual(len(calls),1)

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
