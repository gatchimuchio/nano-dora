import tempfile
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"core-support"))
from textbooks import passages, BOOKS, EXTRA_BOOKS, check_extra_license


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

    def test_extra_book_license_and_unlabelled_assessment_filter(self):
        repo, (rev,version) = next(iter(EXTRA_BOOKS.items()))
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            collections=root/"collections"
            collections.mkdir()
            licensefile=collections/"book.xml"
            licensefile.write_text('<collection><metadata><license url="https://creativecommons.org/licenses/by/'+version+'/"/></metadata></collection>')
            check_extra_license(root,repo)
            p=root/"modules"/"m1"/"index.cnxml"
            p.parent.mkdir(parents=True)
            p.write_text("""<document><title>Independent lecture</title><content>
              <para>These independent factual source statements describe a complete observation within a specified physical context.</para>
              <para>What happens to the observation when the environment changes during this unlabelled classroom question?</para>
              <para>Answer: This text deliberately imitates an unlabelled response in a source paragraph and must be excluded.</para>
              <section><title>Homework</title><para>This classroom exercise is disguised as a normal paragraph and should be excluded completely.</para></section>
              <glossary><definition><term>Verified source label</term><meaning>an independent precise definition</meaning></definition></glossary>
            </content></document>""")
            rows=list(passages(root,repo,rev))
            self.assertEqual(len(rows),2)
            self.assertTrue(any(r["text"].startswith("Verified source label:") for r in rows))
            self.assertTrue(all(r["source"].startswith("https://github.com/cnx-user-books/"+repo+"/blob/"+rev) for r in rows))
            licensefile.write_text('<collection><license url="https://creativecommons.org/licenses/by-nc/4.0/"/></collection>')
            with self.assertRaises(ValueError):
                list(passages(root,repo,rev))


    def test_pins(self):
        self.assertEqual(len(BOOKS)-len(EXTRA_BOOKS),34)
        self.assertEqual(len(EXTRA_BOOKS),17)
        for name,(rev,version) in EXTRA_BOOKS.items():
            self.assertEqual(BOOKS[name],rev)
            self.assertIn(version,{"1.0","2.0","3.0","4.0"})
        for rev in BOOKS.values(): self.assertRegex(rev,r"^[0-9a-f]{40}$")
