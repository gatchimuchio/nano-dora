import importlib.util
from pathlib import Path
import unittest


class AggregateRouteDiagnosticsTests(unittest.TestCase):
    def test_fixed_counter_keys_no_row_or_source_content(self):
        path=Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"/"score.py"
        spec=importlib.util.spec_from_file_location("aggregate_diagnostic_scorer",path)
        scorer=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scorer)
        sensitive="SYNTHETIC_SENTINEL_NOT_IN_DIAGNOSTICS"
        record={"id":sensitive,"question":sensitive,"choice":sensitive,
                "residuals":["問題意味損失 "+sensitive,"条件 "+sensitive],
                "observations":{"検索実行回数":2,
                    "推論作業記憶":{"route:definition":1,"route:"+sensitive:1,"sources":3},
                    "能力根拠":[{"関係":"参照関係寄与:定義関係記憶","根拠":[sensitive]},
                               {"関係":sensitive,"根拠":[sensitive]}]}}
        result=scorer.diagnostic_counts(record,"correct")
        self.assertEqual(result["route/definition/correct"],1)
        self.assertEqual(result["proof/definition/correct"],1)
        self.assertEqual(result["proof/other/correct"],1)
        self.assertEqual(result["observation/source/present/correct"],1)
        self.assertNotIn(sensitive,str(result))
        residual=scorer.diagnostic_counts(record,"suspend")
        self.assertEqual(residual["residual/question_semantic_loss/suspend"],1)
        self.assertEqual(residual["residual/constraint_or_boundary/suspend"],1)
        self.assertNotIn(sensitive,str(residual))
        with self.assertRaises(ValueError):
            scorer.diagnostic_counts(record,sensitive)


if __name__=="__main__":
    unittest.main()
