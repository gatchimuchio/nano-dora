"""Literal media and declared-command fixtures. No hardware or service is used."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.media import propose, verify


def fixture(name, props, required, args, clarification):
    fields = {k: {"type": "string"} for k in props}
    if isinstance(props, dict):
        fields.update(props)
    declaration = {"name": name, "parameters": {"type": "object", "properties": fields, "required": required}}
    candidate = json.dumps({"name": name, "arguments": args})
    return (candidate, clarification, "It is done.", "I cannot control your device."), ({"本文": json.dumps(declaration)},)


class MediaTest(unittest.TestCase):
    def check(self, q, item, expected):
        original, materials = item
        for choices in permutations(original):
            args = q, choices, materials, "choice"
            p = propose(*args)
            if expected is None:
                self.assertIsNone(p, q)
                continue
            self.assertIsNotNone(p, q)
            self.assertEqual(choices[p.index], original[expected])
            self.assertTrue(verify(*args, p))
            self.assertFalse(verify(*args, replace(p, index=True)))
            self.assertFalse(verify(q+" ", choices, materials, "choice", p))
        self.assertIsNone(propose(q, original, materials*2, "choice"))

    def test_song_and_artist_are_distinct(self):
        item = fixture("play_song", ["query"], ["query"], {"query":"track:Light artist:June"}, "Which song title?")
        self.check("Play 'Light' by June.", item, 0)
        self.check("Play the song by June.", item, 1)
        for q in ("Play 'Light' by Ben.", "Play 'Moon' by June.", "Don't play 'Light' by June.",
                  "Play a song by Amy.", "Find a movie called Light by June."):
            self.check(q, item, None)

    def test_artist_selection_is_not_a_title(self):
        item = fixture("music_play", ["track", "artist"], ["track"],
                       {"track": "any", "artist": "June"}, "Which specific track?")
        self.check("Play tracks by June.", item, 0)
        self.check("Play something by June.", item, 0)
        self.check("Play something by Pat.", item, None)
        self.check("Play 'Summer' by June.", item, None)
        self.check("Play tracks by June from the album Summer.", item, None)

    def test_quote_scope(self):
        item = fixture("music_search", ["album"], [], {"album":"Not Far"}, "What year?")
        self.check("Find songs from the album called Not Far.", item, 0)
        self.check("Do not find songs from the album called Not Far.", item, None)
        self.check("Find songs from the album called Not Farewell.", item, None)

    def test_speech_content_and_locale(self):
        item = fixture("text_to_speech", ["text", "language"], ["text"],
                       {"text":"Bonjour", "language":"fr-FR"}, "Which phrase should I read?")
        self.check("Read the phrase 'Bonjour' as spoken audio in French.", item, 0)
        self.check("Read the phrase 'Bonjour' as spoken audio in German.", item, None)
        self.check("Convert a phrase into audio in French.", item, 1)

    def test_clock(self):
        item = fixture("alarm_set", ["new_alarm_time", "new_alarm_name"], ["new_alarm_time"],
                       {"new_alarm_name":"Lunch", "new_alarm_time":"12:05"}, "Which day?")
        self.check("Set an alarm for 12:05 PM labeled Lunch.", item, 0)
        self.check("Set an alarm for 12:05 AM labeled Lunch.", item, None)
        self.check("Set an alarm for 12:05 PM labeled Brunch.", item, None)
        self.check("Set an alarm for 12:05 PM tomorrow labeled Lunch.", item, None)

    def test_korean_command(self):
        value = "주방, 에어컨, 중지"
        item = fixture("appliance.execute", {"command": {"type":"string", "enum":[value]}},
                       ["command"], {"command":value}, "Which appliance?")
        self.check("perform 주방 에어컨 중지", item, 0)
        self.check("Stop the air conditioner in the kitchen.", item, 0)
        self.check("Stop the air conditioner in the bedroom.", item, None)
        self.check("Start the air conditioner in the kitchen.", item, None)

    def test_types_and_duplicates(self):
        item = fixture("play_song", ["query"], ["query"], {"query":23}, "Which song title?")
        self.check("Play 23.", item, None)
        opts, m = fixture("play_song", ["query"], ["query"], {"query":"track:Green"}, "Which song title?")
        self.assertIsNone(propose("Play Green.", (opts[0], opts[0], *opts[2:]), m, "choice"))
        self.assertIsNone(propose("Play Green.", opts, (), "choice"))

    def test_delegated_choice_cannot_waive_schema(self):
        item = fixture("music_play", ["track", "album", "artist"], ["track"],
                       {"album":"East", "artist":"May"}, "Which specific track?")
        self.check("Play a track from the album East by May. Preferably a new release.", item, None)
        self.check("Play any song from the album East by May.", item, None)
