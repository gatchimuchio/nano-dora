import tempfile
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"))
from textbooks import passages, BOOKS, ADDITIONAL_LICENSES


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


    def test_extended_prose_and_structured_glossary_keep_scope(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / "modules" / "m2" / "index.cnxml"
            p.parent.mkdir(parents=True)
            ordinary = "These ordinary educational statements describe a complete observation without changing its scope."
            long_prose = ("The following observation applies only inside a sealed chamber. "
                          + "The chamber contains an independent descriptive observation. " * 32
                          + "It does not apply to the unsealed chamber.")
            self.assertGreater(len(long_prose.split()), 220)
            p.write_text(f"""<document xmlns="http://cnx.rice.edu/cnxml"><title>Independent chapter</title>
            <content>
              <para>{ordinary}</para>
              <para>{long_prose}</para>
              <list><item>
                <definition><term>Typed label</term><meaning>A complete independent description</meaning></definition>
                <para>These unrelated list statements should not enter the independent source record at all.</para>
              </item></list>
              <list class="assessment"><item>
                <definition><term>Excluded assessment</term><meaning>an explicitly excluded assessment entry</meaning></definition>
              </item></list>
              <section><title>Review Questions</title>
                <definition><term>Excluded review</term><meaning>an explicitly excluded review entry</meaning></definition>
              </section>
              <para>These words must not flatten separate content into prose.<exercise><solution>Excluded nested content.</solution></exercise></para>
              <definition><term>Excluded mixed meaning</term><meaning>A definition with forbidden structural content<exercise>Excluded mixed content.</exercise></meaning></definition>
              <example><list><item><definition><term>Excluded example</term><meaning>an explicitly excluded example entry</meaning></definition></item></list></example>
              <para>{'excessive length ' * 301}</para>
            </content></document>""", encoding="utf-8")
            rows = list(passages(root, "repo", "b" * 40))
            self.assertEqual([r["text"] for r in rows],
                             [ordinary, long_prose, "Typed label: A complete independent description"])
            self.assertEqual(rows, list(passages(root, "repo", "b" * 40)))
            import hashlib
            for row in rows:
                self.assertTrue(row["id"].endswith(hashlib.sha256(row["text"].encode()).hexdigest()))
                self.assertEqual(row["source"], "https://github.com/cnx-user-books/repo/blob/" + "b" * 40 + "/modules/m2/index.cnxml")

            from nanodora import 判断, 支援設定, 文書参照供給器
            from minidora.参照 import 参照記録
            provider = 文書参照供給器(参照記録(
                r["id"], r["title"], r["text"], r["source"], "independent synthetic source"
            ) for r in rows)
            result = 判断({"問い": "What is the term for a complete independent description?",
                          "候補": ["Typed label", "Other label", "Alternate label"]},
                         支援=支援設定(provider))
            self.assertEqual(result["状態"], "COMMIT", result)
            self.assertEqual(result["採用"]["本文"], "Typed label")

    def test_short_declarative_assertion_with_license_and_exclusions(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            p=root/"modules"/"m1"/"index.cnxml"
            p.parent.mkdir(parents=True)
            p.write_text("""<document xmlns="http://cnx.rice.edu/cnxml"><title>Independent chapter</title>
            <content>
              <para>Every copper panel is a conductive plate.</para>
              <para>Short unrelated fragment without a sentence</para>
              <para>Which device is a plate?</para>
              <exercise><para>Every forbidden item is a hidden answer.</para></exercise>
              <section><title>Assessment</title><para>Every excluded item is a hidden answer.</para></section>
            </content></document>""",encoding="utf-8")
            book="cnxbook-university-physics"
            rev=BOOKS[book]
            rows=list(passages(root,book,rev))
            self.assertEqual([r["text"] for r in rows],["Every copper panel is a conductive plate."])
            self.assertEqual(rows[0]["license"],"CC-BY-4.0")
            self.assertEqual(rows[0]["license_source"],f"https://github.com/cnx-user-books/{book}/blob/{rev}/LICENSE")

    def test_pins(self):
        self.assertEqual(len(BOOKS),18)
        self.assertEqual(len(ADDITIONAL_LICENSES),6)
        self.assertTrue(set(ADDITIONAL_LICENSES)<=set(BOOKS))
        for rev in BOOKS.values(): self.assertRegex(rev,r"^[0-9a-f]{40}$")
        for license_id in ADDITIONAL_LICENSES.values():
            self.assertRegex(license_id,r"^CC-BY-(?:1|3|4)\.0$")
