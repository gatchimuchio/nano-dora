# SPDX-License-Identifier: Apache-2.0
import unittest
from types import SimpleNamespace
from nanodora.explicit_json_request import assess

class ExplicitJSONRequest(unittest.TestCase):
    def setUp(self):
        self.schema={"type":"object","properties":{"name":{"type":"string"},"count":{"type":"integer","minimum":1},"items":{"type":"array","items":{"type":"string"}}},"required":["name","count"],"additionalProperties":False}
        self.tools={"catalog":SimpleNamespace(name="catalog",source="declared-test",schema=self.schema)}
    def test_complete(self):
        q='Please call catalog with the following arguments: {"name":"box","count":2,"items":["a","b"]}'
        choices=('{"name":"catalog","arguments":{"name":"box","count":3,"items":["a","b"]}}','{"name":"catalog","arguments":{"count":2,"name":"box","items":["a","b"]}}')
        v=assess(q,choices,self.tools)
        self.assertEqual(v[0],1)
        self.assertEqual(assess(q,choices[::-1],self.tools),(0,v[1]))
    def test_missing(self):
        q='Invoke catalog({"name":"box"})'
        choices=("Please provide count.","Please provide name.")
        v=assess(q,choices,self.tools)
        self.assertEqual(v[0],0)
        self.assertEqual(assess(q,choices[::-1],self.tools),(1,v[1]))
    def test_rejections(self):
        choices=("Please provide count.","Please provide name.")
        for q in ('Invoke catalog({"name":"box","name":"other"})','Invoke catalog({"name":"box","count":0})','Invoke catalog({"name":"box","unknown":2})','Do not invoke catalog({"name":"box"})','Invoke other({"name":"box"})'):
            with self.subTest(q=q):self.assertIsNone(assess(q,choices,self.tools))
        self.schema["properties"]["count"]["default"]=1
        self.assertIsNone(assess('Invoke catalog({"name":"box"})',choices,self.tools))
