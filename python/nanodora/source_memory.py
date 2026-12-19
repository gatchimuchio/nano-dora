# SPDX-License-Identifier: Apache-2.0
"""Bounded source-only compilation memory, opt-in and local to the host.

Only exact, independently compiled supplied-document text is eligible.
No question, candidate, decision, proof or cross-document context is cached.
The pinned compiler's products are copied at the boundary, because nested
fields of frozen dataclasses may still contain mutable objects.
"""
from collections import OrderedDict
from copy import deepcopy
from threading import RLock


class 資料構文化記憶:
    def __init__(self, 上限=8):
        if type(上限) is not int or not 1<=上限<=32:
            raise ValueError("source memory capacity must be 1..32")
        self._limit=上限
        self._entries=OrderedDict()
        self._lock=RLock()

    def compile(self, text, context_mode, producer):
        key=(text,context_mode)
        with self._lock:
            if key in self._entries:
                self._entries.move_to_end(key)
                return deepcopy(self._entries[key]),True
        value=producer()
        with self._lock:
            self._entries[key]=deepcopy(value)
            self._entries.move_to_end(key)
            while len(self._entries)>self._limit:
                self._entries.popitem(last=False)
        return value,False

    def clear(self):
        with self._lock:
            self._entries.clear()
