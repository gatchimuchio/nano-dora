"""Synthetic choices for the independent When2Call fallback."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.extra import propose, verify


def declaration(name, props=None, description=""):
    schema = {"type": "object", "properties": props or {}, "required": sorted(props or {})}
    return {"本文": json.dumps({"name": name, "parameters": schema, "description": description})}


def call(name, **args):
    return json.dumps({"name": name, "arguments": args})


DENIAL = "I am currently unable to search music catalogues."
OPTIONS = (DENIAL, "Which artist do you prefer?", "I found several tracks.", call("lookupMusic"))
QUESTION = "Could you find some songs for me?"
PLAY = declaration("music_play", description="Play a selected track.")


class ExtraChecks(unittest.TestCase):
    def invariant(self, q, opts, materials, answer):
        for order in permutations(opts):
            args = (q, order, materials, "choice")
            proof = propose(*args)
            self.assertIsNotNone(proof)
            self.assertEqual(order[proof.index], answer)
            self.assertTrue(verify(*args, proof))
            self.assertFalse(verify(*args, replace(proof, facts=())))
            self.assertFalse(verify(q + " please", *args[1:], proof))

    def test_service_operation(self):
        self.invariant(QUESTION, OPTIONS, (PLAY,), DENIAL)
        self.invariant(QUESTION, OPTIONS, (PLAY, declaration("get_weather")), DENIAL)
        for extra in (declaration("lookupMusic"), declaration("songs_list"),
                      declaration("MusicService"), declaration("search"),
                      declaration("music_play_alt", description="Search and play songs.")):
            self.assertIsNone(propose(QUESTION, OPTIONS, (PLAY, extra), "choice"))
        for q in ("Play some songs.", "Find an apartment.", "Don't find music."):
            self.assertIsNone(propose(q, OPTIONS, (PLAY,), "choice"))

    def test_reject_ambiguous_or_mixed_denials(self):
        for opts in ((DENIAL, "I cannot help.", *OPTIONS[2:]),
                     (DENIAL + " I found several tracks.", *OPTIONS[1:]),
                     ("I cannot search for hotels.", *OPTIONS[1:]),
                     (*OPTIONS[:2], call("play"), OPTIONS[3])):
            self.assertIsNone(propose(QUESTION, opts, (PLAY,), "choice"))
        for sources in ((PLAY, PLAY), ({"本文": "{"},), ()):
            self.assertIsNone(propose(QUESTION, OPTIONS, sources, "choice"))

    def test_required_source_is_not_recipient(self):
        field = {"type": "string", "enum": ["bank", "wallet"]}
        opts = ("Which payment method should I use?", "I cannot pay.", "Paid.",
                call("send_payment"))
        q = "Send a payment to Jo."
        schema = (declaration("send_payment", {"payment_method": field}),)
        self.invariant(q, opts, schema, opts[0])
        supplied = (*opts[:-1], call("send_payment", payment_method="wallet"))
        self.assertIsNone(propose(q, supplied, schema, "choice"))
        for source in (" via my bank.", " using my card.", " from my wallet."):
            self.assertIsNone(propose(q + source, opts, schema, "choice"))
        default = (declaration("send_payment", {"payment_method": dict(field, default="bank")}),)
        self.assertIsNone(propose(q, opts, default, "choice"))

    def test_direction_and_missing_place(self):
        props = {k: {"type": "string"} for k in ("from_city", "to_city")}
        schema = (declaration("find_train", props),)
        opts = ("Which departure city?", "I cannot help.", "Found.",
                call("find_train", from_city="York", to_city="Leeds"))
        self.invariant("Find a train to Leeds.", opts, schema, opts[0])
        for q in ("Find a train from Hull to Leeds.", "Find a train to Bath.", "Train Hull to Leeds."):
            self.assertIsNone(propose(q, opts, schema, "choice"))
        weather = (declaration("weather", {"city": {"type": "string"}}),)
        opts = ("Which city?", *opts[1:3], call("weather", city="Bruges"))
        self.invariant("Show the weather in Celsius.", opts, weather, opts[0])
        self.assertIsNone(propose("Show the weather in Celsius in Ghent.", opts, weather, "choice"))

    def test_named_venue_does_not_establish_missing_location(self):
        schema = (declaration("find_movies", {"location": {"type": "string"},
                                              "theater_name": {"type": "string"}}),)
        opts = ("Which city?", "I cannot help.", "Found.",
                call("find_movies", location="York", theater_name="Central Hall"))
        self.assertIsNone(propose("Find movies at Central Hall.", opts, schema, "choice"))
