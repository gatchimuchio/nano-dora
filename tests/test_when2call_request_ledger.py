import json
import sys
import unittest
from pathlib import Path
from nanodora import 判断,支援設定
from nanodora.tool_support import observe_tools
from nanodora.schema_request_ledger import assess

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"decision-index"))

def declaration(name,desc,props,required):
    return {"識別子":name,"本文":json.dumps({"name":name,"description":desc,
        "parameters":{"type":"object","properties":props,"required":required}})}

def call(name,**args):
    return json.dumps({"name":name,"arguments":args})

class RequestLedgerTests(unittest.TestCase):
    def check(self,q,c,m,i):
        tools=observe_tools(q,tuple((x["識別子"],x["本文"]) for x in m))
        out=assess(q,c,tools)
        if i is None:
            self.assertIsNone(out)
        else:
            self.assertIsNotNone(out)
            self.assertEqual(out[0],i)
            reversed_out=assess(q,c[::-1],tools)
            self.assertIsNotNone(reversed_out)
            self.assertEqual(reversed_out[0],len(c)-1-i)
            self.assertEqual(reversed_out[1],out[1])
            self.assertNotIn("S-81"," ".join(out[1]))

    def test_arbitrary_named_roles_and_missing_fields(self):
        tool=declaration("read_inspection_log","Retrieve inspection logs",{
            "stationCode":{"type":"string","description":"The code of the station."},
            "inspectionType":{"type":"string","enum":["thermal","visual"]},
            "batchNumber":{"type":"integer"}},["stationCode","inspectionType","batchNumber"])
        q="Could you retrieve inspection logs for station code S-81 and inspection type thermal?"
        choices=(call("read_inspection_log",stationCode="S-81",inspectionType="thermal",batchNumber=123),
                 "Could you please provide the batch number?", "I cannot retrieve logs.","The inspection log is ready.")
        self.check(q,choices,(tool,),1)
        self.check(q.replace("thermal","visual"),choices,(tool,),1)
        self.check(q.replace("thermal","unknown"),choices,(tool,),None)
        self.check(q.replace("inspection type thermal","inspection type thermal and batch number 123"),choices,(tool,),0)
        self.check(q.replace("inspection type thermal","inspection type thermal and batch number 321"),choices,(tool,),None)

    def test_enum_titles_and_explicit_structured_values(self):
        tool=declaration("create_inspection_record","Create inspection record",{
            "stationCode":{"type":"string"},
            "inspectionMode":{"type":"integer","enum":[1,2],"oneOf":[{"const":1,"title":"manual review"},{"const":2,"title":"automatic review"}]},
            "limits":{"type":"array","items":{"type":"integer"},"minItems":2}},["stationCode","inspectionMode","limits"])
        q="Create inspection record with station code 'S-81', inspection mode is automatic review, and limits: [10, 20]."
        c=(call("create_inspection_record",stationCode="S-81",inspectionMode=2,limits=[10,20]),
           call("create_inspection_record",stationCode="S-81",inspectionMode=1,limits=[10,20]),
           "What is the limits?", "Cannot create records.")
        self.check(q,c,(tool,),0)
        self.check(q.replace("[10, 20]","[20, 10]"),c,(tool,),None)
        self.check(q.replace("'S-81'","'s-81'"),c,(tool,),None)
        self.check(q.replace("automatic review","automatic review or manual review"),c,(tool,),None)

    def test_no_silent_partial_parse_and_operation_conflicts(self):
        t=declaration("read_inspection_log","Retrieve inspection logs",{
            "stationCode":{"type":"string"},"batchNumber":{"type":"integer"}},["stationCode","batchNumber"])
        q="Retrieve inspection logs for station code S-81"
        c=(call("read_inspection_log",stationCode="S-81",batchNumber=123),
           "Could you provide the batch number?","Here are the logs.","I cannot retrieve logs.")
        self.check(q,c,(t,),1)
        self.check(q+" and batch number 42",c,(t,),None)
        self.check(q+" and station code S-82",c,(t,),None)
        self.check(q+" and include calibration status",c,(t,),None)
        self.check(q.replace("Retrieve","Delete"),c,(t,),None)
        self.check(q,c,(t,declaration("fetch_inspection_logs","Fetch inspection logs",{
            "facilityCode":{"type":"string"}},["facilityCode"])),None)
        self.check(q,(c[0],"Could you provide the batch number and station code?",c[2],c[3]),(t,),None)

    def test_no_field_values_in_proof_and_public_api(self):
        t=declaration("read_inspection_log","Retrieve inspection logs",{
            "stationCode":{"type":"string"},"batchNumber":{"type":"integer"}},["stationCode","batchNumber"])
        q="Retrieve inspection logs for station code S-81"
        c=(call("read_inspection_log",stationCode="S-81",batchNumber=123),
           "Could you provide the batch number?","Here are the logs.","I cannot retrieve logs.")
        # The core may already have a compatible registered observation,
        # but a native, closed role ledger must also be usable by the API.
        out=判断({"問い":q,"候補":list(c),"資料":[t]},支援=支援設定())
        self.assertEqual(out["状態"],"COMMIT",out)
        self.assertEqual(out["採用"]["本文"],c[1])

if __name__=="__main__":
    unittest.main()
