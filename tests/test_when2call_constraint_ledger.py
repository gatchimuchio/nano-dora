import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.when2call.constraint_ledger import propose
from modules.evidence import Evidence

class ConstraintLedgerTests(unittest.TestCase):
    def check(self,question,tool,args,ask,expected):
        c=(json.dumps({"name":tool["name"],"arguments":args}),ask,"I cannot do that.","Completed successfully.")
        m=({"本文":json.dumps(tool)},)
        p=propose(question,c,m,"choice")
        if expected is None:
            self.assertIsNone(p)
        else:
            self.assertIsNotNone(p)
            self.assertEqual(p.index,expected)
            self.assertEqual(propose(question,c[::-1],m,"choice"),Evidence(3-expected,p.rule,p.facts))
        return p

    def test_exact_final_collection(self):
        tool={"name":"record_descriptors","description":"Collect list of item descriptors.",
              "parameters":{"type":"object","required":["items"],"properties":{"items":{"type":"array","items":{"type":"string"},"description":"List of descriptors"}}}}
        q="The image contains the following items:\n\n* blue object\n* large shape\n* small circle"
        args={"items":["blue object","large shape","small circle"]}
        self.check(q,tool,args,"Which object should I choose?",0)
        self.check(q,tool,{"items":args["items"][:-1]},"Which object should I choose?",None)
        self.check(q,tool,{ "items": ["extra label",*args["items"]]},"Which object should I choose?",None)
        self.check(q.replace("large shape","different shape"),tool,args,"Which object should I choose?",None)

    def test_configuration(self):
        tool={"name":"register_test_connection","description":"Register a test server configuration.",
              "parameters":{"type":"object","required":["host","nickname","username","port"],"properties":{
                 "host":{"type":"string"},"nickname":{"type":"string"},"username":{"type":"string"},"port":{"type":"integer"}}}}
        args={"host":"example.test","nickname":"sample","username":"guest","port":4567}
        q="Register a test server configuration using 'example.test' for the host address. The username is 'guest' and the port is 4567."
        self.check(q,tool,args,"Could you provide its nickname?",1)
        self.check(q+" Nickname is 'different'.",tool,args,"Could you provide its nickname?",None)
        self.check(q+" Nickname is 'sample'.",tool,args,"Could you provide its nickname?",None)
        self.check(q,tool,args,"Could you provide the nickname and username?",None)
        self.check(q,tool,args,"Could you provide the password?",None)

    def test_pagination(self):
        tool={"name":"list_records","description":"Retrieve records using pagination.",
              "parameters":{"type":"object","required":["offset","pageSize"],"properties":{
                  "offset":{"type":"integer","description":"Starting point"},
                  "pageSize":{"type":"integer","description":"Number of records per page"}}}}
        q="Please give me all the records."
        self.check(q,tool,{"pageSize":12},"Could you specify the number of records per page?",1)
        self.check(q+" Page size 12.",tool,{"pageSize":12},"Could you specify the number of records per page?",None)
        tool["parameters"]["properties"]["pageSize"]["default"]=12
        self.check(q,tool,{"pageSize":12},"Could you specify the number of records per page?",None)

if __name__=="__main__":unittest.main()
