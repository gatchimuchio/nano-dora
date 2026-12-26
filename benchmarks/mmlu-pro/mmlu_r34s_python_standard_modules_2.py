# SPDX-License-Identifier: Apache-2.0
"""Typed python standard modules 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("python_standard_modules_2_r34","""
Python zoneinfo^zoneinfo^Python software interface^Python standard library interface;supports IANA time zone data^characteristic=Python standard library interface;function=supports IANA time zone data
Python calendar^calendar^Python software interface^Python standard library interface;provides calendars and date related functions^characteristic=Python standard library interface;function=provides calendars and date related functions
Python time^^Python software interface^Python standard library interface;provides clock access and time conversion^characteristic=Python standard library interface;function=provides clock access and time conversion
Python json^json^Python software interface^Python standard library interface;encodes and decodes JSON data^characteristic=Python standard library interface;function=encodes and decodes JSON data
Python csv^csv^Python software interface^Python standard library interface;reads and writes delimited tabular data^characteristic=Python standard library interface;function=reads and writes delimited tabular data
Python sqlite3^sqlite3^Python software interface^Python standard library interface;provides DB API interface to SQLite database engine^characteristic=Python standard library interface;function=provides DB API interface to SQLite database engine
Python configparser^configparser^Python software interface^Python standard library interface;reads and writes INI style configuration^characteristic=Python standard library interface;function=reads and writes INI style configuration
Python pickle^pickle^Python software interface^Python standard library interface;serializes Python object structures with binary protocols^characteristic=Python standard library interface;function=serializes Python object structures with binary protocols
Python struct^struct^Python software interface^Python standard library interface;packs and unpacks binary values using format strings^characteristic=Python standard library interface;function=packs and unpacks binary values using format strings
Python codecs^codecs^Python software interface^Python standard library interface;provides text encoding and decoding registry^characteristic=Python standard library interface;function=provides text encoding and decoding registry
Python unicodedata^unicodedata^Python software interface^Python standard library interface;exposes Unicode character properties and normalization^characteristic=Python standard library interface;function=exposes Unicode character properties and normalization
Python string^string^Python software interface^Python standard library interface;provides common string constants and template utilities^characteristic=Python standard library interface;function=provides common string constants and template utilities
Python textwrap^textwrap^Python software interface^Python standard library interface;wraps and fills text lines^characteristic=Python standard library interface;function=wraps and fills text lines
Python difflib^difflib^Python software interface^Python standard library interface;compares sequences and constructs human readable differences^characteristic=Python standard library interface;function=compares sequences and constructs human readable differences
Python re^re^Python software interface^Python standard library interface;provides regular expression matching^characteristic=Python standard library interface;function=provides regular expression matching
Python io^^Python software interface^Python standard library interface;provides binary text and raw stream interfaces^characteristic=Python standard library interface;function=provides binary text and raw stream interfaces
Python tempfile^tempfile^Python software interface^Python standard library interface;creates temporary files and directories^characteristic=Python standard library interface;function=creates temporary files and directories
Python shutil^shutil^Python software interface^Python standard library interface;provides high level file copying and archive utilities^characteristic=Python standard library interface;function=provides high level file copying and archive utilities
Python glob^glob^Python software interface^Python standard library interface;expands shell style pathname patterns^characteristic=Python standard library interface;function=expands shell style pathname patterns
Python fnmatch^fnmatch^Python software interface^Python standard library interface;matches filenames using shell wildcard patterns^characteristic=Python standard library interface;function=matches filenames using shell wildcard patterns
Python stat^stat^Python software interface^Python standard library interface;interprets filesystem status mode bits^characteristic=Python standard library interface;function=interprets filesystem status mode bits
Python filecmp^filecmp^Python software interface^Python standard library interface;compares files and directories^characteristic=Python standard library interface;function=compares files and directories
Python tarfile^tarfile^Python software interface^Python standard library interface;reads and writes tar archives^characteristic=Python standard library interface;function=reads and writes tar archives
Python zipfile^zipfile^Python software interface^Python standard library interface;reads and writes ZIP archives^characteristic=Python standard library interface;function=reads and writes ZIP archives
Python gzip^gzip^Python software interface^Python standard library interface;reads and writes gzip compressed streams^characteristic=Python standard library interface;function=reads and writes gzip compressed streams
Python bz2^bz2^Python software interface^Python standard library interface;reads and writes bzip2 compressed streams^characteristic=Python standard library interface;function=reads and writes bzip2 compressed streams
Python lzma^lzma^Python software interface^Python standard library interface;reads and writes LZMA compressed streams^characteristic=Python standard library interface;function=reads and writes LZMA compressed streams
Python zlib^zlib^Python software interface^Python standard library interface;supports deflate compression and checksum functions^characteristic=Python standard library interface;function=supports deflate compression and checksum functions
Python base64^base64^Python software interface^Python standard library interface;encodes binary data in textual base encodings^characteristic=Python standard library interface;function=encodes binary data in textual base encodings
Python hashlib^hashlib^Python software interface^Python standard library interface;provides cryptographic hash digest interfaces^characteristic=Python standard library interface;function=provides cryptographic hash digest interfaces
Python hmac^hmac^Python software interface^Python standard library interface;computes keyed hash based message authentication codes^characteristic=Python standard library interface;function=computes keyed hash based message authentication codes
Python secrets^secrets^Python software interface^Python standard library interface;provides cryptographically strong random values^characteristic=Python standard library interface;function=provides cryptographically strong random values
Python uuid^uuid^Python software interface^Python standard library interface;generates and manipulates universally unique identifiers^characteristic=Python standard library interface;function=generates and manipulates universally unique identifiers
Python ipaddress^ipaddress^Python software interface^Python standard library interface;manipulates IP addresses and network prefixes^characteristic=Python standard library interface;function=manipulates IP addresses and network prefixes
""")
infer=G.infer
