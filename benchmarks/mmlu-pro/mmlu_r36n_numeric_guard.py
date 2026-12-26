# SPDX-License-Identifier: Apache-2.0
"""Pre-parse budget for numeric strings entering new proof paths."""
import re
_OVEREXP=re.compile(r"(?<=[0-9.])[eE][+-]?[0-9][0-9_]{2,}")
def safe_numeric_text(q,choices=()):
    return isinstance(q,str) and len(q)<=20000 and not _OVEREXP.search(q) and all(isinstance(c,str) and len(c)<=4096 and not _OVEREXP.search(c) for c in choices)
