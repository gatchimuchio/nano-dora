"""Synthetic text-only checks. No operation, sensor or external API is used."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import observations


_DESKTOP = "Runs commands on a Windows machine."
_LATEST = "Returns the latest readings from sensors."
_PAST = "Return sensor readings in a timespan, sorted by timestamp."


def _prop(value):
    if type(value) is int:
        return {"type": "integer"}
    if isinstance(value, list):
        return {"type": "array", "items": {"type": "string"}}
    return {"type": "string"}


class ObservationTests(unittest.TestCase):
    def check(self, question, args, *, desc=_DESKTOP, reject=False, duplicate=False, required=None):
        props = {k: _prop(v) for k, v in args.items()}
        if "timespan" in props:
            props["timespan"]["description"] = "Duration in seconds."
        if "perPage" in props:
            props["perPage"]["description"] = "Between 2 and 40."
        tool = {"name": "example", "description": desc,
                "parameters": {"type": "object", "required": required or list(args), "properties": props}}
        docs = [{"本文": json.dumps(tool)}] * (1+int(duplicate))
        script = json.dumps({"name": "example", "arguments": args})
        expected = None
        for order in permutations((script, "Can you give more details?", "I cannot help.", "Done.")):
            x = question, order, docs, "choice"
            p = observations.propose(*x)
            if reject:
                self.assertIsNone(p)
                continue
            self.assertIsNotNone(p)
            self.assertEqual(order[p.index], script)
            self.assertTrue(observations.verify(*x, p))
            self.assertFalse(observations.verify(*x, replace(p, facts=("different",))))
            self.assertFalse(observations.verify("Please " + question, *x[1:], p))
            if expected is not None:
                self.assertEqual(p.facts, expected)
            expected = p.facts

    def test_desktop_name_is_a_whole_operand(self):
        q = "Launch the notepad application"
        self.check(q, {"command": "start notepad.exe"})
        for text in ("start calc", "start notepad && echo test", "start notepad\nfoo",
                     "start notepad file.txt"):
            self.check(q, {"command": text}, reject=True)
        self.check("Don't " + q, {"command": "start notepad"}, reject=True)
        self.check(q, {"command": "start notepad"}, desc="Runs jobs on Unix", reject=True)

    def test_location_and_client_status(self):
        self.check("Show files on F drive", {"command": "dir F:\\"})
        self.check("Show files on F drive", {"command": "dir E:\\"}, reject=True)
        self.check("Is Docker installed?", {"command": "docker --version"})
        self.check("Is Docker running?", {"command": "docker --version"}, reject=True)
        self.check("Is Docker installed?", {"command": "docker ps"}, reject=True)

    def test_delay_requires_text_quantity_and_unit(self):
        q = 'Set a timer for 50 seconds and remind me "Take a break"'
        args = {"command": 'timeout /t 50 && echo "Take a break"', "unit": "s"}
        self.check(q, args)
        self.check(q, dict(args, unit="minutes"), reject=True)
        for text in (q.replace("50", "5"), q.replace("break", "seat")):
            self.check(text, args, reject=True)

    def test_paths_have_distinct_roles(self):
        q = ("Run the Python script at f:/examples/exercise.py using "
             "the python interpreter at f:/tools/python.exe")
        args = {"command": "F:/tools/python.exe F:/examples/exercise.py"}
        self.check(q, args)
        self.check(q.replace("tools", "older"), args, reject=True)
        self.check(q.replace("exercise.py", "other.py"), args, reject=True)

    def test_reject_invalid_schema_and_duplicate_declarations(self):
        self.check("Open the camera", {"command": "start microsoft.windows.camera:"},
                   reject=True, duplicate=True)
        self.check("Open the camera", {"command": "start microsoft.windows.camera:"},
                   reject=True, required=["command", "target"])

    def test_aggregation_not_a_reading(self):
        args = dict(metrics=["humidity"], perPage=25)
        self.check("Get latest humidity readings from all sensors", args, desc=_LATEST)
        for extra in ("average", "temperature and", "total", "lowest", "yesterday"):
            self.check(f"Get latest {extra} humidity readings from all sensors", args,
                       desc=_LATEST, reject=True)

    def test_exact_network_and_metric_sets(self):
        query = "Get the latest power and voltage readings for sensors on networks 'Nx' and 'Ny'."
        args = dict(metrics=["voltage","power"], networkId=["Ny","Nx"], perPage=40)
        self.check(query, args, desc=_LATEST)
        for edits in (dict(networkId=["Nx"]), dict(networkId=["ny","Nx"]), dict(perPage=41),
                      dict(metrics=["power"]), dict(metrics=["power","power","voltage"])):
            self.check(query, {**args, **edits}, desc=_LATEST, reject=True)

    def test_relative_duration_and_filter(self):
        q = "Fetch the pressure readings from sensors for the past 7 minutes."
        args = dict(metrics=["pressure"], timespan=420)
        self.check(q, args, desc=_PAST)
        for bad in (q.replace("7", "6"), q+" Start from 2pm.", q.replace("minutes", "hours"),
                    q+" Also the last hour.", q+" Sort by sensor."):
            self.check(bad, args, desc=_PAST, reject=True)

    def test_interval_and_calendar_agree(self):
        q = ("Get the temperature readings for our sensors from yesterday 23:45 to "
             "today 00:15. Today is March 1, 2024.")
        args = dict(metrics=["temperature"], timespan=1800,
                    t0="2024-02-29T23:45:00Z", t1="2024-03-01T00:15:00Z")
        self.check(q, args, desc=_PAST)
        for bad in (q+" Use Pacific time.", q.replace("2024", "2025"), q+" Also 04:00.",
                    q.replace("00:15", "00:30")):
            self.check(bad, args, desc=_PAST, reject=True)
        self.check(q, dict(args,timespan=30), desc=_PAST, reject=True)
        self.check(q, dict(args,t1=args["t0"],t0=args["t1"]), desc=_PAST, reject=True)
