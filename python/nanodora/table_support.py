# SPDX-License-Identifier: Apache-2.0
"""Read explicitly delimited tables without using question or answer text.

Cells retain their source text and line numbers. Ambiguous delimiters,
nonrectangular rows and malformed boundaries never yield a partial table.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Row:
    cells: tuple[str, ...]
    line: int
    raw: str


@dataclass(frozen=True)
class Table:
    headers: tuple[str, ...]
    raw_header: str
    rows: tuple[Row, ...]
    context: str


def _markdown(line):
    value = line.strip()
    if "|" not in value or "\\|" in value or "\x00" in value:
        return None
    if value.startswith("|"):
        value = value[1:]
    if value.endswith("|"):
        value = value[:-1]
    cells = tuple(cell.strip() for cell in value.split("|"))
    return cells if 2 <= len(cells) <= 64 else None


def _tsv(line):
    if "\t" not in line or "\x00" in line:
        return None
    cells = tuple(cell.strip() for cell in line.split("\t"))
    return cells if 2 <= len(cells) <= 64 else None


def tables(text):
    if not isinstance(text, str) or len(text) > 500000:
        return ()
    lines = text.splitlines()
    out = []
    i = 0
    headings = []
    fence = None
    while i < len(lines):
        line = lines[i]
        if m := re.match(r"^\s*(\x60{3,}|~{3,})", line):
            mark = m[1][0]
            fence = mark if fence is None else None if fence == mark else fence
            i += 1
            continue
        if fence is not None:
            i += 1
            continue
        if m := re.match(r"^\s*(#{1,6})\s+", line):
            level = len(m[1])
            headings = [(n, h) for n, h in headings if n < level]
            headings.append((level, line.strip()))
            i += 1
            continue

        header = _markdown(line)
        sep = _markdown(lines[i+1]) if i+1 < len(lines) else None
        if (header and sep and len(header) == len(sep)
                and all(re.fullmatch(r":?-{3,}:?", cell) for cell in sep)):
            parse, delimiter, first = _markdown, "|", i+2
        elif header := _tsv(line):
            parse, delimiter, first = _tsv, "\t", i+1
        else:
            i += 1
            continue

        rows = []
        valid = True
        j = first
        while j < len(lines) and delimiter in lines[j] and lines[j].strip():
            cells = parse(lines[j])
            if (not cells or len(cells) != len(header)
                    or all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)):
                valid = False
            else:
                rows.append(Row(cells, j+1, lines[j].strip()))
            if len(rows) > 4096:
                valid = False
            j += 1
        previous = lines[i-1].strip() if i else ""
        if valid and rows and all(header) and len(set(header)) == len(header):
            out.append(Table(header, line.strip(), tuple(rows), "\n".join([*(h for _, h in headings), previous])))
        # A malformed delimited block must not become several separately
        # interpreted tables starting at an arbitrary subsequent row.
        i = max(i+1, j)
    return tuple(out)
