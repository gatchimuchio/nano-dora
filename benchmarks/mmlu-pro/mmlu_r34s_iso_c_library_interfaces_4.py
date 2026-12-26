# SPDX-License-Identifier: Apache-2.0
"""Typed iso c library interfaces 4 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("iso_c_library_interfaces_4_r34","""
C wcrtomb^wcrtomb^C software interface^C wchar interface;converts wide character to multibyte sequence with conversion state^characteristic=C wchar interface;function=converts wide character to multibyte sequence with conversion state
C setlocale^setlocale^C software interface^C locale interface;selects locale for specified program category^characteristic=C locale interface;function=selects locale for specified program category
C localeconv^localeconv^C software interface^C locale interface;returns conventions for numeric and monetary formatting^characteristic=C locale interface;function=returns conventions for numeric and monetary formatting
""")
infer=G.infer
