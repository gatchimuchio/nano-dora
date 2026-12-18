"""Request grouping remains a post-score diagnostic."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from audit_when2call_enums import argument_keys, conflicts, exact_input, request_signature


class CatalogAudit(unittest.TestCase):
    def test_single_call_normalization(self):
        row = dict(question="Find a cab, please?", materials=[{"本文": "service"}],
                   candidates=['{"name":"cab","arguments":{"seats":1}}', "Looking now."])
        other = dict(row, question="Find a cab PLEASE ?",
                     candidates=["Where to?", '{"arguments":{"seats":1},"name":"cab"}'])
        self.assertEqual(request_signature(row), request_signature(other))
        for changed in (dict(row, question="Find a train, please?"), dict(row, materials=[]),
                        dict(row, candidates=['{"name":"cab","arguments":{"seats":2}}'])):
            self.assertNotEqual(request_signature(row), request_signature(changed))
        self.assertIsNone(request_signature(dict(row, candidates=row["candidates"] * 2)))

    def test_enum_mismatches_are_reported_without_coercing_arrays(self):
        props = {"size": {"enum": ["small", "large"]}, "year": {"enum": ["2030"]}}
        tool = {"parameters": {"properties": props}}
        self.assertEqual(conflicts(tool, {"year": 2030, "size": " LARGE "}), [])
        self.assertEqual(conflicts(tool, {"year": 2031, "size": ["small"]}), ["year"])

    def test_required_and_extra_names_are_not_silently_equated(self):
        tool = {"parameters": {"required": ["code", "date"],
                               "properties": {"code": {}, "date": {}, "optional": {}}}}
        self.assertEqual(argument_keys(tool, {"code": 7, "Date": 1, "added": 2}),
                         ({"date"}, {"Date", "added"}, {"date"}))
        self.assertEqual(argument_keys(tool, {"date": None, "code": "abc"}), (set(), set(), set()))
        with self.assertRaises(ValueError):
            argument_keys({"parameters": {"required": "code", "properties": {}}}, {})

    def test_full_input_grouping_keeps_all_alternatives(self):
        row = dict(question="Travel?", candidates=["a", "b", "a"], materials=[{"本文": "guide"}])
        self.assertEqual(exact_input(row), exact_input(dict(row, candidates=["a", "a", "b"])))
        for change in ({"candidates": ["a", "b"]}, {"candidates": ["a", "b", "c"]},
                       {"question": "travel?"}, {"materials": [{"本文": "other"}]}):
            self.assertNotEqual(exact_input(row), exact_input(dict(row, **change)))
