# SPDX-License-Identifier: Apache-2.0
"""Synthetic schema frames, request composition, public API boundaries."""
import json
import unittest
from nanodora import 判断, 支援設定
from nanodora.schema_request_ledger import assess
from nanodora.tool_support import observe_tools


def declaration(name,description,props,required):
    return {"識別子":name,"本文":json.dumps({"name":name,"description":description,
        "parameters":{"type":"object","properties":props,"required":required}})}


def call(name,**args):
    return json.dumps({"name":name,"arguments":args})


class RoleCompilerTests(unittest.TestCase):
    name="retrieve_inspection_reports"
    tool=declaration(name,"Retrieve inspection reports for a site name and on a sample date.",{
        "siteName":{"type":"string","description":"Name of the site."},
        "sampleDate":{"type":"string","format":"date"}},["siteName","sampleDate"])
    q="Could you show inspection reports for North Plant on 2031-04-10?"
    choices=(call(name,siteName="South Plant",sampleDate="2031-04-10"),
             call(name,siteName="North Plant",sampleDate="2031-04-10"),
             "Which sample date should I use?","I cannot retrieve inspection reports.")

    def assert_observation(self,q,c,expected,tools=None):
        materials=tools if tools is not None else (self.tool,)
        observed=observe_tools(q,tuple((m["識別子"],m["本文"]) for m in materials))
        out=assess(q,c,observed)
        if expected is None:
            self.assertIsNone(out)
            return
        self.assertIsNotNone(out)
        self.assertEqual(out[0],expected)
        self.assertNotIn("North Plant"," ".join(out[1]))
        rev=assess(q,c[::-1],observed)
        self.assertIsNotNone(rev)
        self.assertEqual(rev,(len(c)-expected-1,out[1]))

    def test_declared_role_prepositions(self):
        self.assert_observation(self.q,self.choices,1)
        self.assert_observation(self.q.replace("North Plant","South Plant"),self.choices,0)
        self.assert_observation("Tell me about inspection reports for North Plant on 2031-04-10?",self.choices,1)
        self.assert_observation("Show inspection reports for North Plant?",self.choices,2)
        self.assert_observation(self.q.replace(" on "," near "),self.choices,None)
        self.assert_observation(self.q.replace("North Plant","north plant"),self.choices,None)
        self.assert_observation(self.q+" Include detailed calibration results.",self.choices,None)
        self.assert_observation(self.q.replace("on 2031-04-10","on 2031-04-10 or 2031-04-11"),self.choices,None)

    def test_source_signature_and_competing_roles(self):
        # The same cue and shape do not authorize a role that is absent
        # from the declaration's grammatical frame.
        t=declaration(self.name,"Retrieve inspection reports.",{
            "siteName":{"type":"string"},"sampleDate":{"type":"string","format":"date"}},
            ["siteName","sampleDate"])
        self.assert_observation(self.q,self.choices,None,(t,))
        competing=declaration("fetch_inspection_reports",
            "Fetch inspection reports for a site name and on a sample date.",
            {"siteName":{"type":"string"},"sampleDate":{"type":"string","format":"date"}},
            ["siteName","sampleDate"])
        self.assert_observation(self.q,self.choices,None,(self.tool,competing))
        # Same preposition licenses two different semantic slots: no
        # type-only guessing of the role.
        ambiguous=declaration(self.name,"Retrieve inspection reports for a site name and for a project name and on a sample date.",
            {"siteName":{"type":"string"},"projectName":{"type":"string"},"sampleDate":{"type":"string","format":"date"}},
            ["siteName","projectName","sampleDate"])
        self.assert_observation(self.q,self.choices,None,(ambiguous,))

    def test_multi_sentence_bindings(self):
        q="Retrieve inspection reports. My site name is North Plant. The sample date is 2031-04-10."
        self.assert_observation(q,self.choices,1)
        self.assert_observation("My site name is North Plant. Retrieve inspection reports. The sample date is 2031-04-10.",self.choices,1)
        self.assert_observation(q.replace("2031-04-10","unknown"),self.choices,2)
        self.assert_observation(q+" The site name is South Plant.",self.choices,None)
        self.assert_observation(q+" Send a copy to the manager.",self.choices,None)

    def test_public_api_same_registered_boundary(self):
        class NoObservation:
            名前="synthetic-independent-source"
            版="1"
            def 資料観測(self,問い,候補,資料,形式,記憶):
                return ()
        q="Show inspection reports for North Plant?"
        for support in (支援設定(),支援設定(登録資料能力=(NoObservation(),))):
            with self.subTest(registered=bool(support.登録資料能力)):
                result=判断({"問い":q,"候補":list(self.choices),"資料":[self.tool]},支援=support)
                self.assertEqual(result["状態"],"COMMIT",result)
                self.assertEqual(result["採用"]["本文"],self.choices[2])

    def test_coarse_hypothesis_does_not_block_complete_ledger(self):
        # The older missing-ID rule also proposes a clarification;
        # verify it remains independently evidential with an installed
        # module that has no observation of its own.
        class NoObservation:
            名前="synthetic-independent-source"
            版="1"
            def 資料観測(self,問い,候補,資料,形式,記憶):
                return ()
        t=declaration("retrieve_inspection_reports","Retrieve inspection reports for a site name and by a batch identifier.",
            {"siteName":{"type":"string"},"batchIdentifier":{"type":"string"}},["siteName","batchIdentifier"])
        q="Retrieve inspection reports for North Plant?"
        c=("Could you provide the batch identifier?",call("retrieve_inspection_reports",siteName="North Plant",batchIdentifier="Q-77"),
           "The inspection report is ready.","I cannot retrieve inspection reports.")
        self.assert_observation(q,c,0,(t,))
        out=判断({"問い":q,"候補":list(c),"資料":[t]},支援=支援設定(登録資料能力=(NoObservation(),)))
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],c[0])


if __name__=="__main__":
    unittest.main()
