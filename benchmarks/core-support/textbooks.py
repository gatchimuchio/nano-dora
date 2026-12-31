"""Extract prose passages (not exercises or solutions) from pinned open books."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

BOOKS = {
    "derived-from-osbooks-biology-bundle": "adfb10b34d35586e49efe77780b04364792aad4e",
    "derived-from-osbooks-chemistry-bundle": "13211cf0ef4e65f8338ce27df3f2b0a5401639eb",
    "derived-from-osbooks-principles-economics-bundle": "782d7abd99d81f6ebd6fbfbf5b397b744ad46b1e",
    "derived-from-osbooks-us-history": "7a5b9af9bd7aead37add90e5b74d755819d4c90d",
    "derived-from-osbooks-psychology": "8cf5d39a7e16d02f3098cd2b594c50b85ce6985b",
    "cnxbook-business-ethics": "662611523dfd1ce62818d7fdf8e0bae2cbfa86eb",
    "cnxbook-introduction-to-business": "aca82d39e0a19d67527e85ccef978a49e87e06c0",
    "derived-from-osbooks-principles-of-management-bundle": "e20833e395d6d37a23b8966140a01076a8c90117",
    "derived-from-osbooks-introduction-sociology": "efa0d87810d5415f3ff87cf04e285e9b294a8b5e",
    "derived-from-osbooks-anatomy-physiology": "bd0b6a920dea45a6226347dd0cd86174b1c25e37",
    "derived-from-osbooks-microbiology": "e388040b1f36239719ff2c1df971cff3f8cdc5dc",
    "derived-from-osbooks-college-physics-bundle": "c5db0dc8dc6a8f4c4d14c51a8e2913e3608de9a4",
    # Additional independently selected, licensed reference books; no assessment material.
    "derived-from-osbooks-introductory-statistics-bundle": "a8e880848ab24a2e141213394e38a3025807746b",
    "cnxbook-american-government": "925408f7740ab17eeecb16f26309fb89ac931574",
    "cnxbook-astronomy": "b882e0c9fea4b4124d493a0cc1c881c4b44c9bfb",
    "cnxbook-computer-architecture": "2dd5ef6d8cb889032254642a9f113254d16c8e52",
    "cnxbook-programming-fundamentals-a-modular-structured-approach": "0dc17628b1d6c7a053bbc615cf8d16e63b7ce3c3",
    # CC BY editions with the source license and module structure checked.
    "cnxbook-elementary-algebra": "00edb9d1b9d3cff0a28edd61b0ba9f6a8419cce1",
    "cnxbook-precalculus": "d620c1c0937b5db0e87363f89b9092b9646769c4",
    "cnxbook-university-physics-volume-1": "9c10c6375a46a933f146b7b3a6d8ec7e6fae1fc2",
    # Additional pinned CC BY sources, independently selected by subject.
    "cnxbook-algebra-and-trigonometry": "12c4020543264465b22c170b222580209960c56a",
    "cnxbook-ancient-history": "68992734f8f09f6018a31e88d76ef3f88e038ac3",
    "cnxbook-college-algebra": "2d6696ed74d22224e3993ee4b0d5657326917e82",
    "cnxbook-digital-signal-processing": "1e0b3d8f43ee034f2a01f97fe18cb34e9279cd03",
    "cnxbook-genetics": "d87128abd12a2884d08faee50b77a615cbfaca6b",
    "cnxbook-introduction-to-computer-science": "29efc068c40239c61dfe8ab181d9dd07020f0cb7",
    "cnxbook-introduction-to-sociology-3e": "3115c89c51f49d4149817df88d8a171b3b8ab371",
    "cnxbook-introduction-to-statistics": "c25acb884ba4688a702c12c18869ac854b03da15",
    "cnxbook-psychology-2e": "f5c9cf50686749d28cc5a594e0fdc487398f8307",
    "cnxbook-university-physics-volume-2": "03571e810c2b5e2483eeeaf759fc5418757deef7",
    "cnxbook-university-physics-volume-3": "6de0ec7da7ffa90e1972946d896d1c5507d3799a",
    # Independently selected CC BY prose references.
    "cnxbook-educational-psychology": "4c61535c89a27e560a7cc48a64f0d74c9a8df324",
    "cnxbook-concepts-of-biology": "51bac853207be83dba6ec72c5a939a36d6037d2c",
    "cnxbook-software-engineering": "32d85d65cf9280965a46b9551d4e77366c93b70a",
}


# Additional independently selected source collections, verified at the exact
# revisions against collection-level Creative Commons attribution licenses.
# Neither exercise nor solution material is eligible for extraction.
EXTRA_BOOKS = {
    "cnxbook-a-first-course-in-electrical-and-computer-engineering": ("d33fcfda4ba780b08d194e077dc2762a16efb3e8", "3.0"),
    "cnxbook-chemistry-of-the-main-group-elements": ("b3831db03dae88cf4b55dd5584f72d7f364d1ab8", "3.0"),
    "cnxbook-concept-development-studies-in-chemistry-2013": ("6e570cf5d7ed86355ae26a364afea3b9fa7b242f", "4.0"),
    "cnxbook-data-structures-and-algorithms": ("f6b41fcccd2e6487189e58eb7165978648600b66", "3.0"),
    "cnxbook-engineering-a-modern-creative-discipline": ("de7ff6f36567115a599fcb1532bb43c6393fd962", "2.0"),
    "cnxbook-environmental-biology": ("b13e08c4c2908793d8df26973b6abc2ef05720fb", "4.0"),
    "cnxbook-fundamentals-of-computer-engineering": ("93329adeb982c10430224c5a979ed6b422d59f66", "2.0"),
    "cnxbook-fundamentals-of-electrical-engineering-i": ("4af1d28e708cddabd81a484d88705ca5750454c3", "1.0"),
    "cnxbook-health-and-medicine-in-the-western-hemisphere": ("aea31c5214b5b9fada9e2d2dc459723120e3c4a8", "3.0"),
    "cnxbook-integrated-biological-physics": ("ab786737a0eeb7ea5a0d928d7de284e4db4fee0e", "4.0"),
    "cnxbook-introduction-to-business-management-and-ethics": ("f9283c50b42a90edba858651c8d6c011aab87fb1", "4.0"),
    "cnxbook-introduction-to-political-philosophy": ("99663cd70d0be54a4eeff3b51310d34f7dad2f3e", "4.0"),
    "cnxbook-introduction-to-probability-and-statistics": ("00d66f5e3aee2362c153d04168209b6039bbfaa7", "4.0"),
    "cnxbook-molecular-biology": ("88dcee9bcd0820ae9b95000232e4e8e2041e5336", "3.0"),
    "cnxbook-physical-methods-in-chemistry-and-nano-science": ("4521b22a8384342957f4a5a1e0d83643d08ecdf0", "4.0"),
    "cnxbook-professional-ethics-in-engineering": ("d6e7b5433676ee395f7a284131977728c9c9e856", "3.0"),
    "cnxbook-project-management": ("380f738e682ae604d7555a8889545b46c31b1cef", "4.0"),
}
BOOKS.update({name: rev for name, (rev, _) in EXTRA_BOOKS.items()})


# Structured source boundaries are independent of the query or cohort.
_EXCLUDED = frozenset({
    "exercise", "solution", "problem", "example", "figure", "table", "note",
    "metadata", "question", "answer", "assessment", "quiz", "test",
})
_ASSESSMENT = re.compile(
    r"\b(?:review|quiz|questions?|exercises?|answers?|critical thinking|"
    r"practice|test yourself|assessment|solutions?|problems?|examples?)\b", re.I,
)
_FILL_IN = re.compile(r"\bwhich of the following\b|_{3,}", re.I)


def _kind(node):
    return node.tag.rsplit("}", 1)[-1]


def _text(node):
    return " ".join("".join(node.itertext()).split())


def _excluded(node):
    if _kind(node) in _EXCLUDED:
        return True
    for key, value in node.attrib.items():
        if key.rsplit("}", 1)[-1] in {"class", "role", "type"}:
            if _ASSESSMENT.search(re.sub(r"[-_]", " ", value)):
                return True
    return False


def _assessment_section(node):
    if _kind(node) not in {"section", "list", "glossary"}:
        return False
    heading = node.find("{*}title")
    return heading is not None and bool(_ASSESSMENT.search(_text(heading)))


def _has_excluded_content(node):
    return any(_excluded(child) or _assessment_section(child)
               for child in node.iter() if child is not node)


_EXTRA_ASSESSMENT = re.compile(
    r"\b(?:homework|self[- ]?test|check your understanding|answer key|"
    r"practice (?:problem|question|exercise)|worked example|"
    r"solutions? manual|discussion questions?|learning activities|"
    r"quiz|assessment|exercise|problem set)\b", re.I)
_EXTRA_QUESTION = re.compile(r"\?|(?:^|[.;])\s*(?:question|answer|solution|exercise|problem)\s*[:#0-9]", re.I)


def check_extra_license(root, repo):
    """Keep the new source cohort limited to its verified CC BY edition."""
    if repo not in EXTRA_BOOKS:
        return
    _, expected = EXTRA_BOOKS[repo]
    urls = {node.attrib.get("url", "").rstrip("/")
            for path in (root / "collections").glob("*.xml")
            for node in ET.parse(path).getroot().findall(".//{*}license")}
    if urls not in ({"http://creativecommons.org/licenses/by/" + expected},
                    {"https://creativecommons.org/licenses/by/" + expected}):
        raise ValueError("Independent extra-book license mismatch: " + repo)


def passages(root, repo, rev):
    extra = repo in EXTRA_BOOKS
    check_extra_license(root, repo)
    for path in sorted(root.glob("modules/*/index.cnxml")):
        tree = ET.parse(path).getroot()
        title_node = tree.find("{*}title")
        if title_node is None:
            continue
        title = _text(title_node)
        if extra and _EXTRA_ASSESSMENT.search(title):
            continue
        # Preserve the existing module-title filter; additional structural
        # exclusions apply only to labeled elements and nested sections.
        if re.search(r"\b(?:review|quiz|questions|exercise|answer|critical thinking|practice|test yourself)\b", title, re.I):
            continue
        source = f"https://github.com/cnx-user-books/{repo}/blob/{rev}/{path.relative_to(root)}"

        def record(text):
            digest = hashlib.sha256(text.encode()).hexdigest()
            return {"id": f"{repo}/{path.parent.name}/{digest}", "title": title,
                    "text": text, "source": source}

        def walk(node, definitions_only=False):
            kind = _kind(node)
            if _excluded(node) or _assessment_section(node):
                return
            if extra and kind in {"section", "list", "glossary"}:
                heading = node.find("{*}title")
                if heading is not None and _EXTRA_ASSESSMENT.search(_text(heading)):
                    return
            if kind == "definition":
                term = node.find("{*}term")
                if term is None or _has_excluded_content(term):
                    return
                name = _text(term)
                for meaning in node.findall("{*}meaning"):
                    if _has_excluded_content(meaning):
                        continue
                    description = _text(meaning)
                    if (name and 3 <= len(description.split()) <= 600
                            and not _FILL_IN.search(name + " " + description)
                            and "?" not in name + description
                            and (not extra or not _EXTRA_QUESTION.search(name + " " + description))):
                        yield record(f"{name}: {description}")
                return
            if kind in {"para", "meaning"}:
                if definitions_only or _has_excluded_content(node):
                    return
                text = _text(node)
                if _FILL_IN.search(text) or (extra and _EXTRA_QUESTION.search(text)):
                    return
                # Preserve full source scope. Longer prose is not truncated
                # or separated from the assumptions in the same paragraph.
                if 12 <= len(text.split()) <= 600:
                    yield record(text)
                return
            # A list is not automatically an authoritative fact. Only typed
            # CNXML definitions may enter the corpus through list structure.
            for child in node:
                yield from walk(child, definitions_only or kind == "list")

        yield from walk(tree)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--books", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    seen = set()
    with args.output.open("x", encoding="utf-8") as out:
        for repo, rev in BOOKS.items():
            directory = args.books / repo
            actual = subprocess.check_output(["git", "-C", str(directory), "rev-parse", "HEAD"], text=True).strip()
            if actual != rev:
                raise ValueError("Independent corpus revision mismatch")
            for row in passages(directory, repo, rev):
                if row["text"] in seen:
                    continue
                seen.add(row["text"])
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("Independent prose records:", len(seen))


if __name__ == "__main__":
    main()
