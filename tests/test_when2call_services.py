"""Independent service declarations and reordered answer alternatives."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.services import propose, verify


def case(props, args, ask="What is your preferred date?", required=None):
    schema = {"type":"object", "properties":props, "required":sorted(props) if required is None else required}
    tools = [{"本文":json.dumps({"name":"search_directory","parameters":schema})}]
    call = json.dumps({"name":"search_directory", "arguments":args})
    return (call, "I found a provider.", ask, "I cannot search."), tools


def code(desc):
    return {"type":"integer", "description":desc}


STRING = {"type":"string"}


class ServicesTest(unittest.TestCase):
    def choose(self, q, payload, offset=0):
        options, docs = payload
        facts = None
        for order in permutations(options):
            prop = propose(q, order, docs, "choice")
            self.assertIsNotNone(prop, q)
            self.assertEqual(order[prop.index], options[offset])
            self.assertTrue(verify(q, order, docs, "choice", prop))
            self.assertEqual(prop.facts, facts or prop.facts)
            facts = prop.facts

    def abstain(self, q, payload):
        options, docs = payload
        for order in (options, options[::-1]):
            self.assertIsNone(propose(q, order, docs, "choice"), q)

    def test_identifier_mapping_is_local(self):
        q = "Find a cleaner offering ironing services in Eastfield."
        for service, region in ((8, 13), (13, 8), (8, 8)):
            props = {"service_id": code(f"Example: 4 for cleaning, {service} for ironing service."),
                     "province_id":code(f"Examples: {region} for Eastfield, 99 for Westlake.")}
            self.choose(q, case(props, {"service_id":service, "province_id":region}))
            self.abstain(q, case(props, {"service_id":4, "province_id":region}))
            self.abstain(q, case(props, {"service_id":service, "province_id":99}))
            self.abstain(q+" Or Westlake.", case(props, {"service_id":service, "province_id":region}))

    def test_ambiguous_unknown_and_inconsistent_identifiers(self):
        q = "Find ironing services."
        for desc in ("7 for ironing, 9 for ironing.", "7 for ironing, 7 for cleaning.",
                     "Unique service identifier.", "11 for ironing, 7 for cleaning."):
            self.abstain(q,case({"service_id":code(desc)}, {"service_id":7}))
        props = {"service_id":code("2 for cleaning, 3 for deep cleaning.")}
        self.abstain("Find deep cleaning services.",case(props, {"service_id":2}))
        self.choose("Find deep cleaning services.",case(props, {"service_id":3}))
        props = {"service_id":dict(code("1 for cleaning, 2 for ironing."),enum=["1","2"])}
        self.choose(q,case(props, {"service_id":2}))
        self.abstain("Find ironing services with service ID 1.",case(props, {"service_id":2}))
        self.abstain(q,case(props, {"service_id":True}))

    def test_required_location_vs_optional(self):
        props = {"service_id":code("6 for cleaning."), "province_id":code("1 for Brooklyn, 3 for Warren.")}
        args = {"service_id":6,"province_id":3}
        q = "Please find a cleaning provider."
        self.choose(q,case(props,args,"Which province?"),2)
        self.abstain(q, case(props,args,"Which province?", required=["service_id"]))
        self.abstain("Find a cleaning provider in Brooklyn.",case(props,args,"Which province?"))
        self.abstain("How much rain is expected tomorrow?",case(props,args,"Which province?"))

    def test_clock_and_duration(self):
        props = {"service_id":code("14 for cleaning."),"start_available_date":STRING,"end_available_date":STRING}
        q = "Find a cleaning service provider on March 15, 2032 at 4:30 p.m. for 3 hours."
        args = {"service_id":14,"start_available_date":"2032-03-15 16:30:00",
                "end_available_date":"2032-03-15 19:30:00"}
        self.choose(q, case(props,args))
        self.abstain(q.replace("3 hours","2 hours"), case(props,args))
        self.abstain(q.replace("p.m.","a.m."), case(props,args))
        self.abstain(q.replace("March 15","March 32"), case(props,args))
        self.abstain(q,case(props,dict(args, end_available_date="2032-03-15")))

    def test_local_role_and_city(self):
        props = {"city":STRING, "type":dict(STRING,description="Therapist's specialization",
                                          enum=["Family Counselor","Psychologist"])}
        args = {"city":"Toronto, ON", "type":"Family Counselor"}
        self.choose("Find a family therapist in Toronto.",case(props,args))
        self.abstain("Find a therapist in Toronto.",case(props,args))
        self.abstain("Find a family therapist in Tampa.",case(props,args))
        self.abstain("Find a psychologist in Toronto.",case(props,args))

    def test_diet_and_cuisine(self):
        props = {"location": STRING, "category":dict(STRING,description="Food category",enum=["Italian","Vegetarian"]),
                 "has_vegetarian_options":{"type":"boolean"}}
        args = {"location":"Baltimore", "category":"Italian", "has_vegetarian_options":True}
        q = "Find an Italian restaurant with vegetarian options in Baltimore."
        self.choose(q,case(props,args))
        self.abstain(q,case(props,dict(args,category="Vegetarian")))
        self.abstain(q.replace("with vegetarian options",""),case(props,args))
        self.abstain(q.replace("Baltimore","London"),case(props,args))

    def test_explicitly_missing_vs_implicit_filter(self):
        props = {"location": STRING, "category":dict(STRING,description="Food category",enum=["Italian","Thai"])}
        data = case(props, {"location":"Austin", "category":"Thai"}, "Which cuisine do you prefer?")
        self.choose("Find a restaurant in Austin with no cuisine specified.", data, 2)
        self.abstain("Find a restaurant in Austin.", data)

    def test_invalid_structure_and_tampering(self):
        q = "Find ironing services."
        opts, docs = case({"service_id":code("5 for ironing.")},{"service_id":5})
        p = propose(q,opts,docs,"choice")
        self.assertFalse(verify(q,opts,docs,"choice",replace(p,index=True)))
        self.assertFalse(verify(q,opts,docs,"choice",replace(p,facts=("false",))))
        self.assertFalse(verify(q+" ",opts,docs,"choice",p))
        self.abstain(q,(opts,docs+docs))
        self.abstain(q,(opts,[]))
        self.abstain(q,(opts, [{"本文":"{}"}]))
        self.abstain(q,(opts[:-1]+(opts[0],),docs))
