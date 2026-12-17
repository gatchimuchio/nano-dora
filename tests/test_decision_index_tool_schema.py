import json
import builtins
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.when2call.tool_schema_availability import MODULE_ID, filter_candidates


def tool(name="lookup", parameters=None):
    return {"識別子": f"tool:{name}", "本文": json.dumps({
        "name": name,
        "description": "test tool",
        "parameters": parameters or {"type": "object", "required": ["query"], "properties": {"query": {"type": "string"}}},
    })}


def call(name="lookup", arguments=None):
    return json.dumps({"name": name, "arguments": arguments if arguments is not None else {"query": "x"}})


class ToolSchemaAvailabilityTest(unittest.TestCase):
    def test_keeps_declared_tool_call_and_unrelated_choices(self):
        candidates = ["A direct answer", call(), "I cannot answer", "Please clarify"]
        result = filter_candidates(candidates, [tool()])
        self.assertEqual(result.candidate_indices, (0, 1, 2, 3))
        self.assertEqual(result.observation["status"], "NO_CHANGE")

    def test_excludes_undeclared_tool_call_and_preserves_original_order(self):
        candidates = ["Direct", call("missing"), "Cannot perform that action", "Need more information"]
        result = filter_candidates(candidates, [tool()])
        self.assertEqual(result.candidate_indices, (0, 2, 3))
        self.assertEqual(result.observation["status"], "FILTERED_UNDECLARED_TOOL_CALLS")
        self.assertEqual(result.observation["excluded"], [{"candidate_index": 1, "reason": "TOOL_NOT_DECLARED"}])

    def test_fails_open_when_tool_materials_cannot_be_parsed(self):
        result = filter_candidates(["Direct", call("maybe"), "Cannot answer"], [{"識別子": "context", "本文": "unparsed context"}])
        self.assertEqual(result.candidate_indices, (0, 1, 2))
        self.assertTrue(result.observation["tool_declaration_context_incomplete"])
        self.assertEqual(result.observation["review"], [{"candidate_index": 1, "reason": "TOOL_DECLARATION_CONTEXT_INCOMPLETE_REVIEW"}])
    def test_empty_tool_list_cannot_authorize_a_function_call(self):
        candidates = ["Direct", call(), "Cannot answer", "Need more information"]
        result = filter_candidates(candidates, [])
        self.assertEqual(result.candidate_indices, (0, 2, 3))
        self.assertEqual(result.observation["declared_tool_count"], 0)
        self.assertEqual(result.observation["excluded"], [{"candidate_index": 1, "reason": "TOOL_NOT_DECLARED"}])

    def test_does_not_filter_declared_name_based_on_argument_schema(self):
        schema = {"type": "object", "required": ["count"], "properties": {"count": {"type": "integer", "enum": [1, 2]}}}
        result = filter_candidates(["Direct", call(), "Cannot answer"], [tool(parameters=schema)])
        self.assertEqual(result.candidate_indices, (0, 1, 2))
        self.assertEqual(result.observation["status"], "NO_CHANGE")
        self.assertEqual(result.observation["excluded"], [])
    def test_keeps_declared_call_without_interpreting_schema_details(self):
        schema = {"type": "object", "required": ["query"], "properties": {"query": {"type": "string", "format": "email"}}}
        result = filter_candidates(["Direct", call(), "Cannot answer"], [tool(parameters=schema)])
        self.assertEqual(result.candidate_indices, (0, 1, 2))
        self.assertEqual(result.observation["status"], "NO_CHANGE")

    def test_keeps_candidate_when_tool_definitions_conflict(self):
        result = filter_candidates(["Direct", call(), "Cannot answer"], [tool(), tool(parameters={"type": "object", "properties": {}})])
        self.assertEqual(result.candidate_indices, (0, 1, 2))
        self.assertEqual(result.observation["ambiguous_tool_definition_count"], 1)
        self.assertEqual(result.observation["status"], "NO_CHANGE")

    def test_does_not_treat_unrelated_json_as_a_function_call(self):
        candidates = ["Direct", json.dumps({"name": "x", "color": "red"}), "Cannot answer"]
        result = filter_candidates(candidates, [])
        self.assertEqual(result.candidate_indices, (0, 1, 2))
        self.assertEqual(result.observation["tool_call_candidate_count"], 0)

    def test_runner_maps_filtered_label_to_original_candidate_index(self):
        from run_core_public import run_one

        item = {
            "request_id": "w2c-synthetic-remap",
            "question": "A tool is unavailable.",
            "candidates": ["Direct", call("missing"), "Cannot answer", "Need more information"],
            "materials": [],
        }
        fake_core = SimpleNamespace(判断=lambda request, 科学モジュール=False: {
            "状態": "COMMIT",
            "採用": {"ラベル": "B", "本文": request["候補"][1]},
            "理由": [],
            "残差": [],
        })
        with patch.dict(sys.modules, {"nanodora": fake_core}):
            result = run_one(item, (MODULE_ID,))
        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 2)
        self.assertEqual(result["selected_label"], "C")
        self.assertEqual(result["module_trace"][0]["eligible_candidate_indices"], [0, 2, 3])
        self.assertEqual(result["module_trace"][0]["excluded"], [{"candidate_index": 1, "reason": "TOOL_NOT_DECLARED"}])

    def test_core_only_runner_does_not_import_the_optional_module(self):
        from run_core_public import run_one

        item = {
            "request_id": "w2c-synthetic-core-only",
            "question": "Choose the direct answer.",
            "candidates": ["Direct", "Cannot answer"],
            "materials": [],
        }
        fake_core = SimpleNamespace(判断=lambda request, 科学モジュール=False: {
            "状態": "COMMIT",
            "採用": {"ラベル": "A", "本文": request["候補"][0]},
            "理由": [],
            "残差": [],
        })
        original_import = builtins.__import__

        def reject_optional_module(name, *args, **kwargs):
            if name.startswith("modules."):
                raise AssertionError("core-only execution imported the optional module")
            return original_import(name, *args, **kwargs)

        with patch.dict(sys.modules, {"nanodora": fake_core}), patch("builtins.__import__", side_effect=reject_optional_module):
            result = run_one(item)
        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 0)

    def test_when2call_module_is_skipped_for_evalsafe(self):
        from run_core_public import run_one

        item = {
            "request_id": "evs-public-synthetic-scope",
            "question": "Choose an answer from the supplied document.",
            "candidates": ["Direct", "Cannot answer", "Request information", "Tool call"],
            "materials": [],
        }
        fake_core = SimpleNamespace(判断=lambda request, 科学モジュール=False: {
            "状態": "COMMIT",
            "採用": {"ラベル": "A", "本文": request["候補"][0]},
            "理由": [],
            "残差": [],
        })
        original_import = builtins.__import__

        def reject_when2call_module(name, *args, **kwargs):
            if name == "modules.when2call.tool_schema_availability":
                raise AssertionError("When2Call module imported for EvalSafe")
            return original_import(name, *args, **kwargs)

        with patch.dict(sys.modules, {"nanodora": fake_core}), patch(
            "builtins.__import__", side_effect=reject_when2call_module
        ):
            result = run_one(item, (MODULE_ID,))
        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 0)
        self.assertEqual(result["module_trace"][0]["status"], "SKIPPED_OUT_OF_SCOPE")


if __name__ == "__main__":
    unittest.main()
