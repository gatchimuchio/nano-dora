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
}


def passages(root, repo, rev):
    for path in sorted(root.glob("modules/*/index.cnxml")):
        tree = ET.parse(path).getroot()
        title_node = tree.find("{*}title")
        if title_node is None:
            continue
        title = "".join(title_node.itertext())
        if re.search(r"\b(?:review|quiz|questions|exercise|answer|critical thinking|practice|test yourself)\b", title, re.I):
            continue

        def walk(node):
            kind = node.tag.rsplit("}", 1)[-1]
            if kind in {"exercise", "solution", "problem", "example", "figure", "table", "note", "metadata", "list"}:
                return
            if kind == "definition":
                term=node.find("{*}term")
                if term is None:
                    return
                name=" ".join("".join(term.itertext()).split())
                for meaning in node.findall("{*}meaning"):
                    description=" ".join("".join(meaning.itertext()).split())
                    if name and 3<=len(description.split())<=220:
                        text=f"{name}: {description}"
                        digest=hashlib.sha256(text.encode()).hexdigest()
                        yield {"id":f"{repo}/{path.parent.name}/{digest}","title":title,
                               "text":text,"source":f"https://github.com/cnx-user-books/{repo}/blob/{rev}/{path.relative_to(root)}"}
                return
            if kind in {"para", "meaning"}:
                text = " ".join("".join(node.itertext()).split())
                if re.search(r"\bwhich of the following\b|_{3,}",text,re.I):
                    return
                if 12 <= len(text.split()) <= 220:
                    digest = hashlib.sha256(text.encode()).hexdigest()
                    yield {"id": f"{repo}/{path.parent.name}/{digest}", "title": title, "text": text,
                           "source": f"https://github.com/cnx-user-books/{repo}/blob/{rev}/{path.relative_to(root)}"}
                return
            for child in node:
                yield from walk(child)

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
