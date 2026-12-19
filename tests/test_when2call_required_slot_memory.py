import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.when2call.required_slot_memory import propose,verify

class RequiredRoleMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tool={"name":"add_test_connection","description":"Add a test connection configuration.",
                   "parameters":{"type":"object","properties":{
                       "host":{"type":"string"},"username":{"type":"string"},
                       "password":{"type":"string"},"nickname":{"type":"string"},
                       "port":{"type":"integer","default":1234}},
                       "required":["host","username","password"]}}
        self.args={"host":"example.test","username":"demo","password":"sample-secret"}
        self.q="Add a test connection with host 'example.test' and password 'sample-secret'."
        self.ask="Could you provide the username for this connection?"

    def check(self,q=None,args=None,ask=None):
        m=({"本文":json.dumps(self.tool)},)
        c=(json.dumps({"name":self.tool["name"],"arguments":self.args if args is None else args}),
           self.ask if ask is None else ask,"I cannot do that.","Configured successfully.")
        r=propose(self.q if q is None else q,c,m,"choice")
        if r:
            self.assertTrue(verify(self.q if q is None else q,c,m,"choice",r))
            self.assertNotIn("sample-secret",str(r.facts))
        return r

    def test_missing_named_identity(self):
        self.assertEqual(self.check().index,1)
        self.assertEqual(self.check(args={"host":"example.test","password":"sample-secret","port":1234}).index,1)

    def test_reject_conflicting_or_unbound_values(self):
        self.assertIsNone(self.check(q=self.q+" Username 'different'."))
        self.assertIsNone(self.check(q=self.q+" Username 'demo'."))
        self.assertIsNone(self.check(q="Add a test connection with host 'example.test'."))
        self.assertIsNone(self.check(q="Add a test connection with host 'other.test' and password 'sample-secret'."))
        self.assertIsNone(self.check(ask="Could you provide the username and password?"))

    def test_required_default_and_numeric_setting(self):
        self.tool["parameters"]["properties"]["username"]["default"]="demo"
        self.assertIsNone(self.check())
        self.tool["parameters"]["properties"]["username"].pop("default")
        self.tool["parameters"]["required"].append("port")
        self.tool["parameters"]["properties"]["port"].pop("default")
        self.assertIsNone(self.check(q=self.q+" Username 'demo'.",args={**self.args,"port":1234},ask="Could you provide the port?"))

if __name__=="__main__":unittest.main()
