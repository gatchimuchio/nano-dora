"""Request grouping remains a post-score diagnostic."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from audit_when2call_enums import conflicts, request_signature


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
