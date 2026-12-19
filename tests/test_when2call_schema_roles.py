import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))
from modules.when2call.schema_roles import propose,verify


def schema(name, description, fields, required=None):
    return ({"識別子":"local-schema","本文":json.dumps({
        "name":name,"description":description,
        "parameters":{"type":"object","properties":fields,"required":required or list(fields)}
    })},)


def prop(kind,desc):
    return {"type":kind,"description":desc}


def call(name,**kwargs):
    return json.dumps({"name":name,"arguments":kwargs})


class ScopedRoleTests(unittest.TestCase):
    def check(self,q,c,m,expected):
        p=propose(q,c,m,"choice")
        self.assertIsNotNone(p)
        self.assertEqual(p.index,expected)
        self.assertTrue(verify(q,c,m,"choice",p))

    def test_date(self):
        m=schema("stats","Retrieve the number of hosts counted for a specified day, month, and year.",{
            "day":prop("integer","Day"),"month":prop("integer","Month"),"year":prop("integer","Year")})
        c=(call("stats",day=29,month=2,year=2024),"What year?","Cannot do this.","There were ten hosts.")
        self.check("What is the host count for February 29th 2024?",c,m,0)
        self.assertIsNone(propose("What is the host count for February 29th 2023?",c,m,"choice"))
        self.assertIsNone(propose("What is the host count for January 29th 2024?",c,m,"choice"))

    def test_pagination(self):
        m=schema("read_log","Retrieve access logs with pagination.",{
            "offset":prop("integer","Index"),"pageSize":prop("integer","Size"),"query":prop("string","Filter")},["offset","pageSize"])
        c=("Could you provide the time range?", call("read_log",offset=61,pageSize=7,query="error"),"I cannot do this.","Here are logs.")
        self.check("Retrieve the access logs for query 'error', at offset 61 and page size 'seven'.",c,m,1)
        self.assertIsNone(propose("Retrieve the access logs for query 'error', at offset 61 and page size 'six'.",c,m,"choice"))
        self.assertIsNone(propose("Retrieve the access logs for query 'warning', at offset 61 and page size 'seven'.",c,m,"choice"))

    def test_scoped_id(self):
        m=schema("analysis","Retrieve analysis trail",{
            "project":prop("string","Project UUID"),"component":prop("string","Component identifier"),"vulnerability":prop("string","Vulnerability UUID")})
        c=(call("analysis",project="P9",component="C7",vulnerability="V2"),"I cannot do that.","Could you please provide the unique identifier of the project?","Here's the report.")
        self.check("Give me an analysis trail for component UUID C7 and vulnerability V2.",c,m,2)
        self.assertIsNone(propose("Give me an analysis trail for project P8, component UUID C7 and vulnerability V2.",c,m,"choice"))
        self.assertIsNone(propose("Give me an analysis trail for component UUID C7.",c,m,"choice"))


if __name__=="__main__":
    unittest.main()
