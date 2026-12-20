import tempfile
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"))
from textbooks import passages, BOOKS


class TextbookSourceTests(unittest.TestCase):
    def test_prose_and_definitions_without_structured_exercises(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            p=root/"modules"/"m1"/"index.cnxml"
            p.parent.mkdir(parents=True)
            p.write_text("""<document xmlns="http://cnx.rice.edu/cnxml"><title>Independent chapter</title>
            <content>
            <para>These ordinary source statements preserve their original words and describe an explicit detailed observation.</para>
            <exercise><problem><para>These adversarial problem sentences must never be retrieved as independent observations of facts.</para></problem></exercise>
            <example><para>These example problem statements must never be retrieved as independent observations of facts.</para></example>
            <para>Which of the following is allegedly normal when considering these observations in a malformed paragraph?</para>
            <para>These words deliberately contain ______ for a missing answer in this longer question paragraph.</para>
            <glossary><definition><term>Independent term</term><meaning>an explicit independent descriptive statement</meaning></definition></glossary>
            </content></document>""")
            rows=list(passages(root,"repo","a"*40))
            self.assertEqual(len(rows),2)
            self.assertTrue(all(r["source"].endswith("/modules/m1/index.cnxml") for r in rows))
            self.assertTrue(any(r["text"].startswith("Independent term:") for r in rows))
            self.assertFalse(any("adversarial" in r["text"] or "Which of" in r["text"] or "____" in r["text"] for r in rows))

    def test_pins(self):
        self.assertEqual(len(BOOKS),12)
        for rev in BOOKS.values(): self.assertRegex(rev,r"^[0-9a-f]{40}$")
