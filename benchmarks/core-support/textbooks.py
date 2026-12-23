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
    "cnxbook-university-physics": "32f7de5b3a1992eb59ea8b18a66475de554f4bbe",
    "cnxbook-introductory-statistics": "6a4f32894b203bfd4cd4de4b06763d81b7302b59",
    "cnxbook-american-government": "925408f7740ab17eeecb16f26309fb89ac931574",
    "cnxbook-a-first-course-in-electrical-and-computer-engineering": "d33fcfda4ba780b08d194e077dc2762a16efb3e8",
    "cnxbook-fundamentals-of-electrical-engineering-i": "4af1d28e708cddabd81a484d88705ca5750454c3",
    "cnxbook-introduction-to-computer-science": "29efc068c40239c61dfe8ab181d9dd07020f0cb7",
}

# Licenses of the additional independent sources, taken from their pinned
# LICENSE files. Original source URLs and exact revision remain attached.
ADDITIONAL_LICENSES = {
    "cnxbook-university-physics": "CC-BY-4.0",
    "cnxbook-introductory-statistics": "CC-BY-4.0",
    "cnxbook-american-government": "CC-BY-4.0",
    "cnxbook-a-first-course-in-electrical-and-computer-engineering": "CC-BY-3.0",
    "cnxbook-fundamentals-of-electrical-engineering-i": "CC-BY-1.0",
    "cnxbook-introduction-to-computer-science": "CC-BY-3.0",
}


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


def passages(root, repo, rev):
    for path in sorted(root.glob("modules/*/index.cnxml")):
        tree = ET.parse(path).getroot()
        title_node = tree.find("{*}title")
        if title_node is None:
            continue
        title = _text(title_node)
        # Preserve the existing module-title filter; additional structural
        # exclusions apply only to labeled elements and nested sections.
        if re.search(r"\b(?:review|quiz|questions|exercise|answer|critical thinking|practice|test yourself)\b", title, re.I):
            continue
        source = f"https://github.com/cnx-user-books/{repo}/blob/{rev}/{path.relative_to(root)}"

        def record(text):
            digest = hashlib.sha256(text.encode()).hexdigest()
            row = {"id": f"{repo}/{path.parent.name}/{digest}", "title": title,
                   "text": text, "source": source}
            if repo in ADDITIONAL_LICENSES:
                row["license"] = ADDITIONAL_LICENSES[repo]
                row["license_source"] = f"https://github.com/cnx-user-books/{repo}/blob/{rev}/LICENSE"
            return row

        def walk(node, definitions_only=False):
            kind = _kind(node)
            if _excluded(node) or _assessment_section(node):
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
                            and "?" not in name + description):
                        yield record(f"{name}: {description}")
                return
            if kind in {"para", "meaning"}:
                if definitions_only or _has_excluded_content(node):
                    return
                text = _text(node)
                if _FILL_IN.search(text) or "?" in text:
                    return
                # Preserve full source scope. Longer prose is not truncated
                # or separated from the assumptions in the same paragraph.
                # Short, complete declarative source paragraphs may carry
                # a whole assertion (e.g. a classification). Do not admit
                # headings, bare fragments, or lists as short prose.
                count = len(text.split())
                complete_short = (4 <= count < 12 and text.endswith(".")
                                  and bool(re.fullmatch(r"[\w'’-]+(?: [\w'’,-]+)*\s+(?:is|are|means|belongs|contains|includes|requires)\s+[\w'’,-]+(?: [\w'’,-]+)*\.", text,re.I)))
                if 12 <= count <= 600 or complete_short:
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
