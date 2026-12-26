# SPDX-License-Identifier: Apache-2.0
"""Shared exact entity and source span boundaries for independent observations."""
from dataclasses import dataclass
import re
import unicodedata

BLOCK = re.compile(
    r"\b(?:if|unless|assuming|suppose|hypothetically|fictional|according to|"
    r"likely|perhaps|possibly|allegedly|formerly|previously|approximately|"
    r"estimated|projected|around|about|may|might|would|could|should|"
    r"respectively|except|rather than|either|neither|not necessarily)\b", re.I
)


def norm(raw):
    return " ".join(unicodedata.normalize("NFKC", raw).casefold().strip().split())


def entity(raw):
    s = re.sub(r"^(?:the|a|an) +", "", norm(raw).strip(" .?!"))
    if not re.fullmatch(r"[\w][\w '’&/().-]{0,125}", s) or BLOCK.search(s):
        return None
    if re.search(r"\b(?:and|or|nor|not|no|all|every|each|some|it|they|he|she|"
                 r"this|that|these|those|we|you|who|which|what|is|are|was|were|"
                 r"has|have|had|did|does|when|while|because|than)\b", s):
        return None
    return s


def entities(raws):
    values = tuple(entity(v) for v in raws)
    return values if all(values) and len(set(values)) == len(values) else ()


def sentences(text):
    """Only complete statements; preserve decimal points and original spans."""
    if not isinstance(text, str) or len(text) > 120000:
        return
    if re.search(r'["“”«»]|\b(?:hypothetical|fictional|suppose|imagine|according to)\b', text, re.I):
        return
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+", text.strip()):
        if not raw or raw.endswith(("?", "!")) or len(raw) > 500:
            continue
        s = raw.strip().rstrip(".").strip()
        if s and not BLOCK.search(re.sub(r"\bMay\s+\d", "month-date", s)) and not re.search(r"[;!?]", s):
            yield s, raw.strip()


@dataclass(frozen=True, order=True)
class Witness:
    source: str
    span: str
