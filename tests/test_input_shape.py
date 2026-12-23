import unittest
from nanodora.input_shape import shapes


class InputShapeTests(unittest.TestCase):
    def test_only_fixed_categories(self):
        unusual="SYNTHETIC_SENTINEL_NOT_EXPORTED"
        flags=shapes("One sentence. What is "+unusual+"?",("alpha","beta"),"choice")
        self.assertEqual(set(flags),{"length_short","multi_sentence","question_what","choices_short_phrases","format_choice"})
        self.assertNotIn(unusual,str(flags))
        self.assertIn("choices_numeric",shapes("How much?",("1.0","2.0"),"choice"))
        self.assertIn("choices_boolean",shapes("Is it done?",("Yes","No"),"noul"))
        self.assertIn("choices_structured",shapes("Use the tool.",('{"a":1}','{"a":2}'),"choice"))
        self.assertIn("choices_clauses",shapes("Which claim is true?",("Item is present","Item is absent"),"choice"))


if __name__=="__main__":
    unittest.main()
