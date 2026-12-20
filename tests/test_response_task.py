import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'core-support'))
from document_module import response_task,response_source,BoundResponseReader,repair_response_task
from nanodora import 判断,支援設定,命題観測,_参照群

class Reader:
    名前="fixture-reader"
    版="1"
    def __init__(self,source,accepted):self.source=source;self.accepted=accepted
    def 資料観測(self,q,c,r,k,m):
        if q!=self.source or self.accepted not in c:return ()
        return (命題観測(self.accepted,("fixture input verified",)),)

def declaration():
    return {"識別子":"decl","本文":json.dumps({"name":"inspect_record","description":"Inspect a record by its identifier.","parameters":{"type":"object","properties":{"id":{"type":"string"}},"required":["id"]}})}

class ResponseTaskTests(unittest.TestCase):
    def test_canonical_roundtrip(self):
        for q in ['한국어 문장?', 'こんにちは？\nSecond line', '{"f":"a\\nb"}', 'quote " text \\ and\nnewline']:
            self.assertEqual(response_source(response_task(q)),q)
        with self.assertRaises(ValueError):response_source(response_task('hello')+' ')
    def test_exact_binding(self):
        q='새로운 기록'
        c=('good','bad')
        refs=_参照群([declaration()])
        m=BoundResponseReader(Reader(q,'good'),q,c,refs,'choice')
        self.assertEqual(m.資料観測(response_task(q),c,refs,'choice',None)[0].本文,'good')
        for args in [(response_task(q+'x'),c,refs,'choice'),(response_task(q),c[::-1],refs,'choice'),(response_task(q),c,(),'choice'),(response_task(q),c,refs,'score')]:
            self.assertEqual(m.資料観測(*args,None),())
    def test_explicit_empty_inventory_with_call_hypothesis(self):
        q='새로운 기록'
        choices=['No declared operation is available',json.dumps({"name":"inspect_record","arguments":{"id":"1"}})]
        cfg=支援設定(登録資料能力=(Reader(q,choices[0]),))
        payload={"問い":q,"候補":choices,"資料":[]}
        before=判断(payload,支援=cfg)
        self.assertEqual(before["状態"],"SUSPEND")
        after=repair_response_task(payload,cfg,before)
        self.assertEqual(after["採用"]["本文"],choices[0])
        self.assertEqual(after["支援観測"]["入力変換"]["original"],q)
        self.assertIs(repair_response_task({k:v for k,v in payload.items() if k!="資料"},cfg,before),before)

    def test_core_recovery_and_scope(self):
        q='새로운 기록'
        c=['Inspect the record','Provide unrelated information']
        cfg=支援設定(登録資料能力=(Reader(q,c[0]),))
        payload={"問い":q,"候補":c,"資料":[declaration()]}
        before=判断(payload,支援=cfg)
        self.assertEqual(before["状態"],"SUSPEND")
        self.assertIn("HDS選択:問題意味損失",before["残差"])
        after=repair_response_task(payload,cfg,before)
        self.assertEqual(after["採用"]["本文"],c[0])
        self.assertEqual(after["支援観測"]["入力変換"]["original"],q)
        for records in [[],[{"識別子":"document","本文":"not a tool"}]]:
            self.assertIs(repair_response_task({**payload,"資料":records},cfg,before),before)
        self.assertIs(repair_response_task({**payload,"形式":"score"},cfg,before),before)
        self.assertIs(repair_response_task({**payload,"候補":[c[0],c[0]]},cfg,before),before)
        self.assertIs(repair_response_task(payload,支援設定(登録資料能力=(Reader(q,'none'),)),before),before)
        self.assertIs(repair_response_task(payload,支援設定(登録資料能力=(Reader(q,c[0]),type("OtherReader",(Reader,),{"名前":"other-reader"})(q,c[1]))),before),before)
        reversed_payload={**payload,"候補":c[::-1]}
        reversed_before=判断(reversed_payload,支援=cfg)
        self.assertEqual(repair_response_task(reversed_payload,cfg,reversed_before)["採用"]["ラベル"],'B')

if __name__=='__main__':unittest.main()
