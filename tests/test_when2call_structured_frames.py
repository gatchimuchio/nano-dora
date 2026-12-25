"""Synthetic declared-tool request frames; no benchmark examples or keys."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

from nanodora.tool_evidence import assess
from nanodora.structured_request_frames import compile_request
from nanodora.tool_support import observe_tools


def inventory(properties, required=(), *, description="Retrieves warehouse reports", name="report_reader", **extra):
    schema={"type":"object", "properties":properties, "required":list(required), **extra}
    raw=json.dumps({"name":name,"description":description,"parameters":schema})
    return (("synthetic-contract",raw),)


def call(name, args):
    return json.dumps({"name":name,"arguments":args})


class StructuredRequestFrames(unittest.TestCase):
    def evaluate(self, request, declaration, choices):
        tools=observe_tools(request,declaration)
        result=assess(request,choices,tools)
        if result is not None:
            self.assertEqual(assess(request,choices[::-1],tools),(len(choices)-1-result[0],result[1]))
        return result

    def test_role_block_lists_quantities_and_units(self):
        declaration=inventory({
            "warehouseId":{"type":"string"},
            "categoryList":{"type":"array","items":{"type":"string","enum":["sealed","cold","fragile"]}},
            "sampleCount":{"type":"integer"},
            "maximumAge":{"type":"integer","description":"Maximum observation age in seconds"}
        }, ["warehouseId","categoryList","sampleCount","maximumAge"])
        request=("Retrieve warehouse reports with the following parameters:\n"
                 "- warehouse ID: 'WH-992'\n"
                 "- category list: sealed, cold and fragile\n"
                 "- sample count: twenty-one\n"
                 "- maximum age: 2 minutes")
        choices=(call("report_reader",{"warehouseId":"WH-992","categoryList":["sealed","cold","fragile"],"sampleCount":21,"maximumAge":120}),
                 call("report_reader",{"warehouseId":"WH-992","categoryList":["sealed","cold","fragile"],"sampleCount":21,"maximumAge":2}),
                 "Which warehouse ID should we use?", "I cannot retrieve warehouse reports.")
        tools=observe_tools(request,declaration)
        ledger=compile_request(request,next(iter(tools.values())))
        self.assertEqual(ledger.values,{"warehouseId":"WH-992","categoryList":["sealed","cold","fragile"],"sampleCount":21,"maximumAge":120})
        self.assertEqual(self.evaluate(request,declaration,choices)[0],0)
        self.assertEqual(self.evaluate(request, declaration,(choices[1],choices[2],choices[3])),None)
        # The real supplied-state bridge and HDS, not the proposed index,
        # establish the final result. Disable only this additional action
        # to compare the unchanged pre-existing capability route.
        root=Path(__file__).resolve().parents[1]
        sys.path.insert(0,str(root/"benchmarks"/"core-support"))
        sys.path.insert(0,str(root/"benchmarks"/"decision-index"))
        from nanodora import 判断, 支援設定, structured_request_frames
        from document_module import SuppliedStateReasoning, repair_response_task
        from modules import combined
        materials=[{"識別子":i,"本文":v} for i,v in declaration]
        payload={"問い":request,"候補":list(choices),"資料":materials}
        config=支援設定(登録資料能力=(SuppliedStateReasoning(),))
        def judge():
            return repair_response_task(payload,config,判断(payload,支援=config))
        with patch.object(structured_request_frames,"assess",return_value=None):
            self.assertIsNone(combined.propose(request,choices,materials,"choice"))
            self.assertEqual(judge()["状態"],"SUSPEND")
        result=judge()
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],choices[0])
        self.assertTrue(any("structured-frame-call" in fact
            for e in result["支援観測"]["能力根拠"] for fact in e["根拠"]))

    def test_nested_json_and_value_quotes_are_not_boundaries(self):
        declaration=inventory({
            "filter":{"type":"object","properties":{"title":{"type":"string"}},"required":["title"]},
            "sampleCount":{"type":"integer"},
        },["filter","sampleCount"],description="Retrieve warehouse reports")
        request='Retrieve warehouse reports; filter: {"title":"cold, sample count: 900"}; sample count: seventeen'
        choices=(call("report_reader",{"filter":{"title":"cold, sample count: 900"},"sampleCount":17}),
                 call("report_reader",{"filter":{"title":"cold"},"sampleCount":900}))
        self.assertEqual(self.evaluate(request,declaration,choices)[0],0)

    def test_dependency_requires_only_unbound_roles(self):
        declaration=inventory({"warehouseId":{"type":"string"}, "departmentCode":{"type":"string"}, "sortKey":{"type":"string"}},
                              ["warehouseId"],description="Retrieve warehouse reports",
                              dependentRequired={"warehouseId":["departmentCode"]})
        request="Retrieve warehouse reports; warehouse ID: 'Z-84'"
        choices=("Please provide the department code", "Please provide the sort key",
                 call("report_reader",{"warehouseId":"Z-84"}), "I cannot retrieve warehouse reports")
        self.assertEqual(self.evaluate(request,declaration,choices)[0],0)
        self.assertIsNone(self.evaluate(request,declaration,("Please provide the department code and sort key", *choices[1:])))

    def test_conflicts_unknown_extra_fields_and_unresolved_units(self):
        declaration=inventory({"warehouseId":{"type":"string"},"maximumAge":{"type":"integer","description":"Maximum age in seconds"}},
                              ["warehouseId","maximumAge"],description="Retrieve warehouse reports")
        choices=(call("report_reader",{"warehouseId":"WH-9","maximumAge":120}),"Please provide the maximum age")
        for req in (
            "Retrieve warehouse reports; warehouse ID: 'WH-9'; maximum age: 2 minutes; maximum age: 3 minutes",
            "Retrieve warehouse reports; warehouse ID: 'WH-9'; maximum age: 2 meters",
            "Retrieve warehouse reports; warehouse ID: 'WH-9'; maximum age: 2 minutes; please delete the inventory",
            "Retrieve warehouse reports; warehouse ID: 'WH-9'; maximum age: 2 minutes or 3 minutes",
        ):
            with self.subTest(req=req):
                self.assertIsNone(compile_request(req,next(iter(observe_tools(req,declaration).values()))))
                self.assertIsNone(self.evaluate(req,declaration,choices))

    def test_competing_tools_suspend(self):
        declaration=inventory({"sampleCount":{"type":"integer"}},["sampleCount"],description="Retrieve warehouse reports")
        rival=inventory({"sampleCount":{"type":"integer"}},["sampleCount"],description="Retrieve warehouse reports",name="other_reader")
        rival=(("other",rival[0][1]),)
        req="Retrieve warehouse reports; sample count: seven"
        choices=(call("report_reader",{"sampleCount":7}),call("other_reader",{"sampleCount":7}))
        self.assertIsNone(self.evaluate(req,declaration+rival,choices))

    def test_empty_declared_arguments_allow_complete_request(self):
        declaration=inventory({},description="Retrieves warehouse reports")
        req="Invoke report_reader"
        choices=(call("report_reader",{}), "Please provide a warehouse ID",
                 call("report_reader",{"warehouseId":"anything"}))
        self.assertEqual(self.evaluate(req,declaration,choices)[0],0)


if __name__ == "__main__":
    unittest.main()
