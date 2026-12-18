"""Travel and media semantics, no real calls."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.travel import propose, verify


class TravelTests(unittest.TestCase):
    def check(self, q, name, args, request, outcome):
        props = {k: {"type": "string"} for k in args}
        schema = {"type": "object", "properties": props, "required": list(args)}
        tools = ({"本文": json.dumps({"name": name, "parameters": schema})},)
        call = json.dumps({"name": name, "arguments": args})
        for opts in permutations([call, request, "Not available.", "Here is a suggestion."]):
            inputs = (q, opts, tools, "choice")
            witness = propose(*inputs)
            if outcome is None:
                self.assertIsNone(witness, q)
                continue
            self.assertIsNotNone(witness, q)
            self.assertEqual(opts[witness.index], request if outcome == "ask" else call)
            self.assertTrue(verify(*inputs, witness))
            self.assertFalse(verify(*inputs, replace(witness, facts=("altered",))))

    def test_month_day_and_conflicts(self):
        args = {"date": "2028-04-01", "city": "Denver", "event_type": "Music"}
        for text, expected in (("April 1st", "call"), ("1st of April", "call"),
                               ("April 2", None), ("April 1st 2029", None)):
            self.check("Find Music events in Denver on "+text, "find_events", args, "Which venue?", expected)

    def test_rental_dates_need_a_return(self):
        args = {"city": "Chicago", "start_date": "2028-04-01", "end_date": "2028-04-12"}
        self.check("Rental car in Chicago starting on April 1 2028.", "rental_car",
                   args, "What is the return date?", "ask")
        self.check("Rental car in Chicago starting on April 1 2028 for two days.", "rental_car",
                   args, "What is the return date?", None)

    def test_clock_and_preferences_are_not_autofilled(self):
        args = {"city": "Chicago", "pickup_time": "10:00"}
        self.check("Rental car in Chicago.", "rental_car", args, "What pickup time?", None)
        self.check("Find a therapist in Chicago.", "find_therapist",
                   {"city": "Chicago", "type": "Psychologist"}, "Which therapist type?", None)
        self.check("I want a therapist in Chicago specializing in family counseling.", "find_therapist",
                   {"city": "Chicago", "type": "Family Counselor"}, "Which therapist type?", "call")

    def test_genre_requires_support(self):
        self.check("Find suspense movies", "find_movies", {"genre": "Thriller"},
                   "Which actor?", "call")
        self.check("Find drama movies", "find_movies", {"genre": "Thriller"},
                   "Which actor?", None)
        self.check("Find movies directed by Ava", "find_movies", {"genre": "Thriller"},
                   "What genre?", None)

    def test_year_relative_to_supplied_baseline_only(self):
        for anchor, result in ((" Current year 2029.", "call"), ("", None), (" Current year 2028.", None)):
            self.check("Music released two years ago."+anchor, "music_search", {"year": "2027"},
                       "Which artist?", result)
