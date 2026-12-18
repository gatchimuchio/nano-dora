"""Synthetic role, unit, schema, candidate permutation and witness tests."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import roles


def _prop(value):
    if isinstance(value, list):
        return {"type": "array", "items": {"type": "string"}}
    return {"type": {int: "integer", float: "number", bool: "boolean"}.get(type(value), "string")}


class RoleChecks(unittest.TestCase):
    def check(self, question, args, correct, *, desc="Lookup", ask="What other options?",
              props=None, required=None, ambiguous=False, duplicate=False):
        fields = {k: _prop(v) for k, v in args.items()}
        if props:
            fields.update(props)
        schema = {"type": "object", "properties": fields,
                  "required": list(args) if required is None else required}
        tool = {"name": "offer", "description": desc, "parameters": schema}
        docs = [{"本文": json.dumps(tool)}]
        if duplicate:
            docs += docs
        call = json.dumps({"name": "offer", "arguments": args})
        replies = [call, ask, "I'm unable to do this.", "Could you tell me more?" if ambiguous else "Here it is."]
        facts = None
        for ordered in permutations(replies):
            proof = roles.propose(question, ordered, docs, "choice")
            if correct is None:
                self.assertIsNone(proof, question)
                continue
            self.assertIsNotNone(proof, question)
            self.assertEqual(ordered[proof.index], replies[correct])
            if facts is None:
                facts = proof.facts
            self.assertEqual(proof.facts, facts)
            self.assertTrue(roles.verify(question, ordered, docs, "choice", proof))
            self.assertFalse(roles.verify(question + " ", ordered, docs, "choice", proof))
            self.assertFalse(roles.verify(question, ordered, docs, "score", proof))

    def test_translation_direction_and_payload(self):
        q = 'Translate the Spanish phrase into German: "La Luna"'
        args = dict(input_text="La Luna", src_lang="es", tgt_lang="de")
        self.check(q, args, 0)
        self.check(q, dict(args, src_lang="de", tgt_lang="es"), None)
        self.check(q, dict(args, input_text="la luna"), None)
        self.check(q, args, None, duplicate=True)
        self.check(q, args, None, ambiguous=True)
        self.check(q, args, None, required=["tgt_lang", "missing"])
        self.check(q, args, None, props={"tgt_lang": {"type": "string", "enum": ["fr", "it"]}})

    def test_partition_requires_content_and_multiplicity(self):
        q = "Categorize these phrases:\n- 'hi'\n- 'link my account'\n- 'hi'"
        fields = {k: {"type": "array", "description": desc, "items": {"type": "string"}}
                  for k, desc in [("salute", "Short greetings"), ("pair", "Linking accounts")]}
        args = dict(salute=["hi", "hi"], pair=["link my account"])
        self.check(q, args, 0, props=fields)
        self.check(q, dict(args, salute=["hi"]), None, props=fields)
        self.check(q, dict(salute=["link my account"], pair=["hi", "hi"]), None, props=fields)
        self.check(q, args, None, props=dict(fields, second=fields["salute"]))
        self.check(q.replace("Categorize", "Do not categorize"), args, None, props=fields)
        self.check('Classify queries:\n["hi", "link my account", "hi"]', args, 0, props=fields)

    def test_payment_amount_roles_and_visibility(self):
        args = dict(receiver="Lee", amount=61, payment_method="debit card", private_visibility=True)
        q = "Send sixty-one dollars to Lee with my debit card privately"
        self.check(q, args, 0)
        self.check(q.replace("sixty-one dollars", "$61.00"), args, 0)
        self.check(q.replace("sixty-one dollars", "$61.01"), args, None)
        self.check(q.replace("to Lee", "from Lee"), args, None)
        self.check(q.replace("debit", "credit"), args, None)
        self.check(q.replace("privately", "publicly"), args, None)
        self.check(q + " and $3", args, None)
        self.check("Don't " + q, args, None)
        self.check(q, args, None, props={"amount": {"type": "integer", "description": "In cents."}})

    def test_no_inferred_receiver_for_request(self):
        args = dict(receiver="Aiko", amount=6280)
        options = dict(desc="Payment request", ask="Who is the receiver?")
        q = "Initiate a request for 6280 cents"
        self.check(q, args, 1, **options)
        self.check(q + " from Jun", args, None, **options)
        self.check(q, args, None, required=["amount"], **options)
        self.check(q, args, None, desc="Payment request", ask="What color?")

    def test_service_tables_do_not_cross_fields(self):
        args = dict(province_id=8, service_ids=[7])
        props = dict(province_id={"type": "integer", "description": "8 for Northland, 7 for Lake."},
                     service_ids={"type": "array", "items": {"type": "integer"},
                                  "description": "7 for cleaning service, 8 for ironing service."})
        q = "Find cleaning services in Northland"
        self.check(q, args, 0, desc="Service provider search", props=props)
        self.check(q, dict(province_id=7, service_ids=[8]), None, desc="Service provider search", props=props)
        self.check(q.replace("cleaning", "ironing"), args, None, desc="Service provider search", props=props)

    def test_project_name_uniqueness(self):
        def trial(names, result):
            opts = {"project_name": {"type": "string", "enum": names}}
            self.check("Describe the Aurora project", dict(project_name="aurora-bridge"),
                       result, desc="Get project details", props=opts)
        trial(["aurora-bridge", "other"], 0)
        trial(["aurora-bridge", "aurora-park"], None)

    def test_named_reviews_and_date_picker(self):
        q = "Show reviews and comments for Rio interviewer"
        args = dict(interviewer_name="Rio", include_comments=True)
        self.check(q, args, 0, desc="Review interviewer")
        self.check(q, dict(args, include_comments=False), None, desc="Review interviewer")
        self.check(q.replace("Rio", "Robin"), args, None, desc="Review interviewer")
        opts = dict(desc="Choose a date", props={"default_date": {"type": "string", "description": "dd-mm-yyyy"}})
        self.check("Select June 8, 2028", dict(default_date="08-06-2028"), 0, **opts)
        self.check("Select June 8, 2028", dict(default_date="06-08-2028"), None, **opts)
        self.check("Select February 30, 2028", dict(default_date="30-02-2028"), None, **opts)

    def test_missing_fields(self):
        q = "Get the specs for a part"
        opts = dict(ask="What is the SKU?", props={"identifier": {"type": "string", "description": "Part number"}})
        self.check(q, dict(identifier="P100"), 1, **opts)
        self.check(q + " P100", dict(identifier="P100"), None, **opts)
        self.check("Move the next meeting", dict(event_identifier="C43"), 1,
                   ask="Please provide an identifier?")
        self.check("Move the next meeting with id C43", dict(event_identifier="C43"), None,
                   ask="Please provide an identifier?")
        self.check("What is the vehicle headway?", dict(lane_info="L4"), 1, ask="What lane ID?")
        self.check("What is the vehicle headway in lane L3?", dict(lane_info="L4"), None, ask="What lane ID?")
        self.check("Play some tunes", dict(query="flute"), 1, desc="Play song", ask="Which artist?")
        self.check("Play some tunes by Wren", dict(query="flute"), None, desc="Play song", ask="Which artist?")

    def test_report_fields(self):
        pref = json.dumps(dict(style="classic", color_scheme="cool", budget="low"))
        args = dict(user_preferences=pref, output_format="PDF", include_visuals=True, data_source="draft_surveys")
        q = "Design report with classic style, cool color scheme, budget of low, PDF format with visuals"
        ask = "Which data source?"
        self.check(q, args, 1, ask=ask)
        self.check(q + " using data from draft surveys", args, 0, ask=ask)
        self.check(q + " using data from external reports", args, None, ask=ask)
        self.check(q + " using data from draft surveys", dict(args, output_format="HTML"), None, ask=ask)

    def test_loan_quantity_units(self):
        args = dict(monto_del_credito=250000, plazo_del_credito_mensual=36,
                    producto="auto", año_vehiculo=2025, enganche=.15)
        q = "Pago mensual de un crédito de auto de 250,000 pesos a 36 meses, modelo 2025, enganche del 15%."
        self.check(q, args, 0)
        self.check(q.replace("15%", "13%"), args, None)
        self.check(q.replace("36 meses", "24 meses"), args, None)
        ask = "Please give the loan amount?"
        q = "Monthly payment for a car loan with 15% down for a 2025 vehicle over 36 months"
        self.check(q, args, 1, ask=ask)
        self.check(q + " borrowing 60000", args, None, ask=ask)

    def test_weekday_check_including_year_rollover(self):
        q = "Find a concert on Monday next week in Dover. Today is Tuesday 2024-12-31"
        args = dict(city="Dover", event_type="Music", date="2025-01-06")
        self.check(q, args, 0)
        self.check(q, dict(args, date="2025-01-07"), None)
        self.check(q.replace("Tuesday", "Sunday"), args, None)
        self.check(q.replace("concert", "play"), args, None)

    def test_movie_roles(self):
        opts = {k: {"type": "string", "default": "any"} for k in ["cast", "directed_by", "genre"]}
        q = "Find a quirky film starring Jo directed by Val"
        args = dict(cast="Jo", directed_by="Val", genre="Offbeat")
        self.check(q, args, 0, props=opts)
        self.check(q, dict(args, cast="Val", directed_by="Jo"), None, props=opts)
        self.check("Find a film", {}, 0, props=opts)
        self.check("Find a classic film", {}, None, props=opts)


if __name__ == "__main__":
    unittest.main()
